"""Extension của công ty luật: `POST /api/legal/ask` hỏi đáp với prompt pháp chế của khách.

Chỉ dùng API công khai của quillo (`ExtensionContext`): embed và chat gọi thẳng model server theo `ctx.settings`, truy hồi
bằng `ctx.db_query` có điều kiện ACL trong chính câu truy vấn. Hai template trong `templates/` do luật sư của khách viết."""

import re
from pathlib import Path

import httpx
from fastapi import Depends
from jinja2 import Environment, FileSystemLoader
from pydantic import BaseModel, Field

TEMPLATES = Path(__file__).resolve().parent / "templates"
QUERY_PREFIX = "search_query: "
NOT_FOUND = "Không tìm thấy điều khoản liên quan trong tài liệu bạn được xem."
MARKER = re.compile(r"\[(\d+)\]")
SEARCH = ("WITH visible AS MATERIALIZED ("
          "SELECT c.doc_id, c.chunk, c.text, d.filename, c.embedding FROM chunks c JOIN documents d ON d.id = c.doc_id "
          "WHERE %(all)s OR EXISTS (SELECT 1 FROM unnest(%(prefixes)s::text[]) p WHERE starts_with(d.filename, p))) "
          "SELECT doc_id, chunk, text, filename FROM visible "
          "ORDER BY embedding <=> %(query)s::vector LIMIT %(top_k)s")


class LegalQuestion(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    top_k: int = Field(default=4, ge=1, le=8)


def acl_rules(spec: str) -> list[tuple[str, str]]:
    rules = []
    for item in (part.strip() for part in spec.split(",")):
        group, _, folder = item.partition(":")
        if group.strip() and folder.strip("/ "):
            rules.append((group.strip(), folder.strip(" /") + "/"))
    return rules


def vector(values: list[float]) -> str:
    return "[" + ",".join(f"{v:.7g}" for v in values) + "]"


def cited(answer: str, passages: list[dict]) -> list[dict]:
    numbers = []
    for match in MARKER.finditer(answer):
        n = int(match.group(1))
        if 1 <= n <= len(passages) and n not in numbers:
            numbers.append(n)
    return [{"n": n, "doc_id": passages[n - 1]["doc_id"], "filename": passages[n - 1]["filename"],
             "chunk": passages[n - 1]["chunk"]} for n in numbers]


def register(app, ctx):
    settings = ctx.settings
    rules = acl_rules(settings.acl)
    env = Environment(loader=FileSystemLoader(TEMPLATES))
    system = (TEMPLATES / "legal_system.txt").read_text(encoding="utf-8").strip()
    user_template = env.get_template("legal_user.j2")

    def post(base: str, path: str, body: dict) -> dict:
        with httpx.Client(base_url=base.rstrip("/"), timeout=settings.http_timeout_s) as client:
            response = client.post(path, json=body)
            response.raise_for_status()
            return response.json()

    @app.post("/api/legal/ask")
    def legal_ask(body: LegalQuestion, user=Depends(ctx.require_user)):
        [item] = post(settings.embed_url, "/v1/embeddings", {"input": [QUERY_PREFIX + body.question]})["data"]
        prefixes = sorted({folder for group, folder in rules if group in user.groups})
        passages = ctx.db_query(SEARCH, {"all": user.admin, "prefixes": prefixes, "query": vector(item["embedding"]),
                                         "top_k": body.top_k})
        if not passages:
            return {"answer": NOT_FOUND, "citations": []}
        numbered = [{"n": i, "filename": p["filename"], "text": p["text"]} for i, p in enumerate(passages, start=1)]
        messages = [{"role": "system", "content": system},
                    {"role": "user", "content": user_template.render(question=body.question, passages=numbered).strip()}]
        reply = post(settings.llm_url, "/v1/chat/completions",
                     {"messages": messages, "max_tokens": 400, "temperature": 0})
        answer = reply["choices"][0]["message"]["content"].strip()
        return {"answer": answer, "citations": cited(answer, passages)}
