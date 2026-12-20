---
title: "Kiểm chỉ mục phiên bản có đúng là cây tìm kiếm"
level: basic
services: []
files:
  - path: starter/solution.py
    note: Hàm is_valid_bst cần viết
  - path: tests/test_check_bst.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/16-dsa-advanced/exercises/basic/02-check-bst -q
complexity: "O(n)"
perf:
  - func: is_valid_bst
    n: 200000
    units: 10
    complexity: "O(n)"
---

## Mục tiêu

Agent của sản phẩm giữ chỉ mục bản vá đã cài ở site khách trong một cây tìm kiếm nhị phân tự viết, lưu xuống đĩa. Sau một
lần mất điện giữa lúc ghi, bạn cần biết tệp chỉ mục còn đúng là cây tìm kiếm không trước khi agent dùng nó. Bài này là kiểm
BST đúng cách: mỗi node phải nằm trong **khoảng** do mọi tổ tiên đặt ra, không chỉ so với cha.

## Đề bài

Viết `is_valid_bst(root)` trong `starter/solution.py`:

- Mỗi node có `key` (số nguyên), `left`, `right` (node con hoặc `None`). `root` là node gốc hoặc `None`.
- Trả `True` khi với mọi node, **mọi** khoá trong cây con trái nhỏ hơn hẳn `key` và **mọi** khoá trong cây con phải lớn
  hơn hẳn `key` (không cho khoá trùng). Cây rỗng hợp lệ.
- Cây có thể lệch hẳn về một phía, sâu 100.000 tầng: **không đệ quy** (bộ chấm đặt giới hạn đệ quy 1.000 tầng trong tiến
  trình con trước khi gọi hàm).

Ví dụ: gốc `10`, con trái `5`, con phải của `5` là `12`: **không** hợp lệ, vì `12` nằm trong cây con trái của `10`.

## Tiêu chí đạt

`tests/test_check_bst.py`:

- `test_cases`: 8 ca (rỗng, một node, cây hợp lệ, khoá trùng hai phía, cháu vi phạm tổ tiên, số âm, cây lệch sâu 3.000
  tầng).
- `test_random_against_brute_force`: 300 cây ngẫu nhiên (seed cố định, phần lớn bị sửa một khoá) so với lời giải tham chiếu.
- `test_perf`: `is_valid_bst` ở n = 200.000 node (lệch, sâu 100.000 tầng) xong trong 10 đơn vị máy, cần O(n). Test này
  chặn lời giải gom mọi khoá của cây con cho từng node (O(n²) trên cây lệch).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem mục
  1 của README module 15. Test chạy hàm trong tiến trình con và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Đẩy vào stack bộ ba `(node, cận dưới, cận trên)`. Con trái kế thừa cận dưới của cha và nhận `key` của cha làm cận trên.

### Gợi ý 2

Cách khác: duyệt trung tự (in-order) bằng vòng lặp; dãy khoá phải tăng hẳn.
