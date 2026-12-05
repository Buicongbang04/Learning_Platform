# Lời giải: GET /api/clauses lọc điều khoản theo loại, đúng ACL

## Hướng làm

1. **Kiểu của `type`.** Khai báo `type: Literal[...]` với đúng năm giá trị và `Query()` không mặc định: FastAPI tự trả
   `422` cho giá trị lạ, thiếu, sai hoa thường, và không chuỗi nào của người dùng tới được SQL ngoài cụm từ đã định sẵn.
2. **ACL trong SQL.** `db_query` không áp ACL, nên extension phải tự làm. Đọc `ctx.settings.acl` (cùng chuỗi
   `QUILLO_ACL` mà quillo dùng), lấy các thư mục của nhóm người gọi, rồi đặt điều kiện
   `%(all)s OR EXISTS (SELECT 1 FROM unnest(%(prefixes)s::text[]) p WHERE starts_with(d.filename, p))`. Admin truyền
   `all = true`; người không thuộc nhóm nào truyền mảng rỗng nên không thấy gì. Lọc ở database thay vì lấy hết về Python
   để không kéo đoạn của tài liệu bí mật qua tiến trình chỉ để vứt đi, và để `LIMIT`/phân trang sau này còn đúng.
3. **Khớp cụm từ.** `c.text ILIKE ANY(%(patterns)s)` với `%cụm%` cho từng cụm của loại; truyền mảng qua `params`.
4. **Hình dạng kết quả.** `SELECT d.id AS doc_id, d.filename, c.chunk, c.text … ORDER BY d.filename, c.chunk` trả đúng
   bốn khoá; `count` là độ dài mảng.

Mã: `lawext/clauses.py` cạnh tệp này.

## Chỗ hay sai

- Quên ACL: endpoint chạy đúng với admin, và lộ hợp đồng của Phòng Tài chính cho luật sư. Đây là lỗi thật phổ biến
  nhất của extension, vì mọi ví dụ "chạy được" đều thử bằng token admin.
- Lọc bằng `filename LIKE 'legal%'`: khớp cả `legal-archive/…`. Tiền tố phải kết thúc bằng `/`, và `starts_with`
  không coi `_`/`%` trong tên thư mục là ký tự đại diện.
- Tự viết lại bộ đọc `QUILLO_ACL` lỏng hơn của quillo (bản ở đây cũng vậy: không kiểm tên nhóm như `quillo.acl.parse`).
  Ba extension mỗi cái một bộ đọc là mầm của lỗi lệch quyền; bài intermediate 02 đưa việc này về sản phẩm.

## Phương án khác

- Dùng `ctx.ask` khi khách cần câu trả lời có trích dẫn: nó đã áp ACL. Ở đây khách cần **danh sách đầy đủ**, không phải
  top-k theo độ gần ngữ nghĩa, nên truy vấn trực tiếp đúng hơn.
- Khi danh sách cụm từ do luật sư sửa thường xuyên, đưa nó ra tệp cấu hình (như bài intermediate 01) thay vì hằng số
  trong mã.
