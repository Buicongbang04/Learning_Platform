# Lời giải: máy GPU spot tự tắt, kể cả sau reboot

Lời giải: `gpu/main.tf`, `gpu/variables.tf`, `gpu/user_data.sh.tftpl`. `budget/` là budget riêng của C3 (tới 10 USD).

- Hạn tắt (thời gian): `shutdown -h +N` là lệnh đầu tiên của user-data; hạn tuyệt đối ghi vào `/etc/fde-deadline` và
  `fde-deadline.timer` kiểm mỗi phút từ 1 phút sau khi khởi động, nên reboot không xoá hạn.
- Tắt là terminate: `instance_initiated_shutdown_behavior = "terminate"`, nên tắt là xoá hẳn máy và ổ (ổ của máy stop vẫn
  tính tiền). Spot `one-time` không dựng lại máy.
- Trần giá: `max_price` 0,30 USD/giờ (giá on-demand `g4dn.xlarge` ở `us-east-1` là 0,526 USD/giờ). Nó chỉ giới hạn giá mỗi
  giờ, không giới hạn thời gian chạy.
- Lớp ngoài cùng là budget (chỉ gửi email, trễ nhiều giờ) và `leftovers`.
- Giới hạn còn lại: người có quyền trên máy tắt được timer; kiểm toán của intermediate 02 bắt máy chạy quá 120 phút.

Phần offline đã kiểm (21/12/2026). **Phần live chưa kiểm trên cloud thật**, kể cả việc timer tắt máy sau reboot.
