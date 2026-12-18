---
customer: Tổng công ty Bảo hiểm Sao Mai (hư cấu)
source: tests/fixtures/facts.yaml
inputs:
  hours_saved_per_year: 1520
  hourly_cost: 350000
  errors_avoided_per_year: 10
  cost_per_error: 15000000
  hardware_cost: 620000000
  hardware_life_years: 5
  operations_per_year: 96000000
  support_per_year: 180000000
  discount_rate: 0.12
  years: 3
outputs: {annual_benefit: 682000000, annual_cost: 400000000, annual_net: 282000000, payback_months: 18.33, npv: 355143495}
downside: {hours_saved_per_year: 960, errors_avoided_per_year: 6, npv: -259725310, payback_months: 49.6}
decision: {owner: "Lê Minh Quân, Giám đốc Tài chính", due: 2026-12-29, amount: 620000000}
---

# Tờ trình: máy chủ cho trợ lý rà soát hợp đồng

Gửi ông Lê Minh Quân, Giám đốc Tài chính. Ngày 22/12/2026.

Đề nghị: Duyệt 620 triệu đồng mua máy chủ GPU đặt tại phòng máy của công ty, cho trợ lý rà soát hợp đồng của Ban Pháp
chế.

Lợi ích mỗi năm: 682 triệu đồng. Ban rà 4.800 hợp đồng mỗi năm, mỗi hợp đồng nhanh hơn 19 phút, tức 1.520 giờ công;
nhân 350.000 đồng một giờ là 532 triệu. Tránh thêm 10 lỗi bỏ sót, mỗi lỗi 15 triệu, là 150 triệu.

Hoàn vốn và NPV: Hoàn vốn sau khoảng 18,3 tháng. NPV 3 năm ở lãi suất chiết khấu 12% là 355 triệu đồng.

Trường hợp xấu: Ở đầu thấp của khoảng đo (12 phút mỗi hợp đồng, 6 lỗi mỗi năm), hoàn vốn mất 49,6 tháng và NPV 3 năm âm
260 triệu đồng.

Chi phí chạy hằng năm: vận hành 96 triệu (điện, chỗ đặt máy, giờ quản trị của Phòng CNTT) và hỗ trợ phần mềm 180 triệu.

Giả định quan trọng nhất: mỗi hợp đồng vẫn nhanh hơn từ 14 phút trở lên sau đợt đo; dưới mức đó NPV âm. Ban Pháp chế báo
thời gian rà soát mỗi tháng, nhóm triển khai báo lại ông sau 6 tháng.

Người duyệt và hạn: ông Lê Minh Quân, tại buổi họp ngân sách ngày 29/12/2026.

Nếu lỡ buổi họp đó: tờ trình chuyển sang quý 2/2027, còn máy mượn phải trả ngày 15/01/2027, nên ba văn phòng rà tay khoảng
ba tháng, mất chừng 380 giờ công.
