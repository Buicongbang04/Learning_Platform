# Lời giải: số đoạn ngày có tổng chênh lệch đúng bằng k

## Hướng làm

Tổng đoạn `i..j` = `prefix[j + 1] − prefix[i]`. Quét `j`, giữ `seen[s]` = số prefix đã gặp có tổng `s` (khởi đầu
`seen[0] = 1` cho prefix rỗng). Tại mỗi bước, số đoạn kết thúc ở `j` có tổng `k` là `seen[total − k]`; cộng vào đáp án
**trước** khi ghi `seen[total]` để không tính đoạn rỗng.

Lời giải: `solution.py`. Thời gian O(n), bộ nhớ O(n).

Hai con trỏ không dùng được vì có số âm: mở rộng cửa sổ không làm tổng tăng đơn điệu.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 20/12/2026)

- 1 đơn vị máy ≈ 0,062 s; giới hạn = 10 đơn vị ≈ 0,62 s.
- Lời giải tham chiếu ở n = 300.000: 0,027 s, tức 0,04 × giới hạn.
- `naive.py` (mọi cặp `i ≤ j` với tổng cộng dồn, O(n²)): 0,13 s ở n = 3.000. Ngoại suy theo n²: 0,13 × 10⁴ ≈ 1.300 s,
  khoảng 2.000 × giới hạn.

## Lỗi hay gặp

- Quên `seen[0] = 1`: bỏ sót mọi đoạn bắt đầu từ ngày 0.
- Ghi `seen[total]` trước khi đếm: với `k = 0` đếm thêm đoạn rỗng ở mỗi bước.
- Dùng cửa sổ trượt: đúng khi mọi số dương, sai khi có ngày âm.
