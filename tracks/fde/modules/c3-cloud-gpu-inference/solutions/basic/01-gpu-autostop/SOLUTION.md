# Lời giải: máy GPU spot có ba lớp tự tắt

Lời giải: `gpu/main.tf`, `gpu/variables.tf`, `gpu/user_data.sh.tftpl`.

- Lớp 1, giá: spot `one-time`, `max_price` 0,30 USD/giờ (giá on-demand `g4dn.xlarge` ở `us-east-1` là 0,526 USD/giờ). Giá
  spot vượt trần thì AWS thu hồi máy.
- Lớp 2, thời gian: `shutdown -h +N` là lệnh đầu tiên của user-data.
- Lớp 3, hành vi tắt: `instance_initiated_shutdown_behavior = "terminate"`, nên lớp 2 xoá hẳn máy và ổ (ổ của máy stop vẫn tính
  tiền).
- Lớp ngoài cùng là budget của lab và `leftovers`.

Phần offline đã kiểm (21/12/2026). **Phần live chưa kiểm trên cloud thật.**
