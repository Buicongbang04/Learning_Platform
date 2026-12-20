# Lời giải: Chọn tính năng trong ngân sách ngày công

## Hướng làm

Bảng từng hàng: hàng `i` từ hàng `i − 1`, `row[b] = max(prev[b], prev[b − days] + value)` với `b ≥ days`. Giữ mọi hàng
(n × (B + 1) số) để đi ngược: hàng `i` khác hàng `i − 1` ở cột `b` nghĩa là tính năng `i` được chọn, trừ ngày công rồi lên
hàng trên. O(n·B) thời gian và bộ nhớ.

Lời giải: `solution.py`; lời giải bị chặn: `naive.py`.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 21/12/2026)

- 1 đơn vị máy ≈ 0,07 s; giới hạn = 40 đơn vị ≈ 2,8 s. Giới hạn rộng để bản đệ quy có nhớ theo `(i, b)` (đúng bậc, hằng
  số nặng hơn vài lần) qua: đo được 1,04 s, khoảng 0,4 × giới hạn.
- Lời giải tham chiếu ở n = 200, B = 10.000: 0,23 s, tức 0,08 × giới hạn.
- `naive.py` (thử mọi tập con): 0,30 s ở n = 18 và gấp đôi mỗi khi n tăng 1; ở n = 200 là 2²⁰⁰ tập.
- Đệ quy có nhớ theo `(i, b)` sâu n = 200 tầng, qua được giới hạn đệ quy và đúng bậc.

## Lỗi hay gặp

- Tham lam theo tỉ lệ giá trị trên ngày công: ca `tham-lam-ti-le-sai`.
- Duyệt `b` tăng dần trên **một** mảng: mỗi tính năng bị lấy nhiều lần (đó là knapsack không giới hạn).
