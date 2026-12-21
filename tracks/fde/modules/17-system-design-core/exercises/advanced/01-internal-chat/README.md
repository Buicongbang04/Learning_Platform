---
title: "Design doc: chat nội bộ cho 10 triệu nhân viên"
level: advanced
services: []
files:
  - path: starter/chat-design.md
    note: Khung design doc; bạn viết vào đây
run: []
---

## Mục tiêu

Câu system design kinh điển ("thiết kế WhatsApp") trong bối cảnh FDE: một tập đoàn hư cấu có 10 triệu nhân viên và đối
tác ở 30 quốc gia, muốn chat nội bộ tự vận hành trong trung tâm dữ liệu của họ vì quy định lưu trữ. Bài này luyện đủ bảy
bước của khung trả lời và một phần đào sâu.

## Đề bài

Viết `starter/chat-design.md` (tối đa khoảng 4 trang) cho yêu cầu sau. Mọi số liệu do bạn giả định thì ghi rõ là giả định.

- 10 triệu người dùng, 4 triệu hoạt động mỗi ngày, mỗi người gửi trung bình 40 tin/ngày, nhóm tối đa 5.000 người.
- Tin tới thiết bị đang mở trong 1 giây (p95); thiết bị tắt nhận đủ khi mở lại, đúng thứ tự trong mỗi cuộc trò chuyện.
- Lưu tin 7 năm (quy định); tìm kiếm trong lịch sử cuộc trò chuyện.
- Hai trung tâm dữ liệu cách nhau 1.200 km; mất một trung tâm thì chat vẫn chạy (có thể chậm hơn).

Bảy phần theo khung của module: yêu cầu, ước lượng (dùng công thức bài basic 01 cho phần lưu trữ), API và dữ liệu, kiến
trúc (có sơ đồ), đào sâu (đường đi của một tin tới thiết bị đang mở và đang tắt), nút cổ chai và sự cố, đánh đổi.

## Tiêu chí đạt

Bài advanced không có test. Tự chấm (hoặc nhờ người khác chấm) theo rubric dưới đây, chép nguyên văn từ `SOLUTION.md` của
bài: 6 mục, đạt khi ≥ 4.

| Mục | Đạt khi |
| --- | --- |
| Ước lượng dẫn tới quyết định | Có số tin/giây và dung lượng 7 năm, và ít nhất một quyết định được biện minh bằng con số đó |
| Thứ tự tin | Nêu cơ chế số thứ tự theo cuộc trò chuyện (không phải đồng hồ máy) |
| Fan-out nhóm lớn | Có cách riêng cho nhóm hàng nghìn người, với ngưỡng cụ thể |
| Thiết bị tắt | Kéo lại theo mốc đã nhận, khử trùng ở thiết bị; không mất, không trùng |
| Mất một trung tâm | Nêu RPO, RTO bằng con số và chọn đồng bộ hay không đồng bộ có lý do |
| Đánh đổi | Ít nhất hai đánh đổi gắn với khách này (tự vận hành, đội vận hành, quy định 7 năm) |

## Gợi ý

### Gợi ý 1

Số tin mỗi giây không khó; khó là fan-out: một tin vào nhóm 5.000 người thành 5.000 lần giao. Tách "ghi tin một lần" khỏi
"giao tin cho từng thiết bị".

### Gợi ý 2

Thứ tự trong một cuộc trò chuyện cần một nguồn số thứ tự duy nhất cho cuộc trò chuyện đó (partition theo id cuộc trò
chuyện), không cần thứ tự toàn cục.
