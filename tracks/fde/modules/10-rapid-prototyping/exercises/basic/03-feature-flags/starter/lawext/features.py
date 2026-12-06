"""Ba tính năng của extension `lawext` đã viết sẵn (không sửa tệp này). Mỗi hàm nhận `ctx` (ExtensionContext) và trả một
`APIRouter`; route nào cũng đòi đăng nhập (`ctx.require_user`)."""

import csv
import io

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import HTMLResponse, PlainTextResponse

KINDS = {"governing-law": "governed by", "termination": "terminat", "confidentiality": "confidential"}


def clauses(ctx) -> APIRouter:
    router = APIRouter()

    @router.get("/api/clauses")
    def count_clauses(type: str, user=Depends(ctx.require_user)):
        if type not in KINDS:
            raise HTTPException(status_code=422, detail=f"type phải là một trong {', '.join(KINDS)}")
        rows = ctx.db_query("SELECT count(*) AS n FROM chunks WHERE text ILIKE %s", (f"%{KINDS[type]}%",))
        return {"type": type, "chunks": rows[0]["n"]}

    return router


def export(ctx) -> APIRouter:
    router = APIRouter()

    @router.get("/ext/lawext/export.csv", response_class=PlainTextResponse)
    def export_documents(user=Depends(ctx.require_user)):
        rows = ctx.db_query("SELECT filename, size_bytes FROM documents ORDER BY filename", ())
        out = io.StringIO()
        writer = csv.writer(out)
        writer.writerow(["filename", "size_bytes"])
        writer.writerows([r["filename"], r["size_bytes"]] for r in rows)
        return out.getvalue()

    return router


def review(ctx) -> APIRouter:
    router = APIRouter()

    @router.get("/ext/lawext/review", response_class=HTMLResponse)
    def review_page(user=Depends(ctx.require_user)):
        rows = ctx.db_query("SELECT count(*) AS n FROM documents", ())
        return f"<h1>Bảng rà soát hợp đồng</h1><p>{rows[0]['n']} hợp đồng</p>"

    return router


FEATURES = {"clauses": clauses, "export": export, "review": review}
