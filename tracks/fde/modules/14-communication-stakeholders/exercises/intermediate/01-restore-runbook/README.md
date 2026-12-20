---
title: "Runbook khôi phục chạy được: bộ chấm làm theo đúng từng bước"
level: intermediate
services: []
files:
  - path: starter/runbook.md
    note: Bạn viết runbook (phần chữ cho người trực, khối sh runbook để chạy)
  - path: tests/test_restore_runbook.py
    note: Không sửa; chạy thẳng tệp này để dựng máy bệnh viện ngay sau sự cố và tự thử
run:
  - nice -n 15 uv run python tracks/fde/product/release.py build --version 1.0.0 --out tracks/fde/product/dist
  - nice -n 15 uv run python -m fdekit prepare hospital
  - nice -n 15 uv run python -m fdekit derive 09-production-trust-hospital
  - uv run pytest tracks/fde/modules/14-communication-stakeholders/exercises/intermediate/01-restore-runbook -q
  - uv run python -m fdekit leftovers
---

## Mục tiêu

Runbook viết lúc rảnh, đọc lúc 2 giờ sáng, bởi một người trực không phải bạn. Runbook chưa ai chạy thử thường hỏng đúng ở
bước bạn thấy "hiển nhiên": biến đặt ở bước trước, lệnh chờ không chờ đủ, đường dẫn đúng trên máy bạn nhưng không đúng
trên máy khách. Bài này viết runbook khôi phục quillo từ bản backup đêm cho bệnh viện, và bộ chấm **làm theo nó** trên
máy bệnh viện thật ngay sau sự cố. Không có judge: runbook đạt khi người làm đúng từng chữ của nó đưa hệ thống trở lại.

## Đề bài

Máy bệnh viện: hồ sơ `hospital` (Ubuntu 20.04, đĩa 8 GB, sau proxy công ty), snapshot dẫn xuất
`09-production-trust-hospital`, giống module 09. quillo 1.0.0 cài bằng compose ở `/home/fde/quillo-1.0.0` theo mục "Cài
từ bundle" của [README sản phẩm](../../../../../product/README.md), có `ops/backup.sh` và `ops/restore.sh` (đọc mục "Backup
và restore" ở đó); Phòng Vật tư đã nạp 12 hợp đồng. `fde` có sudo. Bệnh viện và tình huống là **hư cấu**.

**Bản backup đêm.** Cron của IT bệnh viện chạy `ops/backup.sh /home/fde/backups` từ thư mục cài đặt. Thư mục có thể chứa
nhiều bản (`quillo-<giờ UTC>.dump` kèm `.dump.sha256`); bản **mới nhất** được ghi ngay trước sự cố và chứa đúng dữ liệu
lúc đó. Mỗi lần chấm, số tài liệu trong bản mới nhất thay đổi (Phòng Vật tư gỡ 1–3 hợp đồng hết hạn giữa hai bản backup),
nên không có con số nào để chép cứng.

**Sự cố runbook phải xử lý.** Một script dọn đĩa của IT đã gỡ container `db` của quillo và xoá volume dữ liệu Postgres
(`quillo_db-data`). Các container khác vẫn chạy; người dùng thấy quillo báo lỗi, `/healthz` không trả 200.

Viết `starter/runbook.md`. Phần chữ là cho người trực của bệnh viện (dùng khi nào, ai chạy, mất bao lâu, mất dữ liệu gì,
làm gì khi một bước lỗi); phần chạy là các khối mã có info string đúng `sh runbook`:

````text
```sh runbook
cd /home/fde/quillo-1.0.0
docker compose ps
```
````

Bộ chấm làm như sau:

1. Boot snapshot, chờ quillo trả `/healthz` 200. Tạo hai bản backup đêm như mô tả trên (bản sau ít hơn 1–3 tài liệu),
   ghi lại số tài liệu và số chunk lúc đó, cùng danh sách tệp và sha256 trong `/home/fde/backups`.
