# Track Linux Phase 4: việc còn lại

## Chấp nhận, không sửa

- `14/advanced/01#thay-tep`: đặt tệp tạm ở `/tmp` rồi `mv` sang ổ khác là sai, nhưng khoảng hở quá ngắn nên bộ chấm không bắt được. `SOLUTION.md` nói rõ.
- `15`, `16`, `m06` chọn nguyên nhân theo seed; `verify_set` mặc định (seed 1–3) không chạy đủ mọi nguyên nhân. Đã chạy riêng từng nguyên nhân khi viết.
- `hop` trong module 16 là bản thu nhỏ để học, không có `pivot_root`, seccomp, bỏ capability. Lý thuyết nói rõ.

## Chưa kiểm

- Hai lần gặp máy ảo vừa mở đã có một đơn vị `session-1.scope` ở trạng thái failed. Không tái hiện được trong 84 lần mở, 60 lần dưới tải nặng. Phòng tập nay xoá
  dấu này lúc mở máy.
- Người học thật chơi hết track. Độ khó và thời lượng mới do người viết và người kiểm duyệt ước lượng.
