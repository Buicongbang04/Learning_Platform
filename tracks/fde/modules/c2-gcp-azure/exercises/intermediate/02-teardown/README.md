---
title: "Teardown trên GCP: destroy, leftovers theo label, budget sau cùng"
level: intermediate
services: []
files:
  - path: starter/teardown.sh
    note: Script dọn bạn viết
  - path: starter/site
    note: Site của intermediate 01 (đã có, lời giải tham chiếu)
  - path: starter/budget
    note: Budget của basic 01 (đã có, lời giải tham chiếu)
  - path: starter/.gitignore
    note: Chặn state và tfvars (đã có)
  - path: starter/COST.md
    note: Chi phí của bài này (đã có)
  - path: tests/test_teardown.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/c2-gcp-azure/exercises/intermediate/02-teardown -q
---

## Mục tiêu

Cùng thứ tự dọn như C1 intermediate 02, trên GCP. Khác ở bước kiểm: `fdecloud leftovers gcp` hỏi Cloud Asset Inventory theo
label `fde-run`, và GCP không có `sweep` trong `fdecloud`, nên khi còn sót, script chỉ cách xoá tay.

## Đề bài

Viết `starter/teardown.sh`, chạy bằng `RUN_ID=<run_id> ./teardown.sh <thư-mục-site> <thư-mục-budget> [--with-budget]`:

1. Thiếu `RUN_ID` hay sai tham số: thoát mã 2, **không chạy lệnh nào**.
2. `tofu -chdir=<site> destroy -auto-approve`; lỗi thì thử lại **đúng một lần**.
3. Luôn chạy `uv run python -m fdecloud leftovers gcp --run-id "$RUN_ID"` sau bước 2.
4. Còn sót hay destroy vẫn lỗi: in cách xoá tay (lệnh `gcloud`) kèm `fde-run=<run_id>`, **không** gỡ budget, thoát mã khác 0.
5. Sạch: chỉ khi có `--with-budget` mới `tofu -chdir=<budget> destroy -auto-approve` (sau cùng).

`set -euo pipefail`; không truyền secret nào bằng `-var`.

## Tiêu chí đạt

`tests/test_teardown.py` chạy script với `tofu` và `uv` giả, không cần cloud: thứ tự site, leftovers, budget; mặc định giữ
budget; còn sót thì không gỡ budget và in cách xoá tay; destroy lỗi được thử lại một lần; thiếu `RUN_ID` thì thoát 2.
`test_live_budget_survives_teardown` (cloud thật, mặc định SKIP; cần đủ điều kiện như basic 01): apply budget và site, chạy
script không `--with-budget`, kiểm budget còn bằng `gcloud billing budgets describe`, rồi `leftovers gcp` rỗng. **Chưa kiểm
trên cloud thật.**

## Gợi ý

### Gợi ý 1

Cloud Asset Inventory cập nhật chậm vài phút sau khi xoá. `leftovers` báo còn ngay sau destroy chưa chắc là sót thật: chờ rồi
chạy lại trước khi xoá tay.

### Gợi ý 2

Disk của VM bị xoá cùng VM khi `auto_delete` (mặc định của boot disk). Disk gắn thêm thì không: đó là thứ hay sót nhất trên GCP.
