---
title: "Nhiều job bảo trì nhất không chồng nhau"
level: intermediate
services: []
files:
  - path: starter/solution.py
    note: Hàm max_jobs cần viết
  - path: tests/test_max_maintenance_jobs.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/16-dsa-advanced/exercises/intermediate/19-max-maintenance-jobs -q
complexity: "O(n log n)"
perf:
  - func: max_jobs
    n: 200000
    units: 12
    complexity: "O(n log n)"
---

## Mục tiêu

Cuối tuần này IT của khách cho bạn một máy chủ thử nghiệm và một danh sách job bảo trì muốn chạy, mỗi job có giờ bắt đầu
và kết thúc cố định. Máy chỉ chạy được một job mỗi lúc. Câu hỏi: chạy được **nhiều job nhất** là bao nhiêu? Bài này là
interval scheduling bằng tham lam, và quan trọng hơn: chứng minh vì sao tham lam đúng.

## Đề bài

Viết `max_jobs(jobs)` trong `starter/solution.py`:

- `jobs`: list cặp số nguyên `(start, end)`, nửa mở `[start, end)`, không theo thứ tự. `start ≥ end` thì raise `ValueError`.
- Hai job chạy được cùng nhau khi không chồng nhau; job kết thúc lúc `t` và job bắt đầu lúc `t` **không** chồng nhau.
- Trả số job lớn nhất chọn được.

Ví dụ: `[(1, 4), (3, 5), (0, 6), (5, 7), (3, 9), (5, 9), (6, 10), (8, 11)]` trả `3` (vd. `(1, 4)`, `(5, 7)`, `(8, 11)`).

## Tiêu chí đạt

`tests/test_max_maintenance_jobs.py`:

- `test_cases`: 7 ca (rỗng, một job, ví dụ đề bài, job dài che nhiều job ngắn, nối đuôi, trùng hệt, số âm);
  `test_invalid_job`.
- `test_random_against_brute_force`: 300 bộ nhỏ (seed cố định) so với thử mọi tập con.
- `test_perf`: `max_jobs` ở n = 200.000 job (một nửa là job dài phủ cả cuối tuần) xong trong 12 đơn vị máy, cần O(n log n). Test này chặn quy hoạch động "job
  trước gần nhất không chồng" tìm bằng quét tuyến tính (O(n²)).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem mục
  1 của README module 15. Test chạy hàm trong tiến trình con (giới hạn đệ quy 1.000 tầng) và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Thử ba luật tham lam trên giấy: bắt đầu sớm nhất, ngắn nhất, kết thúc sớm nhất. Tìm phản ví dụ cho hai luật sai.

### Gợi ý 2

Chứng minh "đổi chỗ" (exchange argument): một lời giải tối ưu bất kỳ có thể thay job đầu tiên của nó bằng job kết thúc sớm
nhất mà không giảm số job.
