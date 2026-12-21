# Lời giải: Số cách chia bản ghi thành các batch

## Hướng làm

`ways[0] = 1`; `ways[t] = Σ ways[t - s]` với mọi `s ≤ t` trong `sizes`, lấy modulo ở mỗi bước. Tính `t` tăng dần nên mọi
`ways[t - s]` đã có. O(n·k) thời gian, O(n) bộ nhớ (giữ được O(max sizes) nếu dùng vòng đệm).

Lời giải: `solution.py`; lời giải bị chặn: `naive.py`.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 21/12/2026)

- 1 đơn vị máy ≈ 0,06 s; giới hạn = 15 đơn vị ≈ 0,90 s.
- Lời giải tham chiếu ở n = 300.000, 5 kích thước: 0,13 s, tức 0,15 × giới hạn.
- `naive.py` (liệt kê mọi cách bằng stack): 6,1 s ở n = 30. Số cách tăng khoảng 1,9 lần mỗi khi n tăng 1, nên ở n = 300.000
  không bao giờ xong.
- Đệ quy có nhớ (`functools.cache`) hỏng ở ca `n = 5.000` của `test_cases`.

## Lỗi hay gặp

- Lấy modulo một lần ở cuối: số khổng lồ làm phép cộng rất chậm.
- Đếm tổ hợp (không phân biệt thứ tự) thay vì chỉnh hợp.
