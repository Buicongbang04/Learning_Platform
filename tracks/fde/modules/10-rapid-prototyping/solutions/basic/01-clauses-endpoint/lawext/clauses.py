"""Extension của công ty luật: `GET /api/clauses?type=<loại>` trả các đoạn (chunk) chứa cụm từ của loại điều khoản,
chỉ trong tài liệu người gọi được xem theo `QUILLO_ACL`."""

from typing import Literal

from fastapi import Depends, Query

PHRASES = {
    "governing-law": ("governed by", "governing law"),
    "termination": ("terminate", "termination"),
    "confidentiality": ("confidential",),
    "non-compete": ("non-compete", "not compete", "noncompetition"),
    "liability-cap": ("limitation of liability", "in no event shall"),
}
ClauseType = Literal["governing-law", "termination", "confidentiality", "non-compete", "liability-cap"]
SQL = ("SELECT d.id AS doc_id, d.filename, c.chunk, c.text FROM chunks c JOIN documents d ON d.id = c.doc_id "
       "WHERE c.text ILIKE ANY(%(patterns)s) "
       "AND (%(all)s OR EXISTS (SELECT 1 FROM unnest(%(prefixes)s::text[]) p WHERE starts_with(d.filename, p))) "
       "ORDER BY d.filename, c.chunk")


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


def register(app, ctx):
    rules = acl_rules(ctx.settings.acl)

    @app.get("/api/clauses")
    def clauses(type: ClauseType = Query(), user=Depends(ctx.require_user)):
        prefixes = sorted({folder for group, folder in rules if group in user.groups})
        patterns = [f"%{phrase}%" for phrase in PHRASES[type]]
        rows = ctx.db_query(SQL, {"patterns": patterns, "all": user.admin, "prefixes": prefixes})
        return {"type": type, "count": len(rows), "clauses": rows}
