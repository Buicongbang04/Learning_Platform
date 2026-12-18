---
title: "Phân tích độ nhạy và kịch bản cho mô hình ROI"
level: advanced
services: []
files:
  - path: starter/sensitivity-memo.md
    note: Khung memo; bạn viết vào đây
run: []
---

## Mục tiêu

Một con số NPV là một lời hứa ngầm rằng mọi giả định đều đúng. CFO giỏi sẽ hỏi: "giả định nào sai thì con số này sụp?".
Bài này làm phân tích độ nhạy một chiều (tornado), ba kịch bản và điểm hoà vốn cho mô hình ROI của bài basic 01, rồi viết
memo nói nên đo hay đàm phán cái gì trước khi ký.

## Đề bài

Khách (hư cấu): Ban Bồi thường, Tổng công ty Bảo hiểm Sao Mai, muốn dùng trợ lý đọc hồ sơ bồi thường. Nhóm triển khai
và Phòng Tài chính chốt trường hợp giữa và khoảng hợp lý của từng giả định:

| Khoá (bài basic 01) | Trường hợp giữa | Thấp | Cao | Nguồn của khoảng |
| --- | --- | --- | --- | --- |
| `hours_saved_per_year` | 3.000 | 1.800 | 4.200 | Pilot 4 tuần trên 120 hồ sơ, chưa có nhóm đối chứng |
| `hourly_cost` | 280.000 đ | 240.000 đ | 320.000 đ | Phòng Nhân sự, theo bậc chuyên viên |
| `errors_avoided_per_year` | 20 | 8 | 30 | Ước của trưởng ban, chưa đo |
| `cost_per_error` | 8 triệu đ | 5 triệu đ | 12 triệu đ | Phòng Tài chính, số bồi thường trả thừa 2025 |
| `hardware_cost` | 900 triệu đ | 800 triệu đ | 1.100 triệu đ | Hai báo giá, một báo giá chưa gồm GPU dự phòng |
| `operations_per_year` | 120 triệu đ | 90 triệu đ | 180 triệu đ | Phòng CNTT |
| `support_per_year` | 240 triệu đ | 200 triệu đ | 300 triệu đ | Nhà cung cấp, còn đàm phán |
| `discount_rate` | 0,12 | 0,10 | 0,15 | Phòng Tài chính |

`hardware_life_years` = 5, `years` = 3. Mọi con số tính bằng công thức của bài basic 01 (chạy `roi.py` của bạn).

Viết `starter/sensitivity-memo.md` gửi Giám đốc Tài chính, **400–800 từ** (không tính bảng và tiêu đề), gồm:

1. Trường hợp giữa: NPV 3 năm và hoàn vốn.
2. Bảng tornado: với mỗi khoá trong bảng trên, NPV khi khoá đó ở mức thấp và ở mức cao (các khoá khác giữ trường hợp
   giữa), độ chênh, sắp theo độ chênh giảm dần.
3. Hai giả định chi phối kết quả nhất và vì sao (nguồn của khoảng yếu hay mạnh).
4. Ba kịch bản (xấu, giữa, tốt), mỗi kịch bản ghi rõ khoá nào ở mức nào, kèm NPV và hoàn vốn.
5. Điểm hoà vốn của giả định chi phối nhất: giá trị làm NPV 3 năm bằng 0, các khoá khác giữ trường hợp giữa.
6. Đề xuất: đo gì, đàm phán gì, hay đặt điều kiện gì trước khi ký, gắn với kết quả độ nhạy.
7. Giới hạn của phân tích một chiều.

Không có test tự động. Tự chấm theo rubric dưới đây; bài mẫu và cách chấm ở `solutions/`.

## Tiêu chí đạt

Rubric 15 điểm, đạt khi ≥11 và không có lỗi loại trừ:

| Tiêu chí | Điểm |
| --- | --- |
| Trường hợp giữa có NPV và hoàn vốn đúng công thức | 2 |
| Tornado đủ 8 khoá, mỗi dòng đúng công thức, sắp theo độ chênh | 3 |
| Nêu hai giả định chi phối nhất và nhận xét về độ tin cậy nguồn của chúng | 2 |
| Ba kịch bản ghi rõ tổ hợp giả định, NPV và hoàn vốn đúng công thức | 2 |
| Điểm hoà vốn của giả định chi phối nhất, đúng công thức, nói bằng đơn vị người đọc hiểu | 2 |
| Đề xuất cụ thể (đo gì, bao lâu, hay điều kiện hợp đồng) suy ra từ kết quả độ nhạy | 2 |
| Nêu giới hạn của phân tích một chiều (các giả định đi cùng nhau, khoảng do ai đặt) | 2 |

Lỗi loại trừ: một con số không tính lại được bằng công thức bài basic 01 từ giả định đã ghi; kịch bản "xấu" mà không có
giả định nào ở mức bất lợi; memo ngoài 400–800 từ.

## Gợi ý

### Gợi ý 1

Viết một vòng lặp nhỏ gọi `roi` của bạn cho từng khoá ở mức thấp và cao. Đừng tính tay: mười sáu lần tính tay là mười sáu
cơ hội sai.

### Gợi ý 2

Với chiết khấu cố định, NPV là hàm bậc nhất của giờ tiết kiệm. Điểm hoà vốn giải được bằng một phép chia, không cần dò.

### Gợi ý 3

Giả định chi phối nhất thường cũng là giả định có nguồn yếu nhất. Đó không phải trùng hợp: khoảng rộng vì chưa ai đo.
