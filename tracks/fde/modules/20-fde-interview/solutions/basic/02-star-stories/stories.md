---
stories:
  - {title: Giữ ngày go-live khi khách xin thêm tính năng, competency: conflict, result: Go-live đúng ngày 15/3; tính năng tóm tắt ra sau 12 ngày}
  - {title: Đổi cấu hình không chạy eval, competency: learning, result: Quay lui trong 40 phút; 6 tháng sau đó không lần nào giảm quá 2 điểm}
  - {title: Khách muốn dự báo nhưng cần cảnh báo, competency: ambiguity, result: Khiếu nại giảm từ 120 xuống 70 cuộc gọi mỗi tuần}
  - {title: Câu trả lời một dòng cho quầy thuốc, competency: customer-obsession, result: Tỉ lệ nhân viên quầy dùng tăng từ 30% lên 78% sau 4 tuần}
---

# Bốn câu chuyện STAR

## Giữ ngày go-live khi khách xin thêm tính năng

Tháng 3 năm ngoái, hai tuần trước go-live trợ lý rà hồ sơ bồi thường cho một công ty bảo hiểm, trưởng phòng bồi thường xin
thêm tính năng tóm tắt hồ sơ. Tôi từ chối đưa tóm tắt vào go-live và tự làm demo tóm tắt trên 20 hồ sơ thật của chị ngay
tuần đó. Tôi thương lượng: go-live đúng ngày, tóm tắt vào bản kế tiếp, vì Ban Giám đốc của khách đã chốt ngày. Go-live đúng
ngày 15/3, tóm tắt ra sau 12 ngày, và chị giới thiệu chúng tôi cho phòng thẩm định.

## Đổi cấu hình không chạy eval

Tháng 9 năm ngoái, tuần thứ ba của pilot trợ lý hỏi đáp cho một ngân hàng, tôi đổi cách cắt đoạn tài liệu mà không chạy bộ
eval. Độ chính xác rơi từ 87% xuống 71% và khách phát hiện trước tôi. Tôi nói thẳng trong buổi họp rằng lỗi do tôi bỏ bước
eval. Tôi chọn quay lui ngay thay vì sửa tiếp, vì khách đang dùng thật. Quay lui xong trong 40 phút; tôi đưa bộ eval 200 câu
vào CI, và sáu tháng sau đó không bản nào tụt quá 2 điểm.

## Khách muốn dự báo nhưng cần cảnh báo

Đầu năm nay, một công ty vận tải nói với tôi "chúng tôi muốn AI dự báo". Tôi ngồi ba buổi với điều phối viên và thấy họ
cần biết sớm xe nào sẽ trễ. Dữ liệu 3 tháng chỉ có 40 lần trễ, quá ít để huấn luyện, nên tôi bỏ mô hình học máy và chọn
luật theo ngưỡng GPS. Phần tôi tự làm là viết bộ luật và chạy lại trên dữ liệu cũ; trưởng ca điều phối chỉnh ngưỡng cho từng
tuyến. Cảnh báo sớm trung bình 35 phút. Trước pilot: 120 cuộc gọi khiếu nại mỗi tuần; sau pilot: 70.

## Câu trả lời một dòng cho quầy thuốc

Tháng 6, sau một tháng triển khai trợ lý cho một chuỗi nhà thuốc, chỉ 30% nhân viên quầy còn dùng. Một dược sĩ nói với tôi:
"Tôi không có thời gian đọc ba đoạn văn khi khách đứng chờ." Tôi ngồi cạnh quầy hai ngày và ghi 60 câu hỏi thật; đội giao
diện thêm nút xem nguồn. Tôi chọn rút câu trả lời còn một dòng thay vì dạy nhân viên đọc nhanh, vì khách đứng chờ. Bốn tuần
sau, 78% nhân viên quầy dùng hằng ngày.
