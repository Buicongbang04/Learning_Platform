---
title: "Mô phỏng quorum N/R/W với replica hỏng"
level: intermediate
services: []
files:
  - path: starter/quorum.py
    note: Lớp Cluster cần viết
  - path: tests/test_quorum_replicas.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/17-system-design-core/exercises/intermediate/02-quorum-replicas -q
---

## Mục tiêu

Khách hỏi: "chúng tôi có 3 site, mỗi site một bản sao cấu hình; nếu một site mất mạng thì đọc ở site khác có thấy bản
mới nhất không?". Câu trả lời nằm ở quorum. Bài này viết mô phỏng nhỏ theo luật Dynamo-style rồi để bộ chấm kiểm tính chất:
R + W > N thì đọc luôn thấy lần ghi thành công gần nhất, R + W ≤ N thì có thể đọc cũ.

**Khác bài DE 01 advanced 01** (`consistent-hashing-quorum`): bài đó có read repair và chọn replica theo vòng; bài này
không có read repair, cho người gọi chọn thứ tự replica, và tập trung vào chuyện xảy ra ở site khách khi replica hỏng: ghi
thiếu quorum vẫn để lại dữ liệu, replica sống lại giữ dữ liệu cũ, và bộ chấm kiểm **tính chất** R + W > N trên chuỗi thao tác
có hỏng hóc ngẫu nhiên.

## Đề bài

Viết lớp `Cluster(n)` trong `starter/quorum.py` (replica đánh số `0 … n-1`, `n` nguyên ≥ 1):

- `fail(i)`, `recover(i)`: replica `i` ngừng/hoạt động lại. Replica hoạt động lại **giữ nguyên dữ liệu cũ** (không tự đồng
  bộ).
- `write(key, value, w, order)`: cụm có một bộ đếm phiên bản chung, **tăng 1 ở mỗi lần gọi `write`**. Đi theo `order`
  (list replica không lặp, thứ tự liên hệ), bỏ qua replica đang hỏng, ghi `(phiên bản, value)` vào **tối đa `w`** replica
  sống đầu tiên. Trả `True` nếu ghi đủ `w`, ngược lại `False` (replica đã nhận vẫn giữ dữ liệu, không rollback).
- `read(key, r, order)`: lấy `r` replica sống đầu tiên theo `order`; ít hơn `r` thì raise `QuorumError` (có sẵn, lớp con
  của `RuntimeError`). Trả `value` có phiên bản lớn nhất trong các replica đó, hoặc `None` nếu không replica nào có `key`.
  Không có read repair.
- `n`, `w`, `r`, chỉ số replica phải là `int` (không phải `bool`) trong phạm vi (`1 ≤ w, r ≤ n`), `order` không có chỉ số
  lặp hay ngoài phạm vi; sai thì `ValueError`.

## Tiêu chí đạt

`tests/test_quorum_replicas.py`:

- 6 ca có tên: ghi đọc cơ bản, đọc cũ khi quorum không giao nhau, replica hỏng bị bỏ qua, ghi thiếu quorum vẫn để lại dữ
  liệu, đọc thiếu quorum là lỗi, phiên bản mới thắng; `test_invalid_arguments` (7 dạng).
- `test_random_operations_match_rules`: 40 chuỗi thao tác ngẫu nhiên (seed cố định), mọi kết quả khớp đúng luật trên.
- `test_overlapping_quorums_read_latest`: 40 chuỗi với `R = N − W + 1`, replica hỏng và sống lại ngẫu nhiên: mọi lần đọc
  thành công trả bản ghi không cũ hơn lần ghi **thành công** gần nhất.

## Gợi ý

### Gợi ý 1

Mỗi replica một dict `key → (phiên bản, value)`. So bộ hai phần tử cho thẳng phiên bản lớn nhất.

### Gợi ý 2

Trước khi viết code, tự chứng minh: tập `w` replica của một lần ghi và tập `r` replica của một lần đọc, cả hai lấy trong
`n` replica, giao nhau khi nào?
