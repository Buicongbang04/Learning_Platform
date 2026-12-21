---
title: "Consistent hashing với virtual node"
level: basic
services: []
files:
  - path: starter/consistent_hash.py
    note: Lớp HashRing cần viết
  - path: tests/test_consistent_hash.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/17-system-design-core/exercises/basic/03-consistent-hash -q
---

## Mục tiêu

Cụm cache của sản phẩm ở site khách chia dữ liệu theo tenant ra nhiều node. Khi IT của khách thêm một node lúc nửa đêm,
`hash(key) % n` đổi chủ cho gần như **mọi** khoá và cả cụm lạnh cùng lúc. Bài này viết vòng consistent hashing có virtual
node: thêm hay bớt một node chỉ di chuyển phần khoá cần di chuyển, và tải chia đều.

**Khác bài DE 01 advanced 01** (`consistent-hashing-quorum`): bài đó cho sẵn hàm băm và chấm theo đúng vị trí trên vòng;
bài này để bạn chọn hàm băm và chấm bằng **tính chất** (khoá chỉ chuyển sang node mới, tỉ lệ di chuyển, độ lệch tải, không
phụ thuộc thứ tự thêm node), cộng một lỗi hiện trường mà bài DE không có: vòng phải giống nhau ở mọi tiến trình
(`PYTHONHASHSEED` khác nhau). Đã làm bài DE thì bài này chỉ mất vài phút; phần đáng làm là tự chọn hàm băm và chạy test ba
tiến trình.

## Đề bài

Viết lớp `HashRing(vnodes=200)` trong `starter/consistent_hash.py`:

- `vnodes`: số điểm của mỗi node trên vòng, số nguyên ≥ 1 (không phải `bool`); sai thì `ValueError`.
- `add(node)`: thêm node (chuỗi). Đã có thì `ValueError`.
- `remove(node)`: bỏ node. Không có thì `ValueError`.
- `lookup(key)`: trả node giữ `key` (chuỗi). Vòng rỗng thì `LookupError`.
- Hàm băm do bạn chọn nhưng phải **ổn định giữa các tiến trình**: `hash()` có sẵn của Python đổi theo `PYTHONHASHSEED`,
  nên hai tiến trình (hai pod) sẽ thấy hai vòng khác nhau. Dùng `hashlib`.

Bộ chấm kiểm **tính chất**, không kiểm một cách băm cụ thể:

1. Thêm một node vào 10 node: mọi khoá đổi chủ đều sang node mới, và tỉ lệ khoá đổi chủ ≤ 1/11 + 5%.
2. Bỏ một node trong 10: chỉ khoá của node đó đổi chủ, tỉ lệ ≤ 1/10 + 5%.
3. Với 10 node và `vnodes = 200`, trên 20.000 khoá, node nặng nhất giữ ≤ 1,3 lần trung bình.
4. Kết quả không phụ thuộc thứ tự thêm node, và giống nhau ở ba tiến trình có `PYTHONHASHSEED` khác nhau.

## Tiêu chí đạt

`tests/test_consistent_hash.py`:

- `test_empty_ring_and_bad_calls`, `test_single_node_owns_everything`.
- `test_adding_node_moves_only_to_new_node`, `test_removing_node_moves_only_its_keys`: tính chất 1 và 2.
- `test_balanced_load`: tính chất 3.
- `test_order_independent`, `test_stable_across_processes`: tính chất 4 (test chạy `python -c` ba lần).

## Gợi ý

### Gợi ý 1

Giữ list đã sắp các cặp `(điểm băm, node)`; `lookup` tìm điểm đầu tiên ≥ băm của khoá bằng `bisect`, quay vòng về đầu
nếu vượt cuối.

### Gợi ý 2

Thứ tự thêm node không được ảnh hưởng: hai điểm trùng băm thì phá hoà bằng một thứ cố định (tên node), không bằng thứ tự
thêm.
