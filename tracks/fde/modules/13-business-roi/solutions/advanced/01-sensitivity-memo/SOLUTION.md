# Lời giải: phân tích độ nhạy và kịch bản

## Hướng làm

Chạy `roi` của bài basic 01 một lần cho trường hợp giữa, rồi 16 lần cho tornado (mỗi khoá ở mức thấp và cao, các khoá
khác giữ nguyên), 2 lần cho kịch bản xấu và tốt. Sắp tornado theo độ chênh NPV. Điểm hoà vốn của giờ tiết kiệm giải trực
tiếp: với chiết khấu cố định, NPV = −phần cứng + dòng tiền × hệ số niên kim, và dòng tiền là hàm bậc nhất của giờ tiết
kiệm.

- Hệ số niên kim 3 năm ở 12%: 1/1,12 + 1/1,12² + 1/1,12³ ≈ 2,40183.
- NPV = 0 khi dòng tiền = 900 / 2,40183 ≈ 374,7 triệu/năm, tức lợi ích = 374,7 + 360 = 734,7 triệu. Trừ 160 triệu từ lỗi
  tránh được còn 574,7 triệu từ giờ công, chia 280.000 đồng/giờ ≈ **2.053 giờ/năm**.

Viết memo theo thứ tự rubric, kết luận và đề xuất phải suy ra từ bảng, không từ cảm giác.

Bài mẫu dưới đây có khoảng 565 từ (không tính bảng và tiêu đề; đếm theo khoảng trắng), đạt 15/15 theo rubric.

---

# Memo: độ nhạy của mô hình ROI trợ lý đọc hồ sơ bồi thường

Gửi: ông Lê Minh Quân, Giám đốc Tài chính
Từ: nhóm triển khai
Ngày: 11/01/2027

## Trường hợp giữa

Với các giả định đã chốt cùng Phòng Tài chính, NPV 3 năm ở lãi suất chiết khấu 12% là **637 triệu đồng**, hoàn vốn sau
khoảng **16,9 tháng**. Con số này chỉ đúng khi mọi giả định cùng đúng. Bảng dưới cho thấy giả định nào có thể làm nó đổi
dấu.

| Giả định (thấp / cao) | NPV khi thấp (triệu đ) | NPV khi cao (triệu đ) | Độ chênh (triệu đ) |
| --- | --- | --- | --- |
| Giờ tiết kiệm mỗi năm (1.800 / 4.200) | −169,8 | 1.444,2 | 1.614,0 |
| Giá một giờ công (240.000 / 320.000 đ) | 349,0 | 925,4 | 576,4 |
| Số lỗi tránh được mỗi năm (8 / 30) | 406,6 | 829,3 | 422,7 |
| Chi phí một lỗi (5 / 12 triệu đ) | 493,1 | 829,3 | 336,3 |
| Tiền phần cứng (800 / 1.100 triệu đ) | 737,2 | 437,2 | 300,0 |
| Hỗ trợ mỗi năm (200 / 300 triệu đ) | 733,2 | 493,1 | 240,2 |
| Vận hành mỗi năm (90 / 180 triệu đ) | 709,2 | 493,1 | 216,2 |
| Lãi suất chiết khấu (10% / 15%) | 691,6 | 561,3 | 130,3 |

## Giả định nào chi phối

Giờ tiết kiệm mỗi năm chi phối gấp gần ba lần mọi giả định khác: chỉ riêng nó ở mức thấp đã làm NPV âm 170 triệu. Đây
cũng là giả định có nguồn yếu nhất: pilot 4 tuần trên 120 hồ sơ, không có nhóm đối chứng, nên con số 3.000 giờ có thể
chứa cả phần nhanh lên do mùa vụ hay do người dùng biết mình đang được đo.

Đứng thứ hai là giá một giờ công, nhưng nguồn của nó mạnh: bảng lương theo bậc của Phòng Nhân sự. Đứng thứ ba là số lỗi
tránh được, và nguồn của nó yếu ngang giờ tiết kiệm: một ước lượng của trưởng ban, chưa ai đo. Các khoản chi phí đứng cuối
bảng; tiền phần cứng chênh 300 triệu giữa hai báo giá chỉ đổi NPV 300 triệu, không đổi dấu.

## Ba kịch bản

| Kịch bản | Tổ hợp giả định | NPV 3 năm (triệu đ) | Hoàn vốn |
| --- | --- | --- | --- |
| Xấu | Giờ tiết kiệm 1.800, lỗi tránh được 8, hỗ trợ 300 triệu; còn lại như trường hợp giữa | −544,5 | 73,0 tháng |
| Giữa | Như bảng đã chốt | 637,2 | 16,9 tháng |
| Tốt | Giờ tiết kiệm 4.200, lỗi tránh được 30; còn lại như trường hợp giữa | 1.636,3 | 10,2 tháng |

