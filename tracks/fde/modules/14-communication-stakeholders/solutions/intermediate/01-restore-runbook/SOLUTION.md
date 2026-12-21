# Lời giải: runbook khôi phục chạy được

## Hướng làm

Bài mẫu: `runbook.md`. Bốn khối, mỗi khối tự đứng được vì bộ chấm chạy mỗi khối trong một phiên SSH mới:

1. **Kiểm bản backup trước khi chạm vào gì.** Chọn bản mới nhất theo tên (giờ UTC trong tên tệp), `sha256sum -c`. Sai
   sha256 thì dừng: dùng bản cũ hơn là quyết định mất thêm dữ liệu, không phải việc của người trực.
2. **Dừng api và worker, dựng lại db.** `docker compose up -d db` tạo volume mới rỗng. Chờ tới khi Postgres nhận kết nối
   **TCP** (`pg_isready -h 127.0.0.1`): lúc khởi tạo volume rỗng, entrypoint của image Postgres chạy một server tạm chỉ
   nghe socket nội bộ rồi khởi động lại, nên chờ bằng socket (hay chỉ chờ container "running") có thể restore đúng lúc
   server tạm tắt.
3. **Khôi phục bằng `ops/restore.sh`**, không `--force`: database vừa tạo không có tài liệu nào nên restore chạy, còn nếu
   database bất ngờ có dữ liệu thì runbook dừng thay vì ghi đè.
4. **Bật lại và kiểm như người dùng:** `/healthz` qua cổng 18080, rồi số tài liệu qua API bằng số tài liệu trong database.

Đo trên máy builder ngày 18/12/2026: cả test 44–46 s (boot snapshot, hai bản backup, sự cố, runbook, kiểm).

Mỗi khối tự tìm lại bản backup mới nhất thay vì dựa vào biến của khối trước, vì biến không mang qua phiên SSH mới. Người
trực chạy tay cũng hay mở terminal mới giữa chừng.

## Checklist phần chữ (không chấm tự động)

- Dùng khi nào, **không** dùng khi nào (database còn dữ liệu đúng).
- Ai chạy, bằng tài khoản nào, mất bao lâu, người dùng bị gián đoạn thế nào.
- Mất dữ liệu gì (từ bản backup tới lúc sự cố) và báo ai.
- Mỗi bước nói vì sao, để người trực biết bước nào được bỏ qua và bước nào không.
- Bảng "nếu một bước lỗi": dấu hiệu, việc làm, khi nào dừng và gọi ai.
- Sau khi chạy: không xoá bản backup đã dùng, báo người dùng, mở ticket tìm nguyên nhân.

## Lỗi hay gặp

- Đặt `latest=…` ở khối 1 rồi dùng `$latest` ở khối 3: `sh -eu` dừng ở biến chưa đặt.
- `cd /home/fde/quillo-1.0.0` chỉ ở khối đầu: các khối sau chạy ở `/home/fde`, `docker compose` không tìm thấy
  `compose.yaml`.
- `docker compose up -d` cả hệ thống ngay: api khởi động trên database rỗng và chạy migration; không hỏng bài nhưng
  restore xảy ra trong lúc api đang phục vụ.
- `sleep 10` thay cho vòng chờ có giới hạn: chạy được trên máy bạn, hỏng trên máy chậm hơn.
- `ops/restore.sh --force` "cho chắc": runbook mất lớp bảo vệ cuối cùng khi bị chạy nhầm lúc database còn dữ liệu.
- Lấy bản backup cũ nhất hay chép cứng tên tệp: số tài liệu khác trước sự cố.
- Dọn `/home/fde/backups` sau khi restore: bản đã dùng là bằng chứng và là đường lùi.
- Ví dụ lệnh để trong ` ```sh runbook ` bên trong một khối ` ````text ` hay trong `<!-- -->` để "tắt" nó: bộ đọc
  theo CommonMark (`fdesoft.runbook_blocks`, chung với M14) không chạy khối đó, đúng như người đọc thấy trên trang.
  Ngược lại ` ```bash runbook ` hay rào thụt lề làm test fail ngay, không lặng lẽ bỏ qua.
- Kết thúc runbook khi container vừa "started": bộ chấm chỉ chờ `/healthz` 20 s và không chờ hộ, nên runbook phải tự
  chờ quillo trả 200.
