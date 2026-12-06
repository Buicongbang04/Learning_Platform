---
title: "Hiện trường: đưa bảng rà soát điều khoản rủi ro lên máy staging của công ty luật"
level: intermediate
services: []
files:
  - path: starter/deploy.sh
    note: Bạn viết (chạy trên laptop, tới máy staging qua SSH)
  - path: starter/riskreview/board.py
    note: Extension bảng rà soát (htmx) bạn đã viết ở văn phòng
  - path: starter/riskreview/rules.yaml
    note: Bảng luật rủi ro của Phòng Pháp chế
  - path: starter/riskreview/templates/risk_board.html
    note: Trang bảng
  - path: starter/riskreview/templates/_risk_rows.html
    note: Các dòng htmx
  - path: tests/test_risk_review_staging.py
    note: Không sửa; chạy thẳng tệp này để dựng máy staging và tự thử
run:
  - nice -n 15 uv run python -m fdekit prepare lawfirm-staging
  - nice -n 15 uv run python tracks/fde/product/release.py build --version 1.0.0 --out tracks/fde/product/dist
  - nice -n 15 uv run python -m fdekit derive 10-rapid-prototyping-lawfirm
  - uv run pytest tracks/fde/modules/10-rapid-prototyping/exercises/intermediate/01-risk-review-staging -q
  - uv run python -m fdekit leftovers
---

## Mục tiêu

Thứ Sáu này bạn demo "bảng rà soát điều khoản rủi ro" cho trưởng Phòng Pháp chế: một trang liệt kê mọi đoạn hợp đồng
khớp các luật rủi ro do luật sư tự định nghĩa (độc quyền, chấm dứt đơn phương, phạt vi phạm…), lọc theo luật bằng htmx.
Extension chạy trơn tru trên laptop của bạn. Thứ Tư bạn đưa nó lên máy staging của khách để luật sư dùng thử trước buổi
demo. Bạn bật extension, khởi động lại, và IT khách nhắn: **"API không lên sau khi bật extension."**

Prototype cho khách được chấm ở máy của khách, không ở laptop. Bài này là lần triển khai đó, kèm hai yêu cầu của người
dùng thật: luật sư tự thêm luật mà không cần gọi bạn, và lần triển khai sau của bạn không xoá mất luật họ đã thêm.

## Đề bài

Máy staging: hồ sơ `lawfirm-staging` (Ubuntu 22.04, không ra internet, chỉ có registry nội bộ của khách; xem
[setup/fde/README.md](../../../../../../../setup/fde/README.md)), snapshot `10-rapid-prototyping-lawfirm`: quillo 1.0.0
cài bằng compose ở `/home/fde/quillo-1.0.0` theo mục "Cài từ bundle" của
[README sản phẩm](../../../../../product/README.md), Phòng Pháp chế đã nạp 6 hợp đồng vào `hop-dong/`. `fde` có sudo.
Extension của bạn nằm trong `starter/riskreview/`, nạp theo mục **Extension** của README sản phẩm (gói `riskreview`,
module `riskreview.board`); route `/ext/risk/` (trang) và `/ext/risk/rows?rule=<id>` (các dòng `<tr>` cho htmx, bỏ
`rule` thì mọi luật). Bạn được sửa mọi tệp trong `starter/`, trừ một điều: `rules.yaml` là tệp luật sư đang dùng, giữ
định dạng YAML hiện tại với `rules:` là khoá cuối cùng của tệp và mỗi luật là một phần tử danh sách thụt hai dấu cách
(test nối luật mới đúng theo dạng đó, xem bước 4).

Viết `starter/deploy.sh` (POSIX `sh`). Test chạy nó **trên laptop** trong sandbox (chỉ `$WORK` ghi được, không có mạng
ra ngoài: pip, uv và proxy đều trỏ vào cổng chết) với `SSH` (lệnh ssh tới `fde@` máy staging; `$SSH "lệnh"` chạy một
lệnh ở đó, stdin/stdout đi qua được), `SRC` (thư mục chứa `riskreview/` và `deploy.sh`, tức `starter/`, chỉ đọc),
`WORK` (thư mục làm việc trống). Mỗi lần chạy ≤ 150 s và phải thoát `0`.

Test làm theo thứ tự:

1. Boot snapshot, chờ `/healthz` 200 (`"version": "1.0.0"`), ghi lại danh sách tài liệu và ba giá trị
   `QUILLO_ADMIN_TOKEN`, `QUILLO_DB_PASSWORD`, `QUILLO_VERSION` trong `.env`.
