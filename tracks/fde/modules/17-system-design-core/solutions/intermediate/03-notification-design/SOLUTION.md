# Lời giải: design doc hệ thống thông báo

Bài mẫu: `design.md`. Bản đối chứng (phần thân mơ hồ, không con số, không tên thành phần): `controls/design-vague.md`.

## Ước lượng

Công thức bài basic 01 trên brief: 4·10⁷ thông báo/ngày ≈ 463 ghi/s; 6·10⁷ lần mở hộp thư ≈ 694 đọc/s; cao điểm
(463 + 694) × 4 ≈ **4.630 request/s**; lưu trữ 4·10⁷ × 600 B × 90 ngày × 3 ≈ **6,5 TB**; băng thông đọc cao điểm
694 × 4 × 3.000 B × 8 ≈ 67 Mbit/s.

Điều con số nói: đỉnh 4.630/s vượt hạn mức push 2.000 tin/s của nhà cung cấp, nên **hàng đợi và thứ tự ưu tiên** là bắt
buộc, không phải tối ưu thêm; SMS 200 tin/s chỉ đủ cho OTP dự phòng, không đủ cho khuyến mãi; 6,5 TB trên Postgres cần
partition và dọn bằng drop partition.

## Hướng thiết kế (một phương án đạt)

- Outbox trong cùng giao dịch với sự kiện gốc: không mất thông báo khi tiến trình chết giữa "ghi DB" và "gửi queue".
- Idempotency key là mã giao dịch: gửi lại sau timeout không tạo bản trùng (at-least-once ở đường gửi, khử trùng ở hai đầu).
- Ba hàng đợi theo độ ưu tiên (OTP, giao dịch, marketing) chung một rate limiter: khi chạm trần nhà cung cấp, marketing
  chờ, OTP không chờ.
- Hộp thư partition theo tháng, drop partition cũ.
- Đánh đổi chính của khách này: Postgres outbox thay vì Kafka, vì đội vận hành của ngân hàng chỉ có kinh nghiệm Postgres;
  ghi rõ ngưỡng (lưu lượng gấp mười) để chuyển.

## Rubric (đăng ở README)

Sáu mục, ngưỡng 3. Bài mẫu đạt 6/6 ở các lần chấm với `qwen2.5:3b` (số đo bên dưới); bản đối chứng 0–2/6 sau khi các tiêu chí `storage`,
`failure`, `tradeoff` được viết lại cho đòi tên và con số cụ thể (bản rubric đầu cho bản đối chứng 3/6 vì câu "dữ liệu được
dọn dẹp định kỳ" đủ để judge cho đạt).


Đo ngày 21/12/2026, Ollama trên GPU, `qwen2.5:3b`, `fdesoft.judge` (cùng prompt và kiểm bằng chứng như `advise`), 3 lần chấm độc lập mỗi bản: bài mẫu **6/6, 6/6, 6/6**; bản đối chứng 1/6, 1/6, 1/6.
## Lỗi hay gặp

- Tính `peak_qps` chỉ trên phần ghi.
- Nhân replication vào băng thông.
- Nút cổ chai "cơ sở dữ liệu có thể chậm" không trỏ vào thành phần và con số nào.
