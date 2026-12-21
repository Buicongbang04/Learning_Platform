# Lời giải: teardown

Lời giải: `teardown.sh`. `site/` và `budget/` là lời giải tham chiếu của intermediate 01 và basic 01.

- Destroy nằm trong vòng `for` hai lần với `if`, nên `set -e` không dừng script ở lần lỗi đầu.
- `leftovers` chạy cả khi destroy lỗi: người đọc cần biết **còn gì** đang tính phí, không chỉ biết "destroy lỗi".
- Budget chỉ gỡ khi có `--with-budget` và leftovers sạch.
- Lỗi destroy hay gặp: bucket còn đối tượng (thiếu `force_destroy`), ENI của endpoint còn gắn khi xoá SG (chạy lại là xong),
  state bị khoá do lần chạy trước bị ngắt (`tofu force-unlock`).

Phần offline (test với `tofu`, `uv` giả) đã kiểm (21/12/2026). **Phần live chưa kiểm trên cloud thật.**