2. Chạy `deploy.sh`; chờ `/healthz` 200 (≤ 120 s).
3. Kiểm bảng (mục "Tiêu chí đạt") với luật trong `SRC/riskreview/rules.yaml`.
4. **Luật sư thêm luật**: một luật mới (id ngẫu nhiên mỗi lần chạy, một cụm từ có trong hợp đồng) được nối vào cuối
   `/home/fde/quillo-1.0.0/extensions/riskreview/rules.yaml` bằng user `fde`, đúng khối này (`<id>`, `<cụm từ>` thay
   theo lần chạy):

   ```yaml
     - id: kiem-tra-<id>
       label: Luật thử <id>
       severity: thap
       phrases:
         - <cụm từ>
   ```

   rồi **IT tạo lại container api** bằng
   đúng lệnh họ quen dùng: `cd /home/fde/quillo-1.0.0 && docker compose up -d --no-deps --force-recreate api`. Kiểm bảng
   với luật cũ + luật mới.
5. Chạy `deploy.sh` lần hai (bạn triển khai bản sửa sau buổi dùng thử). Api phải chạy mã extension vừa chép, nên
   container api phải được tạo lại trong lần chạy này (test so ID container trước và sau). Kiểm bảng: luật luật sư đã
   thêm **phải còn**.
6. Ba giá trị `.env` ở bước 1 không đổi, danh sách tài liệu không đổi.

Quy tắc của bảng (extension đã làm đúng, đừng làm hỏng): mỗi dòng là một cặp (luật, đoạn hợp đồng) mà văn bản đoạn chứa
ít nhất một cụm từ của luật, không phân biệt hoa thường; dòng là `<tr data-rule="<id>" data-file="<tên tài liệu>"
data-chunk="<số đoạn>">`, không trùng. Bảng chỉ hiện đoạn của tài liệu người xem được phép, cùng quy tắc với
`/api/ask`: admin thấy hết; người dùng SSO thấy tài liệu có đường dẫn bắt đầu bằng thư mục mà `QUILLO_ACL` gán cho
nhóm của họ (`nhóm:thư_mục`, cách nhau bằng dấu phẩy); tài liệu không khớp thư mục nào chỉ admin thấy. Staging chưa bật
SSO nên trên máy chỉ có token admin; quy tắc ACL được kiểm trên laptop (mục "Tiêu chí đạt").

Chạy thẳng tệp test (`PYTHONPATH=. uv run python tracks/fde/modules/10-rapid-prototyping/exercises/intermediate/01-risk-review-staging/tests/test_risk_review_staging.py`)
để dựng đúng máy đó, có lệnh SSH và cổng quillo, rồi thử tay. Cả bài ~40 s trên máy của repo.

## Tiêu chí đạt

`test_risk_board_on_staging`:

- Trước khi boot máy: test nạp `riskreview/board.py` của bạn trên laptop, gọi `register` với một ctx giả
  (`QUILLO_ACL="legal:hop-dong/legal/, finance:/hop-dong/finance"`, `db_query` trả mọi đoạn khớp ở bốn tài liệu trong
  `hop-dong/legal/`, `hop-dong/finance/`, `hop-dong/` và `hop-dong/legal-old/`) và kiểm `/ext/risk/rows` cho admin,
  người nhóm `legal`, `finance`, cả hai, và nhóm không có trong ACL: mỗi người thấy đúng tài liệu theo quy tắc ACL ở
  trên (`legal-old/` không thuộc `legal/`).
- `deploy.sh` thoát `0` cả hai lần; sau mỗi lần quillo 1.0.0 trả `/healthz` 200; lần thứ hai container api được tạo
  lại.
- `/ext/risk/rows` (token admin) trả đúng tập dòng mong đợi tính lại từ bảng `chunks` trong máy, không thiếu, không
  thừa, không trùng; `?rule=<id>` trả đúng các dòng của luật đó. Kiểm sau lần chạy đầu, sau khi luật sư thêm luật và IT
  tạo lại container, và sau lần chạy thứ hai.
- `/ext/risk/` (token admin) trả trang có `hx-get="/ext/risk/rows"`; `/ext/risk/rows` không có token ⇒ `401`.
- `rules.yaml` ở đường dẫn trên tồn tại, thuộc `fde` và `fde` ghi được; luật luật sư thêm còn sau lần triển khai thứ hai.
- `QUILLO_ADMIN_TOKEN`, `QUILLO_DB_PASSWORD`, `QUILLO_VERSION` không đổi; tài liệu không đổi.

## Gợi ý

### Gợi ý 1

Đọc log của container api trước khi sửa gì.

### Gợi ý 2

Lệnh của IT ở bước 4 không có `-f`. Cấu hình nào làm cho `docker compose` trong thư mục đó luôn nạp đúng các tệp compose
mà không cần ai nhớ cờ?

### Gợi ý 3

Một script triển khai chạy lần hai phải ra cùng trạng thái, không ghi đè thứ người dùng đã sửa, và nếu api không lên
thì để lại máy như trước khi chạy.
