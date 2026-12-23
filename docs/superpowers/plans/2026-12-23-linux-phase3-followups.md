# Track Linux Phase 3: việc còn lại

## Chấp nhận, không sửa

- Hai phòng máy ảo mở cùng lúc: chỉ kiểm RAM và đĩa còn trống, không cấm. Dựng máy gốc thì có khoá.
- Việc nền in liên tục ra console (`yes &`) làm `check` chậm, có khi hơn 30 giây. Không bài nào cần làm vậy.
- Chế độ cấp cứu báo `TERM=vt102`; `init=/bin/bash` không biết cỡ màn hình. Người học gõ `stty rows … cols …` nếu cần.
- Các máy giả lập bằng network namespace mất khi máy ảo khởi động lại. Phòng tập báo rõ và bảo gõ `redo`.
- `m03#bao-cao-dem` có ba nguyên nhân, `verify_set` mặc định (seed 1–3) không chạy đủ cả ba. Đã chạy tay seed 6, 7.

## Chưa kiểm

- Máy thật thiếu quyền `/dev/kvm`, đang có phần mềm ảo hoá khác giữ KVM, hoặc ngủ rồi dậy giữa bài.
- Terminal thật ngoài pseudo-terminal của test: GNOME Terminal, Konsole, Windows Terminal qua WSL2.
- Dựng máy gốc khi mạng rất chậm: có báo tiến độ và giới hạn 30 phút, chưa thử tới hết.
