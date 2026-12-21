# Lời giải: bao lâu nữa độ trễ tăng lên

## Hướng làm

Stack giữ các chỉ số chưa tìm được phút cao hơn; giá trị tại các chỉ số đó **không tăng** từ đáy lên đỉnh. Với phút `i`,
pop mọi chỉ số `j` có `latencies[j] < latencies[i]` (lớn hơn hẳn, nên bằng nhau không pop) và ghi `out[j] = i - j`,
rồi push `i`. Chỉ số còn lại trong stack cuối cùng giữ `0`.

Lời giải: `solution.py`. Thời gian O(n) khấu hao (mỗi chỉ số push một lần, pop tối đa một lần), bộ nhớ O(n).

## Số đo (máy builder, 16 luồng, `nice -n 15`, 20/12/2026)

- 1 đơn vị máy ≈ 0,068 s; giới hạn = 10 đơn vị ≈ 0,68 s.
- Lời giải tham chiếu ở n = 500.000 (dãy giảm dần rồi một đỉnh cuối, stack sâu n): 0,06 s, tức 0,09 × giới hạn.
- `naive.py` (từ mỗi phút quét sang phải, O(n²) trên dãy giảm): 0,09 s ở n = 3.000. Ngoại suy theo n²:
  0,09 × (500.000 / 3.000)² ≈ 2.500 s, khoảng 3.600 × giới hạn.

## Lỗi hay gặp

- Pop khi `≤` thay vì `<`: phút có giá trị bằng nhau bị coi là "tăng".
- Lưu giá trị thay vì chỉ số trong stack: không tính được khoảng cách.
- Nhìn hai vòng lặp lồng nhau và kết luận O(n²): đây là câu người phỏng vấn hay hỏi tiếp.
