# Lời giải: mock DSA 45 phút

## Hướng làm

- `first_repeat_request`: một lượt, set mã đã thấy; gặp mã có trong set thì trả ngay. O(n).
- `longest_stable_window`: cửa sổ trượt, deque tăng giữ chỉ số ứng viên min, deque giảm giữ ứng viên max. Vượt dung sai thì
  tăng `start` và bỏ phần tử đầu deque đã ra khỏi cửa sổ. Mỗi chỉ số vào và ra mỗi deque một lần: O(n).
- `pair_count_within`: sắp xếp, hai con trỏ. `a[l] + a[r] ≤ limit` thì mọi `a[l] + a[k]` với `l < k ≤ r` cũng vừa: cộng
  `r − l`, tăng `l`; không thì giảm `r`. O(n log n).

Lời giải: `solution.py`; lời giải bị chặn: `naive.py`.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 21/12/2026)

1 đơn vị máy ≈ 0,06 s. Ở n = 200.000:

| Hàm | Lời giải | Giới hạn | `naive.py` |
| --- | --- | --- | --- |
| `first_repeat_request` | 0,02 s | 8 đơn vị ≈ 0,5 s | `request in ids[:i]`: 0,10 s ở n = 5.000, ngoại suy n² ≈ 165 s |
| `longest_stable_window` | 0,07 s | 15 đơn vị ≈ 0,9 s | thử mọi điểm đầu: 6,7 s ở n = 20.000 (cùng dạng đầu vào), ngoại suy tuyến tính ≈ 67 s |
| `pair_count_within` | 0,03 s | 10 đơn vị ≈ 0,6 s | mọi cặp: 0,18 s ở n = 3.000, ngoại suy n² ≈ 790 s |

## Lỗi hay gặp

- Hàm 1 trả mã có lần xuất hiện **đầu** sớm nhất trong các mã lặp (`["a", "b", "b", "a"]` cho `"a"`): sai đề.
- Hàm 2 dùng `max(window) - min(window)` mỗi bước: O(n × cửa sổ), bị chặn.
- Hàm 3 sắp xếp tại chỗ `latencies.sort()`: sửa list của người gọi.
- Hàm 3 đếm cả cặp `i = j` hay đếm hai lần `(i, j)` và `(j, i)`.
