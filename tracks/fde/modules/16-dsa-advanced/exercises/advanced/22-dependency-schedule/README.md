---
title: "Lịch cài đặt có phụ thuộc, giới hạn người làm và đường găng"
level: advanced
services: []
files:
  - path: starter/solution.py
    note: Hàm schedule cần viết
  - path: tests/test_dependency_schedule.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/16-dsa-advanced/exercises/advanced/22-dependency-schedule -q
complexity: "O((n + m) log n)"
perf:
  - func: schedule
    n: 50000
    units: 25
    complexity: "O((n + m) log n)"
---

## Mục tiêu

Đợt triển khai ở khách có hàng chục việc phụ thuộc nhau (tải bundle, kiểm chữ ký, dựng database, migrate, smoke test) và
chỉ có vài kỹ sư trong cửa sổ bảo trì. Khách hỏi: xong lúc nào, và việc nào trễ thì cả đợt trễ? Bài này ghép topological
order, quy hoạch động trên DAG (đường găng) và mô phỏng sự kiện với heap theo một **luật xếp lịch công bố** (list
scheduling), để hai người làm ra cùng một lịch.

## Đề bài

Viết `schedule(tasks, workers)` trong `starter/solution.py`:

- `tasks`: dict tên việc → `(duration, deps)`; `duration` nguyên ≥ 1 (phút), `deps` là list tên việc phải **xong** trước
  khi việc này bắt đầu. `workers ≥ 1` người, giống nhau, mỗi người làm một việc một lúc, làm liền không ngắt.
- Lỗi thì raise `ValueError`, thông báo nêu: `duration` khi `duration < 1`, `workers` khi `workers < 1`, tên việc thiếu khi
  phụ thuộc tên không có, chữ `vòng` khi có vòng phụ thuộc (kể cả việc tự phụ thuộc chính nó).
- **Độ ưu tiên** của việc `t`: `level(t) = duration(t) + max(level(u) cho mọi u phụ thuộc t)` (0 nếu không ai phụ thuộc
  `t`), tức độ dài đường dài nhất từ lúc `t` bắt đầu tới hết.
- **Luật xếp lịch:** thời điểm bắt đầu là 0. Tại mỗi thời điểm: (1) mọi việc kết thúc đúng lúc này xong cùng lúc và trả
  người; (2) chừng nào còn người rảnh và còn việc **sẵn sàng** (mọi phụ thuộc đã xong), giao việc có `level` lớn nhất,
  hoà thì tên nhỏ nhất, bắt đầu ngay lúc này; (3) nhảy tới thời điểm kết thúc sớm nhất kế tiếp.
- **Đường găng:** bắt đầu từ việc có `level` lớn nhất (hoà: tên nhỏ nhất); từ việc `t` đi tới việc `u` phụ thuộc `t` có
  `level(u) = level(t) − duration(t)` (hoà: tên nhỏ nhất), dừng khi `level(t) = duration(t)`.
- Trả dict `{"makespan": thời điểm xong việc cuối (0 nếu không có việc), "starts": {tên: thời điểm bắt đầu},
  "critical_path": [tên…], "critical_length": tổng duration trên đường găng (0 nếu không có việc)}`.

Ví dụ: `fetch` 3, `verify` 1 (sau `fetch`), `db` 5, `migrate` 2 (sau `db`, `verify`), `smoke` 1 (sau `migrate`), 2 người:
`db` (level 8) và `fetch` (level 7) bắt đầu lúc 0; `verify` lúc 3; `migrate` lúc 5; `smoke` lúc 7; makespan 8; đường găng
`db → migrate → smoke`, dài 8.

Bài advanced này **có test** (khác quy ước "advanced chỉ có SOLUTION.md" của module khác) vì đề thuật toán chấm được.

## Tiêu chí đạt

`tests/test_dependency_schedule.py`:

- `test_cases`: 7 ca (rỗng, một việc, ví dụ đề bài với 2 và 1 người, hoà theo tên, ưu tiên đường dài, Unicode), so khớp
  toàn bộ dict; `test_invalid_input`: vòng hai việc, tự phụ thuộc, phụ thuộc lạ, `duration = 0`, `workers = 0` (kiểm cả
  thông báo); `test_long_chain_needs_iteration`: chuỗi 2.500 việc, tính `level` bằng đệ quy vỡ giới hạn đệ quy ở đây.
- `test_random_against_brute_force`: 200 bộ ngẫu nhiên (seed cố định) so với mô phỏng từng bước O(n²).
- `test_perf`: `schedule` ở n = 50.000 việc (khoảng 100.000 phụ thuộc, 8 người) xong trong 25 đơn vị máy, cần
  O((n + m) log n). Bộ chấm kiểm lịch hợp lệ (không quá 8 việc cùng lúc, phụ thuộc xong trước, đường găng nối liền và đúng
  độ dài). Test này chặn lời giải mỗi lần giao việc quét lại mọi việc để tìm việc sẵn sàng (O(n²)).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem mục
  1 của README module 15. Test chạy hàm trong tiến trình con (giới hạn đệ quy 1.000 tầng: tính `level` bằng thứ tự topo,
  không đệ quy) và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Một thứ tự topo (Kahn) cho cả việc phát hiện vòng lẫn thứ tự tính `level`: duyệt **ngược** thứ tự topo.

### Gợi ý 2

Hai heap: việc sẵn sàng theo `(-level, tên)`, việc đang chạy theo `(thời điểm kết thúc, tên)`.
