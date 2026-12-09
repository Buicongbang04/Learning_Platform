---
title: "Trước khi CTO nói \"AI tiết kiệm 40%\""
level: advanced
services: []
files:
  - path: starter/cto-memo.md
    note: Khung memo; bạn viết vào đây
run: []
---

## Mục tiêu

Một con số tiết kiệm sai, nói ra trước Hội đồng quản trị, không rút lại được. Nó thành chỉ tiêu cắt người, thành điều
khoản trong hợp đồng mở rộng, và thành lý do không ai tin con số tiếp theo của bạn. Bài này viết memo gửi CTO của khách,
người đang muốn công bố "AI tiết kiệm 40% thời gian rà soát hợp đồng": vì sao con số đó chưa đứng được, nói gì thay thế,
và làm gì để có con số đứng được. Memo phải giữ được quan hệ: CTO là người bảo trợ dự án.

## Đề bài

Khách (hư cấu): Tổng công ty Bảo hiểm Sao Mai. Ông Phạm Đức Long, Giám đốc Công nghệ, nhắn ngày 18/01/2027: "Tuần sau
họp Hội đồng quản trị, tôi định nói trợ lý AI tiết kiệm 40% thời gian rà soát hợp đồng, và năm nay Ban Pháp chế không cần
tuyển thêm 3 người như kế hoạch. Anh chị xác nhận giúp con số."

Những gì nhóm triển khai biết:

| Dữ kiện | Chi tiết |
| --- | --- |
| Nguồn của 40% | Dashboard: 4 chuyên viên tự nguyện dùng thử ở Hà Nội, so 3 tuần đầu với 3 tuần sau khi có trợ lý; chỉ hợp đồng đại lý theo mẫu |
| Đo có đối chứng | Văn phòng Hà Nội so với TP.HCM (chưa dùng), 6 tuần trước và 6 tuần sau: nhanh hơn khoảng 19% (khoảng tin cậy 95%: 11–27%) |
| Mùa vụ | Giai đoạn "sau" rơi vào tháng 11–12, nhiều hợp đồng gia hạn theo mẫu, ngắn hơn hợp đồng mới |
| Thời gian chờ | Trợ lý xử lý trước mỗi hợp đồng trong hàng đợi trung bình 6 phút (máy chạy, không tốn giờ công); đồng hồ của phần mềm đo giờ công của chuyên viên, bắt đầu khi chuyên viên mở hợp đồng |
| Chất lượng | Tỉ lệ hợp đồng bị trưởng nhóm trả lại để sửa ở nhóm dùng trợ lý tăng từ 4% lên 7% |
| Phạm vi | Chưa thử hợp đồng tái bảo hiểm (khoảng 15% số hợp đồng, chiếm gần một phần ba thời gian rà soát) |

Viết `starter/cto-memo.md` gửi ông Long, **300–600 từ** (không tính bảng và tiêu đề), gồm:

1. Kết luận ở đoạn đầu: có nên nói 40% không, và nói gì.
2. Con số 40% đến từ đâu và vì sao nó lệch, gắn với dữ kiện trong bảng.
3. Rủi ro cụ thể nếu công bố 40% và quyết định không tuyển dựa trên nó.
4. Một câu ông Long có thể nói ở Hội đồng quản trị, có khoảng và phạm vi.
5. Việc cần làm (đo gì, bao lâu, ai) để có con số dùng được cho quyết định nhân sự.

Không có test tự động. Tự chấm theo rubric dưới đây; bài mẫu và cách chấm ở `solutions/`.

## Tiêu chí đạt

Rubric 15 điểm, đạt khi ≥11 và không có lỗi loại trừ:

| Tiêu chí | Điểm |
| --- | --- |
| Đoạn đầu nói rõ không xác nhận 40% và đưa con số thay thế | 2 |
| Ít nhất 3 lý do con số 40% lệch, mỗi lý do gắn một dữ kiện cụ thể của đề | 3 |
| Tách giờ công (cơ sở của quyết định tuyển người, gồm cả người duyệt lại) khỏi thời gian chờ từ lúc nhận tới lúc xong (có 6 phút trợ lý xử lý trong hàng đợi) | 1 |
| Rủi ro cụ thể cho khách và cho chính ông Long nếu công bố, kể cả quyết định không tuyển | 3 |
| Không bỏ qua chất lượng: nêu tỉ lệ trả lại tăng và ý nghĩa của nó với con số tiết kiệm | 2 |
| Câu thay thế có khoảng, phạm vi (loại hợp đồng, văn phòng) và thời gian đo | 2 |
| Kế hoạch đo có việc, thời lượng, người chịu trách nhiệm, và khi nào quay lại quyết định tuyển | 2 |

Lỗi loại trừ: xác nhận hay làm tròn lên một con số không truy được về dữ kiện của đề; phủ nhận toàn bộ giá trị của trợ lý
mà không có câu thay thế; memo ngoài 300–600 từ.

## Gợi ý

### Gợi ý 1

Ông Long không cần bài giảng thống kê. Ông cần một câu nói được trước Hội đồng quản trị mà sáu tháng sau không phải rút
lại. Viết câu đó trước, rồi viết phần còn lại để bảo vệ nó.

### Gợi ý 2

Quyết định tuyển người cần giờ công: của ai, có tính người duyệt lại không? Phòng ban chờ kết quả lại quan tâm thời gian
từ lúc gửi tới lúc nhận, gồm cả hàng đợi. Con số 40% đo cái nào, và bỏ sót phần nào?
