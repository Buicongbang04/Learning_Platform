# Lời giải: mô hình ROI

## Hướng làm

- `validate`: kiểm theo đúng thứ tự README (mapping, thiếu khoá, khoá lạ, kiểu và dấu, `discount_rate`, số năm, `years ≤
  hardware_life_years`). `bool` bị loại trước vì `True` là `int` trong Python. Trả bản sao để không sửa đầu vào.
- `annual_benefit`, `annual_cost`: viết thẳng công thức. Khấu hao chỉ nằm trong `annual_cost`.
- `payback_months` và `npv` dùng chung `cash = annual_benefit − running`, không có khấu hao: tiền phần cứng đã nằm ở năm
  0 của NPV và ở tử số của hoàn vốn.
- `roi`: gọi `validate` rồi gom 5 khoá.

Lời giải: `roi.py`.

## Kiểm tay ca `co-ban`

2.000 giờ × 300.000 đ + 8 lỗi × 20 triệu = 600 + 160 = **760 triệu/năm**. Chi phí năm: 500 triệu / 5 năm + 60 + 120 =
**280 triệu**. Dòng tiền ròng: 760 − 180 = 580 triệu/năm, nên hoàn vốn 12 × 500 / 580 ≈ **10,34 tháng**. NPV 3 năm ở
10%: 580 × (1/1,1 + 1/1,21 + 1/1,331) = 580 × 2,48685 ≈ 1.442,37 triệu, trừ 500 triệu năm 0 ≈ **942,37 triệu**.

## Những điều bài cho thấy

- Ca `mot-nam` và `co-ban` có cùng dòng tiền và cùng hoàn vốn 10,34 tháng. Khấu hao 1 năm làm chi phí năm lên 680 triệu,
  lãi ròng năm chỉ còn 80 triệu: con số kế toán và con số tiền mặt kể hai câu chuyện khác nhau.
- Ca `hoan-von-sau-ky`: hoàn vốn 22 tháng nhưng mô hình chỉ 2 năm, NPV âm. Hoàn vốn dưới thời gian mô hình chưa đủ khi
  có chiết khấu; hoàn vốn không chiết khấu luôn lạc quan hơn NPV.
- Ca `chiet-khau-cao`: cùng dòng tiền, NPV từ 942 triệu xuống 316 triệu. Lãi suất là một giả định cần ghi rõ, thường do
  phòng tài chính của khách cho.
- Ca `dong-tien-bang-0`: lợi ích 180 triệu vừa đủ bù chi phí chạy, không bao giờ hoàn vốn. Trả `None` thay vì `inf` hay
  số âm để người đọc không hiểu nhầm.

## Lỗi hay gặp

- Trừ khấu hao trong dòng tiền khi tính NPV: trừ phần cứng hai lần, NPV thấp hơn thật.
- Chiết khấu cả khoản đầu tư năm 0, hoặc cho dòng tiền rơi vào đầu năm (`t` từ 0): NPV lệch.
- Trả số âm hay `inf` cho hoàn vốn khi dòng tiền ≤ 0, hoặc chia cho 0.
- Nhận `discount_rate = 12` (ghi phần trăm): NPV gần như chỉ còn khoản đầu tư âm, và không ai để ý.
- Nhận `years = 3.0` hay `True` từ YAML/JSON: `range(1, years + 1)` lỗi hoặc ra sai.
