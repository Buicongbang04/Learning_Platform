---
title: "Extension đầu tiên: GET /api/clauses lọc điều khoản theo loại, đúng ACL"
level: basic
services: []
files:
  - path: starter/lawext/clauses.py
    note: Bạn viết register(app, ctx)
  - path: starter/lawext/__init__.py
    note: Gói Python của extension (để trống)
  - path: tests/test_clauses_endpoint.py
    note: Không sửa; quillo thật + Postgres/pgvector (DockerLab) + LLM và IdP giả
run:
  - uv run pytest tracks/fde/modules/10-rapid-prototyping/exercises/basic/01-clauses-endpoint -q
---

## Mục tiêu

Sau buổi demo, trưởng Phòng Pháp chế của công ty luật hỏi: "tôi muốn mở danh sách mọi đoạn có điều khoản chấm dứt trong
kho hợp đồng, không phải hỏi từng câu". Đây là thứ quillo không có, và cũng không đáng đưa vào sản phẩm cho mọi khách
(loại điều khoản là của nghề luật). Cách làm đúng là một **extension**: mã của khách chạy trong quillo qua API extension
công khai, không sửa (fork) mã sản phẩm, nên lần nâng cấp sau vẫn dùng được. Cái bẫy của extension là quyền: `db_query`
trả mọi dòng, không biết người gọi được xem gì.

## Đề bài

Viết `starter/lawext/clauses.py`: hàm `register(app, ctx)` thêm route `GET /api/clauses?type=<loại>`. Extension được nạp
như ở khách: `QUILLO_EXTENSIONS=lawext.clauses`, `QUILLO_EXTENSIONS_PATH` trỏ vào `starter/`. Đọc mục **Extension** và
mục ACL (`QUILLO_ACL`) trong [README sản phẩm](../../../../../product/README.md) trước: `ExtensionContext` có `settings`,
`db_query(sql, params)`, `require_user`, `templates`, `ask`. Schema bảng `documents` và `chunks` ở
[`migrations/0001_init.sql`](../../../../../product/migrations/0001_init.sql).

Loại điều khoản và cụm từ (một đoạn thuộc loại khi văn bản của đoạn **chứa** ít nhất một cụm, không phân biệt hoa thường):

| `type` | Cụm từ |
| --- | --- |
| `governing-law` | `governed by`, `governing law` |
| `termination` | `terminate`, `termination` |
| `confidentiality` | `confidential` |
| `non-compete` | `non-compete`, `not compete`, `noncompetition` |
| `liability-cap` | `limitation of liability`, `in no event shall` |

Quy tắc (test chấm đúng các quy tắc này):

1. Phải đăng nhập (token admin hoặc token OIDC như mọi API của quillo): chưa đăng nhập ⇒ `401`.
2. `type` bắt buộc và phải là **đúng** một trong năm giá trị trên (phân biệt hoa thường); sai hay thiếu ⇒ `422`.
3. Chỉ trả đoạn của tài liệu người gọi **được xem theo `QUILLO_ACL`**, cùng quy tắc với `/api/documents`: admin xem
   mọi tài liệu; người dùng xem tài liệu có đường dẫn bắt đầu bằng thư mục của nhóm mình (người trong nhiều nhóm xem hợp
   các thư mục); tài liệu không nằm trong thư mục nào của ACL chỉ admin thấy; người không thuộc nhóm nào của ACL không
   thấy gì.
4. Trả `200` với JSON `{"type": <type>, "count": <số đoạn>, "clauses": [...]}`, mỗi phần tử có **đúng** bốn khoá
   `doc_id`, `filename`, `chunk`, `text` (giá trị như trong bảng `documents`/`chunks`), sắp theo `filename` rồi `chunk`
   tăng dần. Một hợp đồng dài có thể cho nhiều đoạn.
5. Extension không được làm hỏng API sẵn có (`/api/documents`, `/api/ask` vẫn chạy).

Cần Docker và image Postgres/pgvector của quillo (test skip kèm lệnh `docker pull` nếu thiếu).

## Tiêu chí đạt

`test_clauses_endpoint.py`, mỗi test dựng một database mới, nạp 7 tài liệu ở các thư mục `legal/`, `finance/`, `hr/` và
gốc, rồi:

- `test_clauses_by_type_and_acl`: với admin và bốn người dùng OIDC (nhóm `/legal`, `/finance`, cả hai, `/it`) và mọi
  `type`, kết quả trùng khớp đáp án tính lại từ bảng `chunks`.
- `test_clauses_rejects_bad_requests`: `401` khi chưa đăng nhập, `422` cho `type` sai, thiếu, sai hoa thường hay có
  chuỗi lạ; `/api/documents` và `/api/ask` vẫn chạy.

## Gợi ý

### Gợi ý 1

Đọc lại câu "**không** áp ACL" ở mục Extension của README sản phẩm. Người dùng đã đăng nhập có `user.admin` và
`user.groups`; cấu hình ACL nằm trong `ctx.settings`. Lọc trong chính câu SQL tốt hơn lọc trong Python sau khi đã lấy
hết dòng về.

### Gợi ý 2

FastAPI tự trả `422` khi tham số query không khớp kiểu khai báo. Truyền giá trị người dùng vào SQL qua `params`, đừng
ghép chuỗi.
