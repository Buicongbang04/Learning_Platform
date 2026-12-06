---
title: "Đưa thay đổi chung về sản phẩm: patch cho quillo kèm test chứng minh"
level: intermediate
services: []
files:
  - path: starter/patches/.gitkeep
    note: Đặt các tệp .patch của bạn vào thư mục này
  - path: tests/workspace.py
    note: Dựng bản sao git của cây mã quillo (tag base) để bạn sửa và xuất patch
  - path: tests/test_upstream_patch.py
    note: Không sửa
run:
  - uv run python tracks/fde/modules/10-rapid-prototyping/exercises/intermediate/02-upstream-patch/tests/workspace.py ~/work/quillo
  - uv run pytest tracks/fde/modules/10-rapid-prototyping/exercises/intermediate/02-upstream-patch -q
---

## Mục tiêu

Sau một tuần ở công ty luật, bạn đã viết ba extension (`/api/clauses`, `/api/legal/ask`, bảng rà soát rủi ro) và cả ba
cùng gặp một việc: `ExtensionContext.db_query` không áp ACL, nên mỗi extension tự đọc lại `QUILLO_ACL` bằng mã của
riêng nó. Hai bản đọc lỏng hơn của quillo; một bản quên lọc hẳn. Đây không phải chuyện của riêng khách này: extension
nào liệt kê tài liệu ở khách nào có SSO cũng sẽ cần đúng thứ đó.

Thay đổi chung thuộc về sản phẩm. FDE không sửa nhánh chính của sản phẩm tại máy khách; FDE gửi cho đội sản phẩm một
**patch** họ áp được, đọc được, có test chứng minh và không mang theo chi tiết của khách. Đội sản phẩm nhận patch qua
email/ticket bằng `git am`, như nhiều dự án dùng `git format-patch`.

## Đề bài

Thêm vào quillo một hàm mới cho extension: **`ctx.allowed_prefixes(user)`**, rồi gửi thay đổi dưới dạng patch.

1. Dựng bản sao: `uv run python tracks/fde/modules/10-rapid-prototyping/exercises/intermediate/02-upstream-patch/tests/workspace.py <thư mục trống>`
   (thư mục sâu ít nhất 3 cấp, vd. `~/work/quillo`). Script chép `tracks/fde/product` (bỏ `dist/`), commit một lần và gắn
   tag `base`. Sửa trong bản sao, **không** sửa `tracks/fde/product` của repo.
2. Chạy test sản phẩm trong bản sao từ gốc repo: `PYTHONPATH=$PWD uv run python -m pytest <bản sao>/tests -q`.
3. Commit (1–3 commit), rồi `git -C <bản sao> format-patch base -o tracks/fde/modules/10-rapid-prototyping/exercises/intermediate/02-upstream-patch/starter/patches`.

Hành vi cần có (test ẩn chấm đúng các điều này):

- `ExtensionContext` có trường `allowed_prefixes`: gọi `ctx.allowed_prefixes(user)` với `User` (như `require_user` trả)
  ⇒ `None` nếu `user` là admin (xem tất cả); ngược lại danh sách **đã sắp xếp, không trùng** các tiền tố thư mục (có `/`
  cuối) mà `user` được xem theo `QUILLO_ACL`, `[]` khi không được xem gì. Đúng **cùng quy tắc** mà `/api/ask` và
  `/api/documents` đang dùng (kể cả một nhóm có nhiều thư mục, người thuộc nhiều nhóm, thư mục lồng như
  `legal/contracts/`).
- Mỗi lần gọi trả một danh sách mới: extension sửa danh sách đã nhận không ảnh hưởng lần gọi sau.
- Hành vi hiện có của quillo không đổi.

Quy tắc cho patch (test chấm đúng các quy tắc này):

1. Các tệp `starter/patches/*.patch` (1–3 tệp, áp theo thứ tự tên) áp sạch bằng `git am` lên tag `base` dựng từ cây
   quillo **hiện tại** của repo.
2. Chỉ sửa `src/quillo/` (`.py`, `.html`, `.css`, `.js`), `tests/*.py` và `README.md`; phải sửa `README.md` (mục
   Extension mô tả hàm mới) và có ít nhất một tệp `tests/test_*.py`.
3. Test của patch phải **hỏng** trên quillo chưa sửa (chép mọi tệp `tests/` mà patch thêm hoặc sửa vào bản `base`, rồi
   chạy các tệp `tests/test_*.py` trong số đó): pytest phải báo ít nhất một test `failed` (lỗi import hay lỗi thu thập
   không tính). Sau khi áp patch, chúng phải **đạt**.
4. Sau khi áp patch, test sản phẩm vẫn xanh (bỏ `test_release.py`, `test_packaging.py`, `test_chart.py` và test
   Keycloak end-to-end cho nhanh; đội sản phẩm chạy đủ trong CI của họ).
5. Mỗi commit: tiêu đề 1–72 ký tự, không bắt đầu bằng `WIP`, `fixup!`, `squash!`; phần thân ≥ 30 từ giải thích **vì
   sao** (bằng chứng từ hiện trường, ảnh hưởng, vì sao an toàn).
6. Không mang chi tiết của khách vào sản phẩm: phần bạn viết trong patch (header gồm tên tác giả, commit message, và các
   dòng được thêm `+`) không chứa
   `lawfirm`, `lawext`, `riskreview`, `công ty luật`, `cong ty luat`, `hop-dong`, `hợp đồng của khách`,
   `phòng pháp chế`, `staging của khách` (không phân biệt hoa thường).

Cần `git` và Docker với image Postgres/pgvector của quillo (hai test chạy test sản phẩm skip kèm lệnh `docker pull` nếu
thiếu). Cả bài ~75 s.

## Tiêu chí đạt

`test_upstream_patch.py`, mỗi test dựng lại bản `base` trong thư mục tạm rồi `git am` patch của bạn:

- `test_patch_applies_and_stays_generic`: quy tắc 1, 2, 5, 6.
- `test_allowed_prefixes_and_product_tests`: một test ẩn dùng `ctx.allowed_prefixes` trong một extension thử với ACL có
  nhiều thư mục và năm loại người dùng, so với `/api/documents`; rồi test sản phẩm (quy tắc 4).
- `test_new_tests_fail_without_the_change`: quy tắc 3.

## Gợi ý

### Gợi ý 1

Quillo đã tính đúng thứ này ở một chỗ cho `/api/ask` và `/api/documents`. Thay đổi tốt nhất là thay đổi nhỏ nhất làm lộ
chỗ đó ra, không phải một bộ đọc ACL thứ hai.

### Gợi ý 2

Viết test trước, chạy nó trên `base` để thấy nó hỏng vì đúng lý do bạn muốn (không phải vì lỗi cú pháp), rồi mới sửa mã.

### Gợi ý 3

Đọc commit message của bạn như một kỹ sư sản phẩm chưa từng gặp khách này: họ có hiểu vấn đề, tin bằng chứng, và biết
patch có làm hỏng gì không?
