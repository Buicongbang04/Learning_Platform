---
title: "Số node GPU ít nhất đạt công suất yêu cầu"
level: intermediate
services: []
files:
  - path: starter/solution.py
    note: Hàm min_nodes cần viết
  - path: tests/test_gpu_node_mix.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/16-dsa-advanced/exercises/intermediate/15-gpu-node-mix -q
complexity: "O(T·k)"
perf:
  - func: min_nodes
    n: 200000
    units: 15
    complexity: "O(T·k)"
---

## Mục tiêu

Khách cần cụm inference đạt một công suất token/giây cho trước. Nhà cung cấp phần cứng của họ có vài loại node, mỗi loại
một công suất; mỗi node thêm là thêm một hợp đồng bảo trì, nên khách muốn **ít node nhất**. Bài này là biến thể của coin
change: quy hoạch động trên công suất, và lý do vì sao chọn tham lam loại lớn nhất là sai.

## Đề bài

Viết `min_nodes(capacities, target)` trong `starter/solution.py`:

- `capacities`: list công suất các loại node (số nguyên dương, có thể trùng, có thể rỗng; mỗi loại mua bao nhiêu node cũng
  được). Công suất ≤ 0 thì raise `ValueError`.
- `target`: công suất cần đạt (số nguyên). Một tổ hợp node **đạt** khi tổng công suất **≥** `target`.
- Trả số node ít nhất để đạt; `target ≤ 0` trả `0`; không có loại nào mà `target > 0` thì trả `-1`.

Ví dụ: loại `[40, 24, 80]`, cần `100`: trả `2` (`80 + 24` hay `80 + 40`). Với `[1, 3, 4]` cần `6`: trả `2` (`3 + 3`),
tham lam `4 + 1 + 1` ra 3.

## Tiêu chí đạt

`tests/test_gpu_node_mix.py`:

- `test_cases`: 7 ca (`target = 0`, không có loại, một loại phải dư, tham lam sai, ví dụ đề bài, loại trùng, vừa khít);
  `test_invalid_capacity`.
- `test_random_against_brute_force`: 300 bộ nhỏ (seed cố định) so với tìm theo số node tăng dần.
- `test_perf`: `min_nodes` ở T = n = 200.000 với k = 8 loại xong trong 15 đơn vị máy, cần O(T·k). Test này chặn lời giải
  mở rộng tập tổng công suất theo từng số node (O(T·k × số node)).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem mục
  1 của README module 15. Test chạy hàm trong tiến trình con (giới hạn đệ quy 1.000 tầng) và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

`best[t]` = số node ít nhất để đạt **ít nhất** `t`. Node cuối cùng có công suất `c` thì phần còn lại cần đạt `max(0, t - c)`.
