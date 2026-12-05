---
title: "Kịch bản demo 30 phút cho công ty luật"
level: advanced
services: []
files:
  - path: starter/demo-script.md
    note: Khung kịch bản; bạn viết vào đây
run: []
---

## Mục tiêu

Thứ Sáu, 14:00, phòng họp của công ty luật: trưởng Phòng Pháp chế (người quyết định dùng tiếp hay không), hai luật sư đã
dùng thử bảng rà soát ba ngày trên staging, trưởng IT (người sẽ phải vận hành), và một partner chỉ ở lại 15 phút đầu.
Bạn có 30 phút. Demo của FDE không phải buổi trình bày tính năng: nó là bằng chứng rằng **workflow của chính họ** chạy
được trên **máy và dữ liệu của họ**, và là lúc thu yêu cầu cho vòng tiếp theo. Demo-driven development nghĩa là kịch bản
viết trước, prototype làm đúng những gì kịch bản cần, không hơn.

## Đề bài

Viết `starter/demo-script.md` (tiếng Việt, ~500–1000 từ chưa tính bảng; dòng thời gian và dự phòng nằm trong bảng)
cho buổi demo của bảng rà soát điều khoản rủi ro (intermediate 01), endpoint `/api/clauses` (basic 01) và hỏi đáp pháp
chế (basic 02), chạy trên máy staging của khách. Gồm:

1. **Mục tiêu của buổi** viết bằng câu khách sẽ nói khi thành công (vd. quyết định nào được đưa ra), và cho từng người
   trong phòng: họ cần thấy gì, câu hỏi họ có thể hỏi.
2. **Dòng thời gian theo phút** (bảng): đoạn, người nói, thao tác trên màn hình, câu chuyện. Mở đầu bằng vấn đề của
   chính họ, không bằng kiến trúc; phần partner xem phải đứng được một mình trong 15 phút đầu.
3. **Dữ liệu demo**: dùng hợp đồng nào, luật nào, câu hỏi nào; vì sao chọn chúng; điều gì **không** đưa lên màn hình
   (hợp đồng khách chưa cho phép, câu hỏi mà bạn biết model trả lời sai).
4. **Kế hoạch dự phòng** cho ít nhất 4 tình huống hỏng (máy staging chậm, api không lên, model trả lời sai trước mặt
   partner, câu hỏi ngoài phạm vi), mỗi cái: dấu hiệu, việc bạn làm trong 30 giây, câu bạn nói.
5. **Nói thật về giới hạn**: prototype này chưa làm gì (ACL trên bảng, quy mô, tiếng Việt trong hợp đồng…) và bạn nói
   điều đó ở phút nào, bằng câu nào.
6. **Thu yêu cầu và bước tiếp**: câu hỏi bạn sẽ hỏi để biết tính năng nào giữ, bỏ, hay cần thêm; cách ghi lại; quyết định
   bạn muốn có trước khi rời phòng.
7. **Danh sách kiểm trước buổi** (T−1 ngày, T−1 giờ).

Không có test tự động; tự chấm theo rubric. Bài mẫu và giải thích ở `solutions/`.

## Tiêu chí đạt

Rubric 20 điểm, đạt khi ≥ 15 và không có lỗi loại trừ:

| Tiêu chí | Điểm |
| --- | --- |
| Mục tiêu buổi là một quyết định cụ thể; mỗi người trong phòng có điều họ cần thấy và câu hỏi dự kiến | 3 |
| Dòng thời gian cộng đúng 30 phút, mở bằng vấn đề của khách, phần 15 phút đầu đứng một mình, có thời gian cho khách tự thao tác | 4 |
| Dữ liệu demo chọn có lý do, nêu rõ điều không đưa lên màn hình | 2 |
| Dự phòng ≥ 4 tình huống, mỗi cái hành động trong 30 giây và câu nói, có bản ghi/ảnh dự phòng | 4 |
| Giới hạn được nói ra chủ động, đúng thời điểm, không giấu và không tự hạ thấp | 3 |
| Câu hỏi thu yêu cầu mở, gắn với workflow; bước tiếp có người, ngày, tiêu chí | 3 |
| Danh sách kiểm trước buổi đủ (máy, dữ liệu, tài khoản, mạng, bản dự phòng) | 1 |

Lỗi loại trừ: demo trên laptop của bạn hay dữ liệu mẫu thay vì máy và hợp đồng của khách mà không nêu lý do; trình bày
kiến trúc trước khi cho thấy giá trị; hứa ngày giao hay tính năng chưa có khi chưa hỏi đội sản phẩm.

## Gợi ý

### Gợi ý 1

Viết câu cuối cùng bạn muốn trưởng Phòng Pháp chế nói khi rời phòng, rồi làm ngược lại từ câu đó.

### Gợi ý 2

Một demo tốt có ít nhất một lúc **khách** cầm chuột. Chọn lúc đó cẩn thận.
