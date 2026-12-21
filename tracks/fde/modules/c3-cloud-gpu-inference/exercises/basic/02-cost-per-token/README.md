---
title: "Chi phí mỗi triệu token: GPU cloud so với máy on-prem của M13"
level: basic
services: []
files:
  - path: starter/cost_per_token.py
    note: Ba hàm cần viết
  - path: starter/COST.md
    note: Giá tham chiếu dùng trong ví dụ (đã có)
  - path: tests/fixtures/roi-inputs.yaml
    note: Số on-prem lấy từ báo cáo ROI M13 và định cỡ M05 của capstone
  - path: tests/test_cost_per_token.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/c3-cloud-gpu-inference/exercises/basic/02-cost-per-token -q
---

## Mục tiêu

Khách hỏi "thuê GPU theo giờ hay mua máy?" Câu trả lời dùng được là một con số chung: USD cho mỗi triệu token sinh ra, ở hai
phía, cùng mức tải. Bài này viết ba hàm tính nó, dùng số on-prem của báo cáo ROI ở capstone M13, chạy offline.

## Đề bài

Viết trong `starter/cost_per_token.py`:

1. `usd_per_million_tokens(price_per_hour, tokens_per_s, utilization=1.0)`: giá thuê một giờ chia số token sinh trong giờ đó
   (`tokens_per_s × 3600 × utilization`), nhân 1.000.000.
2. `onprem_usd_per_million_tokens(inputs, tokens_per_s, *, usd_per_vnd, utilization, hours_per_year=8760)`: chi phí năm của
   máy on-prem là `hardware_cost / hardware_life_years + operations_per_year` (đồng, khoá của `inputs` ở M13), đổi ra USD bằng
   `usd_per_vnd`, chia số token một năm (`tokens_per_s × 3600 × hours_per_year × utilization`), nhân 1.000.000.
3. `breakeven_million_tokens_per_month(price_per_hour, cloud_tokens_per_s, inputs, *, usd_per_vnd)`: số triệu token mỗi tháng
   mà ở đó thuê cloud (chỉ trả giờ chạy, tải đầy) tốn bằng chi phí on-prem của một tháng (một phần mười hai chi phí năm).

`inputs` là bất kỳ `Mapping` nào. Số không dương (hay NaN, hay `bool`), `utilization` ngoài (0; 1], thiếu khoá on-prem:
`ValueError` nêu tên. `operations_per_year` được bằng 0.

## Tiêu chí đạt

`tests/test_cost_per_token.py`: ba ca giá cloud, mặc định tải đầy, ca on-prem từ số M13 (250 triệu đồng khấu hao 5 năm, 60
triệu đồng vận hành, 47 tokens/s, tỉ giá 25.000 đồng/USD, tải 10% cho 29,686 USD mỗi triệu token), `MappingProxyType`, giờ
hành chính, điểm hoà vốn, sáu ca đầu vào sai và một ca thiếu khoá.

## Gợi ý

### Gợi ý 1

`utilization` là phần thời gian máy thật sự sinh token. Máy on-prem trả tiền cả năm dù rảnh, nên tải thấp làm giá mỗi token
on-prem tăng vọt; cloud chỉ trả giờ chạy nếu bạn tắt được máy khi rảnh.

### Gợi ý 2

Điểm hoà vốn trả lời câu khách hay hỏi nhất: "dùng bao nhiêu thì nên mua máy?". Dưới điểm đó, thuê theo giờ rẻ hơn.
