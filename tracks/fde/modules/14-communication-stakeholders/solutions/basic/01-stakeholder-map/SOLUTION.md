# Lời giải: bản đồ stakeholder và RACI

## Hướng làm

1. Với mỗi người, hỏi hai câu tách bạch. **Influence:** người này có làm dự án dừng lại được không (duyệt, ký, phủ quyết,
   phân người hay tiền)? **Interest:** người này có theo dõi dự án và bị kết quả của nó tác động hằng ngày không?
2. Với mỗi quyết định, tìm động từ quyền trong hồ sơ ("duyệt", "ký", "chốt", "cho phép") và các dòng uỷ quyền, không suy
   từ chức danh.
3. Người "phải được hỏi ý kiến" là `C`; người rà trước khi ký là `R` hoặc `C`, không phải `A`.

Bài mẫu: `stakeholders.md`.

## Tập chấp nhận (`key.yaml`) và lý do

| Người | influence | interest | Vì sao |
| --- | --- | --- | --- |
| S01 bà Hạnh | high | high | Chủ trì Ban chỉ đạo, uỷ quyền chi và ký (Q01), hỏi tiến độ hằng tuần |
| S02 ông Đức | high | high | Ký nghiệm thu nghiệp vụ, quyết quy trình phòng, dự mọi demo |
| S03 chị Trang | low | high | Không quyết gì, dùng hằng ngày |
| S04 anh Tuấn | high | high hoặc low | Chủ trì CAB (chặn được mọi cài đặt); "chỉ cần không thêm việc trực đêm" đọc được là quan tâm thấp tới dự án, hoặc là mối quan tâm cao tới một khía cạnh |
| S05 anh Huy | low | high hoặc low | Trực sự cố nên bị tác động; nhưng việc do anh Tuấn giao, hồ sơ không nói anh theo dõi dự án |
| S06 chị Lan | high | low | Phủ quyết nối mạng nội bộ; "ngoài các mốc đánh giá, không theo dõi" |
| S07 ông Sơn | high hoặc low | low | Không duyệt chi nhưng làm thủ tục thanh toán và phải được hỏi trước khoản phát sinh: chậm được dự án, khó nói chặn được |
| S08 bà Mai | high (chấp nhận low) | low | Phụ lục không qua pháp chế thì không ký được; chỉ quan tâm khi có văn bản. Đọc "rà, không ký thay" là chỉ góp ý (low) cũng bảo vệ được, như S07 |
| S09 ông Long | high | low | Ký và duyệt chi từ 500 triệu; chưa dự họp nào |
| S10 chị Thảo | low | high | Hay hỏi tiến độ, không có vai trò ở giai đoạn này |

| Quyết định | A chấp nhận | Căn cứ |
| --- | --- | --- |
| D1 cửa sổ bảo trì | S04 | S04 chủ trì CAB, mọi cài đặt trên máy chủ phải được CAB duyệt |
| D2 nối mạng nội bộ | S06 | Quy chế: chỉ khi chị Lan ký kết quả đánh giá an toàn |
| D3 nghiệm thu nghiệp vụ | S02 | Ông Đức ký biên bản nghiệm thu nghiệp vụ |
| D4 mở rộng khoa Dược, 350 triệu | S01 hoặc S09 | Q03: thay đổi hợp đồng có phát sinh chi phí; Q01: bà Hạnh duyệt chi dưới 500 triệu và ký phụ lục theo uỷ quyền; ông Long là người uỷ quyền, vẫn có quyền ký thay đổi hợp đồng |
| D5 ký phụ lục xử lý dữ liệu | S01 hoặc S09 | Q01 uỷ quyền bà Hạnh ký phụ lục; ông Long là người uỷ quyền, vẫn có quyền ký. Bà Mai chỉ rà |
| D6 ngày go-live | S01 | Q02: Ban chỉ đạo bàn, bà Hạnh chốt |

## Lỗi hay gặp

- Chọn ông Long làm `A` cho mọi việc "lớn". Quy định uỷ quyền đã chuyển phần lớn quyền đó cho bà Hạnh.
- Chọn ông Sơn làm `A` cho D4 vì "là tiền". Ông chỉ được hỏi ý kiến (`C`).
- Chọn bà Mai làm `A` cho D5. Pháp chế rà, không ký thay Ban Giám đốc.
- Đặt hai người vào `A` của D6 vì "Ban chỉ đạo quyết". RACI cần đúng một người chịu trách nhiệm cuối cùng; Q02 nói ai chốt.
- Xếp chị Lan interest `high` vì an toàn thông tin "quan trọng": quan trọng là influence; interest là mức chị theo dõi dự án.
