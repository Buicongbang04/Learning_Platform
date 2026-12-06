"""`GET /ui/clauses`: bảng các đoạn hợp đồng khớp luật rủi ro của phòng pháp chế, chỉ trong tài liệu người xem được phép.

Luật nằm trong `rules.yaml` cạnh tệp này (luật sư đề xuất, FDE đưa vào repo rồi `make deploy`). Một dòng là một đoạn
(chunk) chứa ít nhất một cụm từ của luật, không phân biệt hoa thường, kèm trích dẫn (tệp, số đoạn, trích đoạn). Trang trả
về đã có sẵn các dòng; bộ lọc `?rule=<id>` dùng htmx (request `HX-Request` chỉ nhận lại các dòng).

Quyền xem dùng đúng quy tắc của quillo: admin thấy hết; người dùng SSO thấy tài liệu có đường dẫn bắt đầu bằng thư mục mà
`QUILLO_ACL` gán cho nhóm của họ. `ctx.db_query` không áp ACL nên điều kiện nằm ngay trong câu SQL.

PyYAML đi kèm trong `_vendor/` (xem `_vendor/VENDORED.txt`): image quillo không có nó và cluster không ra internet."""

from pathlib import Path

from fastapi import Depends, HTTPException, Request

from clause_review._vendor import yaml

HERE = Path(__file__).resolve().parent
SEVERITY = {"cao": 0, "trung-binh": 1, "thap": 2}
EXCERPT = 180
SQL = ("SELECT d.id AS doc_id, d.filename, c.chunk, c.text FROM chunks c JOIN documents d ON d.id = c.doc_id "
       "WHERE c.text ILIKE ANY(%(patterns)s) "
       "AND (%(all)s OR EXISTS (SELECT 1 FROM unnest(%(prefixes)s::text[]) p WHERE starts_with(d.filename, p))) "
       "ORDER BY d.filename, c.chunk")


def load_rules(path: Path = HERE / "rules.yaml") -> list[dict]:
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    rules, seen = data.get("rules") or [], set()
    for rule in rules:
        missing = [k for k in ("id", "label", "severity", "phrases") if not rule.get(k)]
        if missing:
            raise ValueError(f"rules.yaml: luật {rule.get('id', '?')} thiếu {', '.join(missing)}")
        if rule["severity"] not in SEVERITY:
            raise ValueError(f"rules.yaml: luật {rule['id']}: severity phải là {', '.join(SEVERITY)}")
        if rule["id"] in seen:
            raise ValueError(f"rules.yaml: trùng id {rule['id']}")
        seen.add(rule["id"])
        rule["phrases"] = [str(p) for p in rule["phrases"]]
    return rules


def acl_rules(spec: str) -> list[tuple[str, str]]:
    """`QUILLO_ACL` đọc như `quillo.acl.parse` của 1.x (`ExtensionContext` 1.x chưa có hàm trả thư mục được xem): thư mục
    bỏ `/` hai đầu rồi thêm một `/`. ACL sai dạng thì quillo không khởi động, nên ở đây chỉ bỏ qua mục rỗng."""
    rules = []
    for item in (part.strip() for part in spec.split(",")):
        group, sep, folder = item.partition(":")
        folder = folder.strip().strip("/")
        if sep and group.strip() and folder:
            rules.append((group.strip(), folder + "/"))
    return rules


def excerpt(text: str, phrases: list[str]) -> str:
    flat = " ".join(text.split())
    lower = flat.lower()
    start = min((lower.find(p.lower()) for p in phrases if p.lower() in lower), default=0)
    begin = max(0, start - EXCERPT // 3)
    piece = flat[begin:begin + EXCERPT].strip()
    return ("… " if begin else "") + piece + (" …" if begin + EXCERPT < len(flat) else "")


def register(app, ctx):
    rules = load_rules()
    by_id = {rule["id"]: rule for rule in rules}
    acl = acl_rules(ctx.settings.acl)

    def rows(user, selected: list[dict]) -> list[dict]:
        prefixes = sorted({folder for group, folder in acl if group in user.groups})
        found = []
        for rule in selected:
            patterns = [f"%{phrase}%" for phrase in rule["phrases"]]
            for row in ctx.db_query(SQL, {"patterns": patterns, "all": user.admin, "prefixes": prefixes}):
                found.append({"rule": rule["id"], "label": rule["label"], "severity": rule["severity"],
                              "doc_id": row["doc_id"], "filename": row["filename"], "chunk": row["chunk"],
                              "excerpt": excerpt(row["text"], rule["phrases"])})
        found.sort(key=lambda r: (SEVERITY[r["severity"]], r["filename"], r["chunk"], r["rule"]))
        return found

    @app.get("/ui/clauses")
    def clauses(request: Request, rule: str = "", user=Depends(ctx.require_user)):
        if rule and rule not in by_id:
            raise HTTPException(status_code=404, detail=f"Không có luật {rule}")
        found = rows(user, [by_id[rule]] if rule else rules)
        name = "_clause_rows.html" if request.headers.get("HX-Request") else "clauses.html"
        return ctx.templates.TemplateResponse(request, name, {"rules": rules, "rows": found, "selected": rule,
                                                              "user": user, "version": ctx.settings.version})