2. Gây sự cố: `docker compose rm -sf db` rồi `docker volume rm quillo_db-data` trong thư mục cài đặt.
3. Lấy **mọi** khối ` ```sh runbook ` trong `runbook.md` theo thứ tự xuất hiện, đọc rào theo luật CommonMark (cùng bộ
   đọc `fdesoft.runbook_blocks` với capstone M14): rào là dòng bắt đầu bằng ≥3 dấu `` ` `` hoặc `~` (thụt tối đa 3 dấu
   cách), khối đóng ở dòng chỉ có cùng ký tự, dài ít nhất bằng rào mở. Khối chạy là khối có rào mở đúng dòng
   ` ```sh runbook ` (ba dấu `` ` ``, ở đầu dòng, một dấu cách). Khối mã khác, kể cả ` ```sh ` không có chữ `runbook`,
   bị bỏ qua; rào nằm **bên trong** một khối mã khác (vd. ví dụ trong ` ````text `) hay trong chú thích HTML
   `<!-- … -->` không phải rào, không chạy. Rào có chữ `runbook` mà sai dạng (` ```bash runbook `, hai dấu cách, thụt
   lề, `~~~`, bốn dấu `` ` ``), khối dạng ` ```sh runbook:<tên> ` (của M14, không dùng ở bài này), khối chưa đóng hay
   khối rỗng thì test fail trước khi boot máy. Mỗi khối chạy **riêng một phiên SSH** dưới user `fde` trên máy bệnh viện, bằng
   `cd /home/fde && sh -eu -c '<nội dung khối>' </dev/null` (stdin rỗng: lệnh đọc stdin như `psql` không kèm `-c` sẽ không nhận được gì): biến và thư mục hiện tại **không** mang sang khối sau. Khối
   thoát khác 0 thì runbook dừng và test fail, in số khối và đuôi output.
4. Cả runbook phải xong trong **150 s**.

## Tiêu chí đạt

`test_runbook_restores_quillo` (cả bài khoảng 45 s trên máy của repo; ngân sách chung 280 s):

- `runbook.md` có ít nhất một khối ` ```sh runbook `.
- Mọi khối thoát `0`, tổng thời gian ≤150 s.
- Trong 20 s sau khối cuối, `/healthz` của quillo trả 200 qua cổng 18080 (test gọi từ laptop qua cổng forward). Bộ
  chấm không chờ hộ container khởi động: runbook phải tự chờ quillo chạy lại trước khi báo xong.
- Số tài liệu và số chunk trong database `quillo` bằng đúng lúc ngay trước sự cố; `/api/documents` với token quản trị trả
  đủ số tài liệu đó.
- `/home/fde/backups` giữ nguyên: không thêm, xoá, đổi tên hay sửa tệp nào, kể cả tệp `.sha256` và tệp ẩn (so sha256
  của mọi tệp).

Chạy thẳng tệp test (`PYTHONPATH=. uv run python tracks/fde/modules/14-communication-stakeholders/exercises/intermediate/01-restore-runbook/tests/test_restore_runbook.py`)
để dựng máy ngay sau sự cố (bước 1–2) và thử tay từng khối; nhấn Enter để dọn máy.

## Gợi ý

### Gợi ý 1

Chạy runbook đúng như bộ chấm chạy: từng khối, mỗi khối một phiên mới, dừng ở lỗi đầu tiên. Nếu bạn phải gõ thêm bất kỳ
lệnh nào giữa hai khối thì runbook còn thiếu một bước.

### Gợi ý 2

"Container đã chạy" và "dịch vụ bên trong đã sẵn sàng nhận việc" là hai thời điểm khác nhau, nhất là với một database vừa
khởi tạo trên volume rỗng.

### Gợi ý 3

Kiểm bản backup trước khi chạm vào bất cứ thứ gì, và kết thúc runbook bằng một phép kiểm giống cách người dùng thấy hệ
thống, không chỉ "lệnh cuối không báo lỗi".
