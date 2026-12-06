---
title: "Feature flag theo khách: một extension, mỗi khách bật phần của mình"
level: basic
services: []
files:
  - path: starter/lawext/customer.py
    note: Bạn viết register(app, ctx)
  - path: starter/lawext/features.py
    note: Ba tính năng đã viết sẵn (không sửa)
  - path: starter/lawext/__init__.py
    note: Gói Python của extension (để trống)
  - path: tests/test_feature_flags.py
    note: Không sửa; quillo thật + Postgres/pgvector (DockerLab) + LLM và IdP giả
run:
  - uv run pytest tracks/fde/modules/10-rapid-prototyping/exercises/basic/03-feature-flags -q
---

## Mục tiêu

Extension `lawext` đã có ba tính năng và một khách thứ hai (bệnh viện) muốn dùng lại một phần. Chép extension thành hai
bản là bắt đầu của hai nhánh mã phải vá song song. Bạn giữ **một** mã nguồn, mỗi khách một tệp cấu hình quyết định tính
năng nào bật và cho nhóm nào. Hai điều khách quan tâm hơn cả: tính năng chưa bật thì người dùng **không thấy** nó tồn
tại, và một lỗi gõ trong tệp cấu hình phải lộ ra ngay lúc cài, không phải ba tuần sau qua điện thoại.

## Đề bài

Viết `starter/lawext/customer.py`: `register(app, ctx)` đọc `lawext.toml` trong thư mục `QUILLO_EXTENSIONS_PATH`
(`ctx.settings.extensions_path`, cạnh thư mục `lawext/`) một lần lúc api khởi động và gắn các tính năng trong
`starter/lawext/features.py` (`FEATURES`: tên → hàm nhận `ctx`, trả `APIRouter`). Extension nạp bằng
`QUILLO_EXTENSIONS=lawext.customer`. Không sửa `features.py`.

Định dạng `lawext.toml` (TOML, Python có sẵn `tomllib`):

```toml
customer = "lawfirm"          # bắt buộc, chuỗi không rỗng

[features.review]             # tên phải có trong FEATURES: clauses, export, review
enabled = true                # bắt buộc, true/false
groups = ["legal", "partners"]  # tuỳ chọn, danh sách tên nhóm (chuỗi không rỗng)
```

Quy tắc (test chấm đúng các quy tắc này):

1. Không có `lawext.toml` ⇒ api vẫn lên, mọi route của ba tính năng trả `404`.
2. Tính năng không nêu trong tệp, hoặc `enabled = false` ⇒ route của nó trả `404` với **mọi** người, kể cả admin.
3. `enabled = true`, không có `groups` ⇒ mọi người đã đăng nhập dùng được; chưa đăng nhập ⇒ `401`.
4. `enabled = true` có `groups` ⇒ admin và người thuộc ít nhất một nhóm trong danh sách dùng được; người đã đăng nhập
   khác nhận `404` (không phải `403`: người không được dùng không cần biết tính năng tồn tại); chưa đăng nhập ⇒ `401`.
   `groups = []` ⇒ chỉ admin. Tên nhóm như trong `QUILLO_ACL` (nhóm OIDC `/legal` là `legal`).
5. Tệp sai ⇒ **api không khởi động** (`register` ném lỗi, quillo báo `ExtensionError`) và thông báo lỗi nêu đúng chỗ sai:
   TOML hỏng (thông báo có chữ `lawext.toml`), khoá cấp gốc lạ (nêu tên khoá), thiếu `customer` (nêu `customer`), tính
   năng không có (nêu tên đã gõ), khoá lạ trong một tính năng (nêu tên khoá), `enabled` thiếu hoặc không phải bool
   (nêu `enabled`), `groups` không phải danh sách chuỗi (nêu `groups`).
6. Các route khác của quillo không đổi.

Cần Docker và image Postgres/pgvector của quillo (test skip kèm lệnh `docker pull` nếu thiếu).

## Tiêu chí đạt

`test_feature_flags.py`:

- `test_missing_config_disables_everything`: không có tệp ⇒ `/healthz` 200, ba route `404`.
- `test_flags_and_groups`: cấu hình của công ty luật; bảng mã HTTP mong đợi cho admin, chưa đăng nhập, nhóm `/legal`,
  `/finance`, `/it`.
- `test_other_customer`: cấu hình của bệnh viện chỉ bật `export` với `groups = []`.
- `test_bad_config_stops_startup`: 9 tệp sai, mỗi tệp một lỗi; `create_app` phải ném `ExtensionError` có thông báo nêu
  đúng chỗ sai.

## Gợi ý

### Gợi ý 1

`app.include_router(router, dependencies=[...])` gắn thêm dependency cho mọi route của router. Một dependency có thể tự
phụ thuộc `ctx.require_user`.

### Gợi ý 2

Kiểm hết tệp cấu hình trước khi gắn router nào. Nghĩ xem người đọc thông báo lỗi lúc 2 giờ sáng là ai và họ cần biết
gì để sửa.
