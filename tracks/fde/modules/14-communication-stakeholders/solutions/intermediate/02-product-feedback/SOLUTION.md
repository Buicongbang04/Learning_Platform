# Lời giải: product feedback từ 30 ticket

## Hướng làm

Đọc từng ticket, gom theo nguyên nhân phía sản phẩm:

| Chủ đề gốc | Ticket | Số khách | Mức | Ghi chú |
| --- | --- | --- | --- | --- |
| Bản quét không có lớp chữ | T02, T05, T08, T11, T14, T19, T22, T26, T29 | 4 | Chặn hẳn, không có cách vòng trong sản phẩm | T22: Bắc Hải mất 2 người mỗi tuần chạy OCR bên ngoài; T26: Sao Mai chưa chuyển được kho tái bảo hiểm |
| Chậm giờ cao điểm | T01, T07, T12, T16, T21, T25, T28 | 3 | Có cách vòng (hỏi ngoài giờ cao điểm) | T21: Sao Mai nói sẽ không gia hạn nếu cuối quý 1 vẫn chậm |
| Tìm không dấu | T03, T09, T15, T18, T24, T30 | 2 | Có cách vòng (gõ có dấu) | |
| Phân quyền phải khởi động lại | T04, T10, T17, T27 | 2 | Có cách vòng (IT sửa cấu hình) | |
| Lẻ | T06 (xuất PDF), T13 (đặt lại mật khẩu), T20 (nền tối), T23 (cỡ chữ) | | Phiền | Mỗi ticket một chủ đề |

Bẫy khi gom: T02, T11, T19, T29 nhìn như lỗi tìm kiếm ("không tìm thấy", "trả lời chung chung") nhưng tài liệu là bản
quét; T09, T18 nhìn như lỗi nội dung nhưng là chuyện không dấu.

**Tập chấp nhận cho vấn đề số 1** (`top_priority` trong `labels.yaml`): bản quét (nhiều khách nhất, chặn hẳn, khách đang
trả giá bằng người) hoặc chậm giờ cao điểm (một khách báo sẽ không gia hạn: tín hiệu mất khách, lại là khách lớn). Bài mẫu
chọn bản quét và nói rõ vì sao chậm đứng thứ hai. Xếp tìm không dấu hay phân quyền lên đầu thì khó bảo vệ: ít khách hơn, có
cách vòng, không có tín hiệu mất khách.

Bài mẫu: `feedback.md`; bản đối chứng mơ hồ cho judge: `controls/feedback-vague.md`.

## Judge

Rubric 6 mục, ngưỡng 3. Đo ngày 18/12/2026 trên máy builder (Ollama `qwen2.5:3b`, GPU): bài mẫu 6/6 ở hai lần chấm liên
tiếp (khoảng 18 s mỗi lần); bản đối chứng 0/6 ở cả hai lần chấm (7–8 s).

Khi dựng bài mẫu: bản đầu có đoạn dài 3–4 dòng, mã ticket trong ngoặc ("vd. T02, …") và một câu thêm ở đoạn xếp hạng; model
trả rỗng cho `problem`, `evidence`, `ranking` (3/6, rồi 1/6 ở lần chấm lại). Rút mỗi đoạn còn 1–2 câu, nhãn rõ ở đầu
đoạn, mã ticket viết liền trong câu thì 6/6.

## Lỗi hay gặp

- Gom theo câu chữ ("không tìm thấy") thay vì nguyên nhân: vấn đề lẫn bản quét với tìm không dấu, độ thuần dưới 80%.
- Gộp bốn ticket lẻ thành vấn đề "khác" cho đủ số: độ thuần 25%.
- Xếp theo số ticket hay chức vụ người gửi mà không hỏi ai đang bị chặn hẳn.
- Đóng vòng bằng "sẽ cập nhật khi có thông tin": không ai làm, không có ngày.
