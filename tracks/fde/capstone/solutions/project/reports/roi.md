---
customer: Phòng Pháp chế của tập đoàn (hư cấu)
currency: đồng
inputs:
  contracts_per_month: 180
  minutes_saved_per_contract: 30
  hourly_cost: 400000
  errors_avoided_per_year: 0
  cost_per_error: 20000000
  hardware_cost: 250000000
  hardware_life_years: 5
  operations_per_year: 60000000
  support_per_year: 180000000
  discount_rate: 0.12
  years: 3
sources:
  contracts_per_month: "giả định: lượt 5 của docs/requirements.md (R1) nói 180, lượt 1 nói 50 đến 100; câu hỏi mở đầu tiên của M11, chờ số từ sổ theo dõi của phòng"
  minutes_saved_per_contract: "giả định: ước lượng của nhóm triển khai, chưa bấm giờ; lượt 1 và 5 nói 2 đến 4 giờ cho một hợp đồng"
  hourly_cost: "giả định: chi phí đầy đủ một giờ luật sư (lương, bảo hiểm, phúc lợi), chờ Phòng Nhân sự xác nhận"
  errors_avoided_per_year: "giả định: ghi 0 vì clause_recall M09 là 0,5172, chưa có bằng chứng hệ thống bắt được lỗi luật sư bỏ sót"
  cost_per_error: "giả định: chi phí trung bình một điều khoản bất lợi lọt qua, chị Lan ước trong buổi xem báo cáo"
  hardware_cost: "giả định: thêm RAM cho node của cluster để chạy model lớn hơn llm-small, theo kết luận định cỡ reports/sizing.md"
  hardware_life_years: "giả định: khấu hao đường thẳng 5 năm theo quy định tài sản cố định của tập đoàn"
  operations_per_year: "giả định: giờ quản trị của IT tập đoàn cho namespace quillo, điện và chỗ đặt máy"
  support_per_year: "giả định: hợp đồng hỗ trợ và cập nhật quillo hằng năm theo báo giá nộp Ban Mua sắm"
  discount_rate: "giả định: chi phí vốn 12% một năm do Phòng Tài chính dùng cho dự án nội bộ"
  years: "giả định: mô hình 3 năm, ngắn hơn đời khấu hao, theo cách Phòng Tài chính so dự án"
from_m09:
  citation_precision: 0.1875
  clause_recall: 0.5172
from_m05:
  model: llm-small
  tokens_per_s: 47.0
outputs:
  annual_benefit: 432000000
  annual_cost: 290000000
  annual_net: 142000000
  payback_months: 15.63
  npv: 211151603
sensitivity:
  - input: contracts_per_month
    low: 100
    high: 180
    npv_low: -250000000
    npv_high: 211151603
  - input: minutes_saved_per_contract
    low: 10
    high: 45
    npv_low: -480575802
    npv_high: 729947157
  - input: hourly_cost
    low: 300000
    high: 500000
    npv_low: -48246173
    npv_high: 470549380
  - input: errors_avoided_per_year
    low: 0
    high: 6
    npv_low: 211151603
    npv_high: 499371356
---

# Báo cáo ROI: trợ lý rà soát hợp đồng cho Phòng Pháp chế

Gửi chị Ngọc Lan và Phòng Tài chính. Tiền tính bằng đồng, công thức theo bài basic 01 module 13.

Giả định khối lượng: 180 hợp đồng mỗi tháng lấy từ lượt 5 của buổi khảo sát, nhưng ở lượt 1 chị Lan nói 50 đến 100, câu hỏi đó vẫn mở.

Giới hạn của số eval: lần đo M09 cho trích dẫn đúng 0,1875, nên luật sư vẫn phải mở hợp đồng gốc kiểm từng trích dẫn và 30 phút tiết kiệm mỗi hợp đồng chưa được chứng minh.

Kết quả: NPV ba năm là 211 triệu ở lãi suất chiết khấu 12% một năm, hoàn vốn phần cứng sau 15,6 tháng. Lợi ích 432 triệu một năm, chi phí 290 triệu một năm.

Trường hợp xấu: với 100 hợp đồng mỗi tháng, NPV âm 250 triệu và không bao giờ hoàn vốn. Hoà vốn ba năm cần khoảng 143 hợp đồng mỗi tháng.

Không cộng vào số: lỗi bỏ sót tránh được ghi là 0, vì độ phủ điều khoản 0,5172 cho thấy hệ thống còn bỏ qua gần nửa điều khoản có nhãn.

Đo lại: trong hai tuần pilot, nhóm triển khai ngồi cạnh 3 luật sư bấm giờ rà soát có và không có trợ lý; chị Lan gửi số hợp đồng 6 tháng gần nhất. Nhóm triển khai tính lại báo cáo ở cổng pilot.
