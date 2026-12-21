# Lời giải: trung bình trượt của độ trễ

## Hướng làm

Tính tổng cửa sổ đầu `sum(latencies[:k])`, rồi mỗi bước cộng phần tử mới vào và trừ phần tử vừa rơi khỏi cửa sổ. Kiểm
`k ≤ 0` (`ValueError`) và `k > n` (trả `[]`) trước.

Lời giải: `solution.py`. Thời gian O(n), không phụ thuộc k; bộ nhớ O(n) cho kết quả.

Cộng dồn số thực có tích luỹ sai số làm tròn. Với `int` (ms) thì tổng chính xác tuyệt đối; với `float`, sai số sau
500.000 bước vẫn nằm xa dưới ngưỡng `1e-9` tương đối mà bộ chấm dùng. Khi cần tuyệt đối chính xác trên chuỗi float rất
dài, cộng lại tổng từ đầu mỗi vài nghìn bước, hoặc dùng `math.fsum` cho cửa sổ đầu.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 20/12/2026)

- 1 đơn vị máy ≈ 0,063 s; giới hạn = 10 đơn vị ≈ 0,63 s.
- Lời giải tham chiếu ở n = 500.000, k = 5.000: 0,045 s, tức 0,07 × giới hạn.
- `naive.py` (`sum` lại từng cửa sổ, O(n·k)): 1,57 s ở n = 50.000 cùng k = 5.000. Ngoại suy tuyến tính theo số cửa sổ:
  1,57 × 10 ≈ 16 s, khoảng 25 × giới hạn.

## Lỗi hay gặp

- Lệch một ở độ dài kết quả (`n - k` thay vì `n - k + 1`).
- Trừ `latencies[i - k + 1]` thay vì `latencies[i - k]`.
- Chia nguyên `//`: mất phần lẻ.
