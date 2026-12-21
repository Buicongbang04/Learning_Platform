---
title: "Cache LRU cho kết quả tra cứu ở edge"
level: intermediate
services: []
files:
  - path: starter/solution.py
    note: Lớp LRUCache cần viết
  - path: tests/test_lru_cache.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/15-dsa-core/exercises/intermediate/20-lru-cache -q
complexity: "O(1) mỗi thao tác"
perf:
  - func: LRUCache
    n: 200000
    units: 10
    complexity: "O(1) mỗi thao tác"
---

## Mục tiêu

Gateway đặt ở site khách gọi về API tra cứu của công ty qua đường truyền chậm. Bạn đặt một cache trong bộ nhớ có giới
hạn số mục: đầy thì bỏ mục **lâu nhất chưa được dùng**. Đây là câu phỏng vấn kinh điển vì nó ép bạn ghép hai cấu trúc
(bảng băm + danh sách liên kết đôi) để mọi thao tác O(1).

## Đề bài

Viết lớp `LRUCache` trong `starter/solution.py`:

- `LRUCache(capacity)`: `capacity` là số nguyên ≥ 1, không thì raise `ValueError`.
- `get(key)`: trả giá trị của `key` và đánh dấu `key` vừa được dùng; không có thì trả `None` (không đổi gì).
- `put(key, value)`: ghi giá trị và đánh dấu `key` vừa được dùng. Nếu `key` chưa có và cache đã đủ `capacity` mục thì bỏ
  mục lâu nhất chưa được dùng **trước** khi thêm. Ghi đè `key` đã có không bỏ mục nào.
- Khoá là chuỗi hoặc số nguyên; giá trị bất kỳ (khác `None`).
- Được dùng `dict` và lớp tự viết; `collections.OrderedDict` cũng được chấp nhận nhưng phỏng vấn thường hỏi bản tự
  dựng, nên hãy thử tự dựng trước.

Ví dụ với `capacity = 2`: `put("a", 1)`, `put("b", 2)`, `get("a")` → `1`, `put("c", 3)` (bỏ `"b"`), `get("b")` →
`None`, `get("c")` → `3`.

## Tiêu chí đạt

`tests/test_lru_cache.py` chạy chuỗi thao tác và so các kết quả `get`:

- `test_cases`: 7 kịch bản có biên (`capacity = 1`, ghi đè không bỏ mục, `get` làm mới thứ tự, `get` khoá chưa có, khoá
  Unicode, xen kẽ khoá số và chuỗi).
- `test_invalid_capacity`: `capacity` 0 và -1 đều `ValueError`.
- `test_random_against_brute_force`: 200 chuỗi thao tác ngẫu nhiên (seed cố định) so với mô hình tham chiếu.
- `test_perf`: n = 200.000 thao tác (`capacity` 100.000) xong trong 10 đơn vị máy, cần O(1) mỗi thao tác.
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem
  mục 1 của README module. Test chạy lớp của bạn trong tiến trình con và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

`dict` cho biết khoá ở đâu trong O(1); danh sách liên kết đôi cho phép gỡ một node và chèn vào đầu trong O(1).

### Gợi ý 2

Hai node canh (sentinel) ở đầu và cuối danh sách giúp bỏ hết các trường hợp "danh sách rỗng" khi gỡ và chèn.
