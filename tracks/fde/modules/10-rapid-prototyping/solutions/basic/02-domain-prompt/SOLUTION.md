# Lời giải: prompt pháp chế của khách qua extension

## Hướng làm

1. **Body có kiểm.** Model Pydantic `question: str = Field(min_length=1, max_length=2000)`,
   `top_k: int = Field(default=4, ge=1, le=8)`; FastAPI trả `422` cho mọi ca sai.
2. **Truy hồi bằng API của extension.** Gọi embed server trực tiếp (`httpx` tới `ctx.settings.embed_url`, timeout
   `http_timeout_s`) với tiền tố `search_query: ` giống `quillo.rag.QUERY_PREFIX`. Truy vấn vector qua `ctx.db_query`,
   lọc ACL **trước** khi sắp theo khoảng cách (CTE `MATERIALIZED` chỉ gồm đoạn được xem, rồi `ORDER BY embedding <=>
   query LIMIT top_k`). Lọc sau khi đã lấy top-k là lỗi kinh điển: người dùng nhóm `finance` có thể nhận 0 đoạn dù kho có
   tài liệu tài chính, vì top-k toàn cục toàn là hợp đồng pháp chế.
3. **Prompt.** Jinja `Environment` riêng **không** autoescape, nạp từ thư mục `templates/` của extension; system prompt
   đọc nguyên tệp và `strip()`. Đánh số đoạn từ 1 khớp với `[n]` trong prompt.
4. **Không có đoạn ⇒ không gọi model.** Trả câu cố định ngay: tiết kiệm một lần sinh trên CPU (vài giây) và loại trường
   hợp model bịa khi prompt rỗng.
5. **Trích dẫn.** `re.finditer(r"\[(\d+)\]")`, giữ thứ tự xuất hiện, bỏ trùng và số ngoài phạm vi.

Mã: `lawext/legal_ask.py` và `templates/` cạnh tệp này.

## Chỗ hay sai

- Dùng `ctx.templates` (autoescape cho HTML): `&` thành `&amp;`, `"Confidential Information"` thành `&#34;…`. Model vẫn
  trả lời, nhưng câu trích "nguyên văn" mà luật sư yêu cầu không còn nguyên văn. Test có hợp đồng chứa `&`, `<`, `"`
  để bắt lỗi này.
- Sửa `quillo.rag.SYSTEM_PROMPT` lúc chạy (monkeypatch) cho nhanh: đổi hành vi `/api/ask` cho mọi người dùng, và mất ở
  lần nâng cấp kế tiếp. Extension chỉ thêm, không sửa sản phẩm.
- Quên `temperature 0`: câu "Không tìm thấy…" mà luật sư dùng để lọc không còn ổn định giữa các lần hỏi.

## Phương án khác

- Nếu nhiều khách cần prompt riêng, đó là tín hiệu cho đội sản phẩm: một cấu hình `QUILLO_PROMPT_DIR` chính thức tốt hơn
  mỗi khách một extension chép lại truy hồi. Ghi nhận như một issue có bằng chứng (bài intermediate 02 và advanced 02).
- Giữ hai template trong repo của khách cùng một bộ eval nhỏ (module 09): mỗi lần luật sư sửa prompt, chạy lại eval
  trước khi đưa lên máy thật.
