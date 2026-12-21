---
title: "Phát lại rate limit cửa sổ trượt trên access log"
level: advanced
services: []
files:
  - path: starter/solution.py
    note: Hàm throttled cần viết
  - path: tests/test_client_rate_limit.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/15-dsa-core/exercises/advanced/21-client-rate-limit -q
complexity: "O(n)"
perf:
  - func: throttled
    n: 200000
    units: 12
    complexity: "O(n)"
---

## Mục tiêu

Khách muốn bật rate limit cho API của sản phẩm nhưng sợ chặn nhầm khách hàng của họ. Trước khi bật, bạn **phát lại**
access log một ngày qua đúng luật rate limit dự kiến để biết bao nhiêu request sẽ bị chặn, của ai. Bài này là sliding
window log theo từng client: mỗi client một hàng đợi thời điểm, bỏ phần đã ra khỏi cửa sổ ở đầu hàng, thêm ở cuối hàng.

## Đề bài

Viết `throttled(log, limit, window)` trong `starter/solution.py`:

- `log`: danh sách `(ts, client)` theo thứ tự dòng log; `ts` là số nguyên giây, **không giảm**; `client` là chuỗi (API
  key, có thể chứa Unicode). Nhiều dòng có thể cùng `ts`; chúng được xử lý theo thứ tự trong log.
- `limit` (≥ 1) và `window` (giây, ≥ 1) là số nguyên; sai thì raise `ValueError`.
- Luật: request thứ `i` của client `c` lúc `t` được **cho qua** khi số request **đã được cho qua** của `c` có thời điểm
  trong `(t - window, t]` nhỏ hơn `limit`; ngược lại bị **chặn**. Request bị chặn không tính vào cửa sổ (client bị chặn
  không bị phạt thêm).
- Trả danh sách chỉ số (trong `log`) của các request bị chặn, tăng dần.

Ví dụ với `limit = 2`, `window = 10`: log `[(0, "k"), (1, "k"), (5, "k"), (10, "k"), (11, "k")]` trả `[2]`: lúc 5 đã có
hai request được qua trong `(-5, 5]`; lúc 10 cửa sổ là `(0, 10]`, chỉ còn request lúc 1 nên được qua; lúc 11 cửa sổ
`(1, 11]` có request lúc 10, được qua.

Bài advanced này **có test** (khác quy ước "advanced chỉ có SOLUTION.md" của module khác) vì đề thuật toán chấm được.

## Tiêu chí đạt

`tests/test_client_rate_limit.py`:

- `test_cases`: 8 ca có biên (log rỗng, `limit = 1`, cùng `ts`, ranh giới cửa sổ đúng bằng `window`, request bị chặn
  không tính, nhiều client độc lập, client Unicode).
- `test_invalid_arguments`: `limit = 0`, `window = 0` đều `ValueError`.
- `test_random_against_brute_force`: 300 log ngẫu nhiên (seed cố định) so với phát lại vét cạn.
- `test_perf`: `throttled` ở n = 200.000 dòng (20 client, `limit = 5.000`, `window = 25.000`) xong trong 12 đơn vị
  máy, cần O(n). Đếm lại `limit` lần cho qua gần nhất ở mỗi request (O(n·limit)) không qua.
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem
  mục 1 của README module. Test chạy hàm trong tiến trình con và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

`collections.deque` cho `popleft` O(1). `list.pop(0)` là O(n).

### Gợi ý 2

Mỗi thời điểm được cho qua vào hàng đợi đúng một lần và ra tối đa một lần: tổng chi phí O(n) dù có vòng `while` bên
trong.
