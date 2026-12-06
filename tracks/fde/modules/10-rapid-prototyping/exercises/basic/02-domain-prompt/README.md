---
title: "Prompt pháp chế của khách qua extension, không đụng prompt của sản phẩm"
level: basic
services: []
files:
  - path: starter/lawext/legal_ask.py
    note: Bạn viết register(app, ctx)
  - path: starter/lawext/templates/legal_system.txt
    note: System prompt do luật sư của khách viết (không sửa)
  - path: starter/lawext/templates/legal_user.j2
    note: Template Jinja cho tin nhắn của người dùng (không sửa)
  - path: tests/test_domain_prompt.py
    note: Không sửa; quillo thật + Postgres/pgvector (DockerLab) + LLM giả ghi lại mọi request + IdP giả
run:
  - uv run pytest tracks/fde/modules/10-rapid-prototyping/exercises/basic/02-domain-prompt -q
---

## Mục tiêu

Luật sư của công ty luật dùng thử quillo một tuần và có hai yêu cầu: trả lời bằng tiếng Việt nhưng **trích nguyên văn**
câu điều khoản tiếng Anh, và khi không đủ căn cứ thì nói đúng một câu cố định để họ lọc được. Prompt mặc định của quillo
phục vụ mọi khách, không ai sửa nó cho một khách. Bạn đưa prompt theo domain vào một endpoint riêng của extension, giữ
nguyên truy hồi và ACL của sản phẩm, và chứng minh được prompt gửi đi đúng là prompt luật sư đã duyệt.

## Đề bài

Viết `starter/lawext/legal_ask.py`: `register(app, ctx)` thêm `POST /api/legal/ask`. Extension nạp bằng
`QUILLO_EXTENSIONS=lawext.legal_ask`, `QUILLO_EXTENSIONS_PATH` trỏ vào `starter/`. Hai template trong
`starter/lawext/templates/` do luật sư viết: **không sửa** chúng (test dựng prompt mong đợi từ chính hai tệp này).
Mục **Extension**, **API** (`/api/ask`) và ACL trong [README sản phẩm](../../../../../product/README.md) mô tả những gì
bạn dùng được; `ctx.settings` có `llm_url`, `embed_url`, `http_timeout_s` (model server tương thích OpenAI, như quillo
dùng).

Quy tắc (test chấm đúng các quy tắc này):

1. Phải đăng nhập, chưa đăng nhập ⇒ `401`. Body JSON `{"question": <chuỗi 1–2000 ký tự>, "top_k": <số nguyên 1–8,
   mặc định 4>}`; sai ⇒ `422`.
2. **Truy hồi như quillo**: embed `"search_query: " + question` qua `POST <embed_url>/v1/embeddings`, lấy `top_k` đoạn
   gần nhất theo khoảng cách cosine **trong số đoạn người hỏi được xem theo `QUILLO_ACL`** (cùng quy tắc với
   `/api/ask`; admin xem tất cả). Kết quả phải trùng với truy hồi của chính quillo cho cùng câu hỏi và người hỏi.
3. Không có đoạn nào người hỏi được xem ⇒ trả `{"answer": "Không tìm thấy điều khoản liên quan trong tài liệu bạn được
   xem.", "citations": []}` và **không** gọi LLM.
4. Ngược lại gọi `POST <llm_url>/v1/chat/completions` **đúng một lần**, `temperature` `0`, `messages` gồm đúng hai tin:
   `system` = nội dung `legal_system.txt` (bỏ khoảng trắng hai đầu); `user` = `legal_user.j2` render với `question` và
   `passages` (mảng các đoạn theo thứ tự truy hồi, mỗi đoạn có `n` đánh từ 1, `filename`, `text`), bỏ khoảng trắng hai
   đầu. Văn bản giữ nguyên ký tự (hợp đồng có `&`, `<`, `"`): prompt không phải HTML.
5. Trả `{"answer": <nội dung LLM trả, bỏ khoảng trắng hai đầu>, "citations": [...]}`. `citations` lấy từ các dấu `[n]`
   trong câu trả lời theo thứ tự xuất hiện lần đầu, bỏ trùng và bỏ số ngoài `1..số đoạn`; mỗi phần tử
   `{"n", "doc_id", "filename", "chunk"}` của đoạn thứ `n`. Không có `[n]` hợp lệ thì mảng rỗng.
6. `/api/ask` của quillo giữ nguyên prompt mặc định.

Cần Docker và image Postgres/pgvector của quillo (test skip kèm lệnh `docker pull` nếu thiếu).

## Tiêu chí đạt

`test_domain_prompt.py` nạp 7 hợp đồng ở `legal/`, `finance/`, `hr/` rồi:

- `test_prompt_sent_to_llm`: với admin và người dùng OIDC nhóm `/legal`, `/finance`, `messages` gửi tới LLM giả trùng
  từng ký tự với prompt dựng lại từ template và truy hồi chuẩn của quillo; một lần gọi LLM mỗi câu hỏi; `/api/ask` vẫn
  dùng prompt mặc định.
- `test_answer_and_citations`: `answer` nguyên văn, `citations` đúng quy tắc 5, người không được xem gì nhận câu cố
  định mà LLM không bị gọi.
- `test_rejects_bad_requests`: `401` và các ca `422`.

## Gợi ý

### Gợi ý 1

`ctx.ask` áp ACL nhưng dùng prompt của sản phẩm, nên ở đây nó không đủ. Đọc cách quillo truy hồi trong
`tracks/fde/product/src/quillo/rag.py` và `db.py` để làm lại phần đó bằng API của extension.

### Gợi ý 2

`ctx.templates` của extension bật autoescape vì nó dành cho trang HTML. Prompt gửi model là văn bản thuần.
