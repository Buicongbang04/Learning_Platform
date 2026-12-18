---
title: "Exec summary một trang sau giai đoạn 1"
level: advanced
services: []
files:
  - path: starter/exec-summary.md
    note: Khung exec summary; bạn viết vào đây
run: []
---

## Mục tiêu

Giám đốc bệnh viện chưa dự buổi họp nào của dự án. Ông sẽ đọc một trang, trong hai phút, rồi quyết có chi tiếp 620 triệu
đồng hay không. Exec summary tốt cho ông kết luận và đề nghị ngay đoạn đầu, đủ con số để tin, nói thẳng điều chưa làm
được, và nói rõ ông cần quyết gì, trước ngày nào. Bài này viết trang đó từ kết quả giai đoạn 1.

## Đề bài

Khách (hư cấu): Bệnh viện Đa khoa An Phước. Người đọc: ông Bùi Đình Long, Giám đốc. Ngày viết: 25/01/2027. Kết quả giai
đoạn 1 (6 tuần từ go-live 14/12/2026, Phòng Vật tư, 14 người dùng), mọi số liệu hư cấu:

| Dữ kiện | Chi tiết |
| --- | --- |
| Dùng thật | 1.240 câu hỏi trong 6 tuần; 12/14 người dùng hỏi ít nhất một lần mỗi tuần |
| Thời gian rà một hợp đồng | Trước dự án 38 phút; giai đoạn 1 trung bình 27 phút (khoảng tin cậy 95%: 22–31 phút), đo trên 210 hợp đồng; chưa có nhóm đối chứng |
| Độ đúng | Chị Lê Thu Trang kiểm 120 câu trả lời: 109 câu trích đúng điều khoản (91%); 4 câu trích sai điều khoản, Phòng Vật tư đã quy định luôn mở bản gốc trước khi ký |
| Chưa làm được | Khoảng một phần ba số hợp đồng là bản quét, trợ lý chưa đọc được |
| Sự cố | 1 lần mất dữ liệu database (05/01/2027), khôi phục từ backup đêm theo runbook trong 9 phút, không mất tài liệu; giờ cao điểm 8–9 giờ sáng trả lời chậm 40–60 giây |
| Chi phí giai đoạn 1 | 310 triệu đồng (kế hoạch 300 triệu), gồm 15 triệu phí kiểm lại an toàn sau hai lỗi của sản phẩm |
| Đề nghị giai đoạn 2 | Đọc bản quét (OCR), mở rộng cho khoa Dược (9 người), nâng máy chủ: 620 triệu đồng, 4 tháng |
| Quy định | Khoản chi từ 500 triệu đồng do Giám đốc duyệt; bà Trần Thị Hạnh (Phó Giám đốc) đã đồng ý đề nghị và trình lên |
| Mốc | Họp giao ban Ban Giám đốc 05/02/2027; giá máy chủ trong báo giá giữ tới 28/02/2027 |

Viết `starter/exec-summary.md`, **250–450 từ** (không tính tiêu đề, dòng gửi/ngày và bảng nếu có), vừa một trang A4:

1. Đoạn đầu: kết luận về giai đoạn 1 và đề nghị (số tiền, để làm gì, hạn quyết).
2. Kết quả có số, mỗi con số kèm nguồn hoặc cách đo, và giới hạn của nó.
3. Điều chưa làm được và sự cố, nói thẳng.
4. Giai đoạn 2: làm gì, bao nhiêu tiền, bao lâu, đo thành công bằng gì.
5. Quyết định cần ông đưa ra, trước ngày nào, và điều gì xảy ra nếu không quyết.

Không có test tự động. Tự chấm theo rubric dưới đây; bài mẫu và cách chấm ở `solutions/`.

## Tiêu chí đạt

Rubric 15 điểm, đạt khi ≥11 và không có lỗi loại trừ:

| Tiêu chí | Điểm |
| --- | --- |
| Đoạn đầu nêu kết luận về giai đoạn 1, số tiền xin duyệt, mục đích và hạn quyết | 3 |
| Kết quả có số, mỗi số có nguồn hoặc cách đo (bao nhiêu hợp đồng, ai kiểm) | 3 |
| Nói giới hạn của con số thời gian: khoảng tin cậy, chưa có đối chứng | 2 |
| Nói thẳng điều chưa làm được (bản quét) và các sự cố, kèm cách đã xử lý | 2 |
| Giai đoạn 2 có phạm vi, chi phí, thời gian và một chỉ số đo thành công | 2 |
| Quyết định cần ông Long đưa ra, hạn có thật trong đề, hậu quả cụ thể nếu lỡ hạn | 2 |
| Viết cho người không kỹ thuật: không thuật ngữ trần, câu ngắn, một trang | 1 |

Lỗi loại trừ: một con số không có trong đề hoặc làm tròn có lợi (vd. "giảm 40%"); giấu chi phí vượt kế hoạch hay sự cố;
quá 450 từ.

## Gợi ý

### Gợi ý 1

Viết câu đầu như thể ông Long chỉ đọc câu đó: "Giai đoạn 1 …; đề nghị duyệt … trước …".

### Gợi ý 2

Con số giảm thời gian là số tốt nhất bạn có, và cũng là số dễ bị hỏi vặn nhất. Nói nó theo cách mà sáu tháng sau bạn
không phải rút lại.
