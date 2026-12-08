# Lời giải: baseline thời gian rà soát

## Hướng làm

- `_minutes` đổi từng dòng thành `(contract_id, contract_type, minutes)` và báo lỗi nêu `contract_id`.
- `summarize`: bỏ dòng dưới 10 phút, chia chỉ số theo loại hợp đồng, gọi `tukey_outliers` trên từng nhóm, gộp chỉ số
  ngoại lai rồi sắp lại theo thứ tự CSV. Thống kê trên phần còn lại.
- `tukey_outliers`: `numpy.percentile` mặc định, so nghiêm ngặt.
- `bootstrap_ci`: một lời gọi `rng.integers(0, n, size=(n_boot, n))`, trung bình theo hàng, percentile 2,5/97,5.
- `required_n`: `math.ceil((z * sd / margin) ** 2)`.

Lời giải: `baseline.py`.

## Kết quả trên log

| Chỉ số | Giá trị |
| --- | --- |
| Dòng ghi lỗi | `HD-2026-1045` (4 phút) |
| Ngoại lai | `HD-2026-1018` (655 phút), `HD-2026-1039` (512 phút), cả hai là tái bảo hiểm |
| Còn lại | 57 hợp đồng |
| Trung bình, trung vị | 91,7 phút; 79 phút |
| Khoảng 95% bootstrap | 80,8 – 103,8 phút |
| Cần bao nhiêu hợp đồng cho ±5 phút | 303 |

## Những điều bài cho thấy

- Không bỏ hai dòng 655 và 512 phút thì trung bình lên khoảng 108 phút. Một con số "trợ lý giúp giảm 15 phút" có thể
  chỉ là đồng hồ quên tắt trong baseline.
- Hàng rào chung cho mọi loại (trên 252,5 phút) sẽ cắt hợp đồng tái bảo hiểm 282 phút, vốn là hợp đồng dài thật. Rào theo
  từng loại giữ nó lại.
- Trung vị (79) thấp hơn trung bình (91,7): phân phối lệch phải. Khi báo cho khách, nói cả hai.
- `required_n` = 303 cho sai số ±5 phút, trong khi 4 tuần chỉ có 60 hợp đồng. Độ lệch chuẩn lớn chủ yếu vì trộn loại hợp
  đồng: trung bình theo loại từ 56 (lao động) tới 158 phút (tái bảo hiểm). Đo theo loại, hoặc đo lâu hơn, trước khi hứa
  một con số tiết kiệm nhỏ.

## Lỗi hay gặp

- Lặp lại quy tắc ngoại lai sau khi bỏ (mỗi lần bỏ thì hàng rào hẹp lại và lại có ngoại lai mới).
- Chọn quy tắc ngoại lai sau khi nhìn kết quả, sao cho con số đẹp. Quy tắc phải viết vào kế hoạch đo trước.
- Bootstrap bằng `rng.choice` hay theo thứ tự khác: đúng về thống kê nhưng ra số khác quy tắc.
- Dùng `np.std` mặc định (`ddof=0`) cho độ lệch chuẩn mẫu.