Kịch bản xấu không phải trường hợp mọi thứ cùng hỏng; nó chỉ gộp hai giả định chưa đo với mức hỗ trợ mà nhà cung cấp
đang đòi. Kết quả vẫn là mất hơn nửa tỷ đồng sau 3 năm.

## Điểm hoà vốn

Giữ mọi giả định khác ở trường hợp giữa, dự án hoà vốn trong 3 năm khi trợ lý tiết kiệm khoảng **2.050 giờ công mỗi
năm**, tức khoảng 171 giờ mỗi tháng, bằng 68% con số pilot. Nói cách khác: nếu mức tiết kiệm thật thấp hơn con số pilot
quá một phần ba, khoản đầu tư không thu hồi được trong 3 năm.

## Đề xuất

Đừng ký mua phần cứng trên con số 3.000 giờ hiện tại. Thay vào đó:

1. Đo lại giờ tiết kiệm 8 tuần, có một tổ chưa dùng trợ lý làm đối chứng, trên máy mượn của nhà cung cấp. Ngưỡng ra
   quyết định: mức đo được, sau khi trừ tổ đối chứng, phải từ 171 giờ mỗi tháng trở lên.
2. Trong 8 tuần đó, đếm số hồ sơ mà trợ lý bắt được sai sót người đọc bỏ qua, để thay ước lượng 20 lỗi bằng số đo.
3. Đàm phán hợp đồng hỗ trợ năm đầu ở mức 200 triệu, có điều khoản dừng sau 12 tháng. Khoản này không đổi dấu NPV nhưng
   giảm thiệt hại ở kịch bản xấu.

Hai báo giá phần cứng không cần đàm phán thêm lúc này: chênh lệch của chúng nhỏ hơn nhiều so với độ bất định của giờ tiết
kiệm.

## Giới hạn của phân tích này

Tornado đổi từng giả định một, trong khi giờ tiết kiệm và số lỗi tránh được thường đi cùng nhau: người dùng tin trợ lý
thì vừa đọc nhanh hơn vừa để trợ lý bắt lỗi nhiều hơn, và ngược lại. Vì vậy kịch bản xấu có thể xảy ra thường hơn bảng
gợi ý. Khoảng thấp và cao cũng do con người đặt, không phải khoảng tin cậy thống kê; khoảng của hai giả định chưa đo có
thể còn rộng hơn. Sau 8 tuần đo, chạy lại toàn bộ bảng trên số mới.

---

## Chấm bài mẫu theo rubric

| Tiêu chí | Điểm | Vì sao |
| --- | --- | --- |
| Trường hợp giữa | 2/2 | NPV 637 triệu, hoàn vốn 16,9 tháng, khớp `roi` |
| Tornado | 3/3 | 8 khoá, 16 con số khớp `roi`, sắp theo độ chênh |
| Hai giả định chi phối, độ tin cậy nguồn | 2/2 | Giờ tiết kiệm (nguồn yếu), giá giờ công (nguồn mạnh); nêu thêm lỗi tránh được |
| Ba kịch bản | 2/2 | Ghi rõ tổ hợp, NPV và hoàn vốn khớp `roi` |
| Điểm hoà vốn | 2/2 | 2.053 giờ/năm, nói thêm bằng giờ/tháng và % so với pilot |
| Đề xuất suy ra từ độ nhạy | 2/2 | Đo lại giả định chi phối với ngưỡng là điểm hoà vốn; không tốn công đàm phán khoản ít nhạy |
| Giới hạn | 2/2 | Giả định đi cùng nhau; khoảng do người đặt |

Không vi phạm lỗi loại trừ: mọi con số tính lại được bằng `roi`; kịch bản xấu có ba giả định ở mức bất lợi; khoảng 565
từ.

## Lỗi hay gặp

- Kịch bản xấu lấy mọi giả định ở mức bất lợi cùng lúc (NPV khoảng −946 triệu): con số đó gần như không thể xảy ra, CFO
  sẽ gạt cả bảng đi.
- Tornado đổi giả định theo ±10% đều cho mọi khoá: che mất việc khoảng của giờ tiết kiệm rộng hơn nhiều so với khoảng của
  giá điện.
- Đề xuất "đàm phán giảm giá phần cứng" khi bảng cho thấy phần cứng không đổi được dấu NPV.
- Báo điểm hoà vốn bằng đơn vị của mô hình ("2.053 giờ/năm") mà không nói nó so với số pilot thế nào.
