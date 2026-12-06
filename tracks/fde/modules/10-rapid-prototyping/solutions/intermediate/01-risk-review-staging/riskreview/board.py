"""Bảng rà soát điều khoản rủi ro (extension quillo, htmx) cho Phòng Pháp chế.

`/ext/risk/` là trang bảng; `/ext/risk/rows?rule=<id>` trả các dòng `<tr>` cho htmx (bỏ `rule` thì mọi luật). Luật nằm
trong `rules.yaml` cạnh tệp này: luật sư sửa tệp đó, api khởi động lại thì áp dụng. Một dòng là một đoạn (chunk) của hợp
đồng chứa ít nhất một cụm từ của luật, không phân biệt hoa thường.

Bảng chỉ hiện đoạn của tài liệu người xem được phép, cùng quy tắc với `/api/ask`: admin thấy hết; người dùng SSO thấy tài
liệu có đường dẫn bắt đầu bằng thư mục mà `QUILLO_ACL` gán cho nhóm của họ; tài liệu không khớp thư mục nào chỉ admin
thấy. `ctx.db_query` không áp ACL nên extension tự lọc.

PyYAML đi kèm trong `_vendor/` (xem `_vendor/VENDORED.txt`): image quillo chỉ có thư viện của sản phẩm."""

from pathlib import Path

from fastapi import Depends, HTTPException, Request

from riskreview._vendor import yaml

HERE = Path(__file__).resolve().parent
RULES = HERE / "rules.yaml"
SEVERITY = {"cao": 0, "trung-binh": 1, "thap": 2}
SNIPPET = 160
MATCHES = ("SELECT d.filename, c.chunk, c.text FROM chunks c JOIN documents d ON d.id = c.doc_id "
           "WHERE c.text ILIKE ANY(%s) ORDER BY d.filename, c.chunk")


def load_rules(path: Path = RULES) -> list[dict]:
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    rules = data.get("rules") or []
    seen = set()
    for rule in rules:
        missing = [key for key in ("id", "label", "severity", "phrases") if not rule.get(key)]
        if missing:
            raise ValueError(f"{path.name}: luật {rule.get('id', '?')} thiếu {', '.join(missing)}")
        if rule["severity"] not in SEVERITY:
            raise ValueError(f"{path.name}: luật {rule['id']}: severity phải là {', '.join(SEVERITY)}")
        if rule["id"] in seen:
            raise ValueError(f"{path.name}: trùng id {rule['id']}")
        seen.add(rule["id"])
        rule["phrases"] = [str(p) for p in rule["phrases"]]
    return rules


def acl_rules(spec: str) -> list[tuple[str, str]]:
    """`QUILLO_ACL` (`nhóm:thư_mục`, cách nhau bằng dấu phẩy) đọc như `quillo.acl.parse` của 1.x: thư mục bỏ `/` hai đầu
    rồi thêm một `/`. ACL sai dạng thì quillo không khởi động, nên ở đây chỉ cần bỏ qua mục rỗng."""
    rules = []
    for item in (part.strip() for part in spec.split(",")):
        group, sep, folder = item.partition(":")
        folder = folder.strip().strip("/")
        if sep and group.strip() and folder:
            rules.append((group.strip(), folder + "/"))
    return rules


def allowed(user, filename: str, acl: list[tuple[str, str]]) -> bool:
    if user.admin:
        return True
    return any(filename.startswith(folder) for group, folder in acl if group in user.groups)


def snippet(text: str, phrases: list[str]) -> str:
    lower = text.lower()
    start = min((lower.find(p.lower()) for p in phrases if p.lower() in lower), default=0)
    begin = max(0, start - SNIPPET // 3)
    piece = " ".join(text[begin:begin + SNIPPET].split())
    return ("… " if begin else "") + piece + (" …" if begin + SNIPPET < len(text) else "")


def register(app, ctx):
    rules = load_rules()
    by_id = {rule["id"]: rule for rule in rules}
    acl = acl_rules(ctx.settings.acl)

    def matches(selected: list[dict], user) -> list[dict]:
        rows = []
        for rule in selected:
            patterns = [f"%{phrase}%" for phrase in rule["phrases"]]
            for row in ctx.db_query(MATCHES, (patterns,)):
                if not allowed(user, row["filename"], acl):
                    continue
                rows.append({"rule": rule["id"], "label": rule["label"], "severity": rule["severity"],
                             "filename": row["filename"], "chunk": row["chunk"],
                             "snippet": snippet(row["text"], rule["phrases"])})
        rows.sort(key=lambda r: (SEVERITY[r["severity"]], r["filename"], r["chunk"], r["rule"]))
        return rows

    @app.get("/ext/risk/")
    def board(request: Request, user=Depends(ctx.require_user)):
        return ctx.templates.TemplateResponse(request, "risk_board.html",
                                              {"rules": rules, "user": user, "version": ctx.settings.version})

    @app.get("/ext/risk/rows")
    def rows(request: Request, rule: str = "", user=Depends(ctx.require_user)):
        if rule and rule not in by_id:
            raise HTTPException(status_code=404, detail=f"Không có luật {rule}")
        selected = [by_id[rule]] if rule else rules
        return ctx.templates.TemplateResponse(request, "_risk_rows.html", {"rows": matches(selected, user)})
