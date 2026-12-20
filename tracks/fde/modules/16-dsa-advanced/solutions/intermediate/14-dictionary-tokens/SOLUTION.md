# Lời giải: Tách chuỗi lệnh dính liền theo từ điển

## Hướng làm

`best[i]` = số token ít nhất để tách `text[i:]`, tính từ cuối về đầu, chỉ thử token dài 1 … L (L là độ dài token dài nhất).
Dựng đáp án từ đầu: tại mỗi vị trí thử token dài nhất trước, chọn token đầu tiên mà `best` của phần còn lại đúng bằng
`best[i] − 1`. Cách dựng này cho đúng luật hoà (token đầu dài nhất, rồi token thứ hai dài nhất…). O(n·L) phép cắt chuỗi.

Lời giải: `solution.py`; lời giải bị chặn: `naive.py`.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 21/12/2026)

- Giới hạn = 8 đơn vị (sàn 0,5 s).
- Lời giải tham chiếu ở n = 20.000 ký tự, L = 12: 0,025 s, tức 0,05 × giới hạn.
- `naive.py` (cùng DP nhưng thử mọi điểm cắt `j > i`, O(n²)): 0,45 s ở n = 2.000. Ngoại suy theo n²: ≈ 45 s, khoảng 90 ×
  giới hạn.

## Lỗi hay gặp

- Tham lam token dài nhất từ trái sang: không phải số token ít nhất, và có khi không tách được dù có cách.
- Chọn hoà theo thứ tự chữ cái thay vì theo độ dài token.
