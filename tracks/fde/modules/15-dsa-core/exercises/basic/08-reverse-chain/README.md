---
title: "Đảo chuỗi bước triển khai để rollback"
level: basic
services: []
files:
  - path: starter/solution.py
    note: Hàm reverse_chain cần viết
  - path: tests/test_reverse_chain.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/15-dsa-core/exercises/basic/08-reverse-chain -q
complexity: "O(n)"
perf:
  - func: reverse_chain
    n: 500000
    units: 8
    complexity: "O(n)"
---

## Mục tiêu

Installer ghi các bước đã làm thành một danh sách liên kết: mỗi bước trỏ tới bước kế tiếp. Khi cài hỏng giữa chừng, bạn
cần chạy rollback theo thứ tự **ngược lại**. Đây là bài đảo linked list, với hai ràng buộc thật: đảo tại chỗ (máy khách
ít RAM) và không đệ quy (chuỗi có thể dài hàng trăm nghìn bước).

## Đề bài

Viết `reverse_chain(head)` trong `starter/solution.py`:

- Mỗi node có đúng hai thuộc tính `value` và `next` (`next` là node kế tiếp hoặc `None`). Bộ chấm tự dựng node bằng lớp
  của nó; hàm của bạn chỉ đọc và gán `value`, `next`. `head` là node đầu hoặc `None` (chuỗi rỗng).
- Trả node đầu của chuỗi đã đảo (`None` nếu rỗng).
- **Đảo tại chỗ:** dùng lại đúng các node đã có, không tạo node mới, không đổi `value`.
- Chuỗi dài tới 500.000 node: **không dùng đệ quy**. Bộ chấm đặt giới hạn đệ quy về 1.000 tầng (mặc định của Python)
  trong tiến trình con ngay trước khi gọi hàm rồi khoá `sys.setrecursionlimit` (gọi nó trong hàm là lỗi), nên tăng giới
  hạn lúc import hay trong hàm đều không giúp gì.

Ví dụ: `1 → 2 → 3` thành `3 → 2 → 1`, và node chứa `3` chính là node cũ chứa `3`.

## Tiêu chí đạt

`tests/test_reverse_chain.py`:

- `test_cases`: 5 ca có biên (rỗng, một node, hai node, giá trị trùng, giá trị là chuỗi Unicode); kiểm thứ tự giá trị
  **và** việc dùng lại đúng các node cũ.
- `test_random_against_brute_force`: 200 chuỗi ngẫu nhiên (seed cố định), độ dài tới 3.000 (đệ quy sẽ hỏng ở đây).
- `test_perf`: `reverse_chain` ở n = 500.000 node xong trong 8 đơn vị máy, cần O(n).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem
  mục 1 của README module. Test chạy hàm trong tiến trình con và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Ba biến: node trước, node hiện tại, node kế tiếp. Lưu `next` trước khi ghi đè nó.

### Gợi ý 2

Vẽ ba node trên giấy và chạy tay từng phép gán; lỗi hay gặp là mất phần còn lại của chuỗi.
