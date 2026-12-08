# Lời giải: TCO 3 năm on-prem và cloud

## Hướng làm

- `validate`: một hàm `_exact` kiểm mapping và tập khoá (thiếu, thừa) cho bảng giá, `onprem`, `cloud`, `usage`; một hàm
  `_amount` kiểm số không âm. Ràng buộc riêng: `gpu_count` nguyên, `maintenance_rate ≤ 1`, `pue ≥ 1`, giờ chạy ≤ 730,
  `years` nguyên 1–10, ngày và nguồn của bảng giá.
- `onprem`: `capex` một lần, `opex_per_year` gồm điện (theo PUE), bảo trì, chỗ đặt, giờ quản trị.
- `cloud`: tách `compute` (theo giờ chạy) khỏi `fixed`; `compare` dùng lại phần tách đó để giải điểm hoà vốn.

Lời giải: `tco.py`.

## Kiểm tay ca `gio-hanh-chinh` (220 giờ/tháng, 3 năm)

- On-prem: `capex` = 8.500 + 2 × 2.200 = 12.900. Điện 0,9 kW × 8.760 × 1,6 × 0,11 = 1.387,58; bảo trì 0,12 × 12.900 =
  1.548; chỗ đặt 1.800; quản trị 12 × 12 × 30 = 4.320. `opex` = 9.055,58/năm; 3 năm: 12.900 + 27.166,75 = **40.066,75**.
- Cloud: compute 12 × 220 × 2,4 = 6.336; lưu trữ 600; dữ liệu ra 216; quản trị 1.440. `opex` = 8.592/năm; 3 năm
  **25.776**. Cloud rẻ hơn 14.290,75.
- Hoà vốn: (40.066,75 − 3 × 2.256) / (3 × 12 × 2,4) ≈ **385 giờ/tháng**, tức khoảng 53% thời gian. Chạy giờ hành chính
  (220 giờ) thì thuê; chạy 24/7 (ca `chay-24-7`: 69.840 so với 40.066,75) thì mua.

## Những điều bài cho thấy

- Ca `du-lieu-lon`: điểm hoà vốn âm. Lưu trữ 20 TB và 3 TB dữ liệu ra mỗi tháng làm cloud đắt hơn on-prem ngay cả khi
  tắt máy. Với RAG trên kho tài liệu lớn, chi phí lưu trữ và dữ liệu ra hay bị quên.
- Ca `khong-gpu`: điểm hoà vốn 931 giờ, trên 730. Máy nhỏ, giá thuê thấp thì cloud rẻ hơn ngay cả khi chạy cả tháng.
- Ca `mot-nam` và `nam-nam`: cùng mức dùng 400 giờ, kết luận đảo chiều theo số năm. Hỏi khách định dùng bao lâu trước khi
  so.
- Giờ quản trị là khoản lớn nhất của on-prem trong bảng giá này (4.320/năm), lớn hơn tiền điện. Ở khách thật, đó là giờ
  của đội IT khách, và họ thường không tính.

## Lỗi hay gặp

- So giá mua máy với 36 tháng tiền thuê, bỏ quên điện, PUE, bảo trì, giờ quản trị.
- Cắt điểm hoà vốn về 0–730: mất thông tin "cloud luôn đắt hơn" hay "cloud luôn rẻ hơn".
- Nhận `maintenance_rate = 12` (phần trăm) hay `pue < 1`: con số chạy được nhưng vô nghĩa.
- Tính on-prem theo giờ dùng thực tế: máy mua rồi thì vẫn tốn điện và quản trị khi không ai hỏi.
