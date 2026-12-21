# Lời giải: teardown trên GCP

Lời giải: `teardown.sh` (cùng cấu trúc với C1, đổi `leftovers aws` thành `leftovers gcp` và phần chỉ cách xoá tay).

- Label `fde-run` đi vào mọi tài nguyên qua `default_labels` của provider (`var.tags`). Tài nguyên không nhận label (một số
  loại IAM) không hiện trong tìm theo label; `leftovers gcp` vẫn quét mọi tài nguyên tính phí không có label.
- Asset Inventory trễ vài phút: test live có thể báo sót giả ngay sau destroy; khi chạy tay, chờ rồi chạy lại `leftovers`.

Phần offline đã kiểm (21/12/2026). **Phần live chưa kiểm trên cloud thật.**
