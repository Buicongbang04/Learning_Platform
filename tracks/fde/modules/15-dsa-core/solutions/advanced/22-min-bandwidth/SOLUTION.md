# Lời giải: băng thông tối thiểu để chuyển bundle kịp hạn

## Hướng làm

Với hạn mức `q`, số ngày cần (`_days_needed`) tính tham lam trong O(n): dồn bundle vào ngày hiện tại tới khi vượt `q`.
Số ngày **không tăng** khi `q` tăng, nên điều kiện "xong trong `days` ngày" đơn điệu theo `q`. Binary search trên đoạn
`[max(sizes), sum(sizes)]`: dưới `max(sizes)` thì bundle lớn nhất không bao giờ chuyển được; `sum(sizes)` thì một ngày
là đủ.

Lời giải: `solution.py`. Thời gian O(n log S) với S = `sum(sizes)`, bộ nhớ O(1) ngoài đầu vào.

## Rubric khi tự chấm (ngoài test)

| Mục | Đạt khi |
| --- | --- |
| Tính đơn điệu | Chứng minh được: `q` đủ thì mọi `q' > q` đủ (tham lam với `q'` không bao giờ cần nhiều ngày hơn) |
| Biên | Chọn được cận dưới và cận trên đúng, và nói vì sao tham lam là tối ưu cho một `q` cố định |
| Hiện trường | Đưa con số về đơn vị khách dùng (GB/ngày → Mbit/s trong cửa sổ truyền cho phép) và chừa dư phòng cho truyền lại |

## Số đo (máy builder, 16 luồng, `nice -n 15`, 20/12/2026)

- 1 đơn vị máy ≈ 0,061 s; giới hạn = 15 đơn vị ≈ 0,91 s.
- Lời giải tham chiếu ở n = 50.000 bundle (mỗi bundle 1 tới 10⁶ GB, S ≈ 2,5·10¹⁰), `days = 1.000`:
  0,058 s, tức 0,06 × giới hạn (khoảng 35 lượt tham lam).
- `naive.py` (thử `q` tăng dần từ `max(sizes)`): đáp án ở dữ liệu đo là 25.417.762 và `max(sizes)` là 999.983, nên cần
  khoảng 2,4·10⁷ lượt tham lam, mỗi lượt đo được 1,8 ms ở n = 50.000. Ước tính ≈ 44.000 s, khoảng 48.000 × giới hạn.

## Lỗi hay gặp

- Cận dưới bằng 1 hoặc 0: vẫn đúng nếu `_days_needed` xử lý bundle lớn hơn `q`, nhưng hàm tham lam ngây thơ sẽ trả số
  ngày sai (bundle không bao giờ vừa).
- Tìm `q` sao cho số ngày **đúng bằng** `days`: có thể không tồn tại.
- Quên trường hợp `sizes` rỗng (`max` của dãy rỗng lỗi).
