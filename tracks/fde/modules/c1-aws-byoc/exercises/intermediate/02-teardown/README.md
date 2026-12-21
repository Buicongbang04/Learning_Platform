---
title: "Teardown: destroy, leftovers, budget gỡ sau cùng"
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
  - uv run pytest tracks/fde/modules/c1-aws-byoc/exercises/intermediate/02-teardown -q
---

## Mục tiêu

Rò rỉ chi phí cloud thường không đến từ việc quên `destroy` mà từ `destroy` lỗi giữa chừng không ai đọc, hay từ việc gỡ budget
trước khi chắc tài khoản đã sạch. Bài này viết script dọn có thứ tự cố định và tự kiểm bằng `fdecloud leftovers`.

## Đề bài

Viết `starter/teardown.sh`, chạy bằng `RUN_ID=<run_id> ./teardown.sh <thư-mục-site> <thư-mục-budget> [--with-budget]`:

1. Thiếu `RUN_ID` hay sai tham số: thoát mã 2, **không chạy lệnh nào**.
2. `tofu -chdir=<site> destroy -auto-approve`; lỗi thì thử lại **đúng một lần**.
3. Luôn chạy `uv run python -m fdecloud leftovers aws --run-id "$RUN_ID"` sau bước 2, kể cả khi destroy lỗi.
4. `leftovers` báo còn sót (exit khác 0) hay destroy vẫn lỗi: in lệnh `uv run python -m fdecloud sweep aws --run-id <run_id>`
   (cả bản có `--yes`), **không** gỡ budget, thoát mã khác 0.
5. Sạch: chỉ khi có `--with-budget` mới `tofu -chdir=<budget> destroy -auto-approve` (sau cùng); không có thì giữ budget.

`set -euo pipefail`; không truyền secret nào bằng `-var` trên dòng lệnh.

## Tiêu chí đạt

`tests/test_teardown.py` chạy script với `tofu` và `uv` giả (ghi lại lệnh, trả mã thoát theo kịch bản), không cần cloud:

- `test_keeps_budget_by_default`, `test_budget_last`: thứ tự site, leftovers, budget; mặc định giữ budget.
- `test_leftovers_block_budget_removal`: còn sót thì không gỡ budget, in lệnh sweep đúng `run_id`.
- `test_destroy_retried_then_reported`: destroy lỗi hai lần thì vẫn chạy leftovers, không gỡ budget; lỗi một lần rồi được thì
  xong.
- `test_requires_run_id`, `test_script_safety` (`set -euo pipefail`, có leftovers, `secret_problems` rỗng).
- `test_live_budget_survives_teardown` (cloud thật, mặc định SKIP; cần đủ điều kiện như intermediate 01 và
  `FDE_CLOUD_ALERT_EMAIL`): apply budget và site, chạy script không `--with-budget`, kiểm budget còn, rồi gỡ budget và
  `leftovers` rỗng. Chạy bằng terminal. **Chưa kiểm trên cloud thật.**

## Gợi ý

### Gợi ý 1

`set -e` làm script dừng ngay ở lệnh lỗi đầu tiên, nên lệnh được phép lỗi (destroy lần đầu, leftovers) phải nằm trong `if`
hay vòng lặp có kiểm mã thoát.

### Gợi ý 2

Budget là thứ duy nhất còn kêu khi mọi thứ khác đã hỏng. Gỡ nó cuối cùng, và chỉ khi `leftovers` đã nói sạch.
