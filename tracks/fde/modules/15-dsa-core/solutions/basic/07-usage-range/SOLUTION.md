# Lời giải: tổng dung lượng theo khoảng ngày

## Hướng làm

Dựng `prefix` dài `n + 1` với `prefix[0] = 0`, `prefix[k] = daily[0] + … + daily[k-1]` (`itertools.accumulate`). Câu
`(lo, hi)` trả `prefix[hi + 1] - prefix[lo]`. Kiểm `0 ≤ lo ≤ hi < n` cho từng câu, sai thì `ValueError`.

Lời giải: `solution.py`. Thời gian O(n + q), bộ nhớ O(n).

## Số đo (máy builder, 16 luồng, `nice -n 15`, 20/12/2026)

- 1 đơn vị máy ≈ 0,061 s; giới hạn = 10 đơn vị ≈ 0,61 s.
- Lời giải tham chiếu ở n = q = 200.000: 0,05 s, tức 0,08 × giới hạn.
- `naive.py` (`sum(daily[lo:hi + 1])` mỗi câu, O(n·q)): 0,48 s ở n = q = 10.000. Ngoại suy theo n·q = n²:
  0,48 × 400 ≈ 190 s, khoảng 320 × giới hạn. Câu hỏi trong bài đo phủ khoảng một phần ba tới toàn bộ dãy.

## Lỗi hay gặp

- Lệch một: `prefix[hi] - prefix[lo]` bỏ mất ngày `hi`.
- Không kiểm câu sai: `hi = n` gây `IndexError` thay vì `ValueError`, còn `lo > hi` trả số âm vô nghĩa.
- Chỉ số âm của Python (`prefix[-1]`) làm câu sai trả về một con số "có vẻ đúng".
