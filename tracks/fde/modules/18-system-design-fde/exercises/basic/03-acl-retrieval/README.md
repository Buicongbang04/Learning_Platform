---
title: "Truy hồi có phân quyền: lọc trong truy vấn, không lọc sau top-k"
level: basic
services: []
files:
  - path: starter/acl_retrieval.py
    note: Lớp Index cần viết
  - path: tests/test_acl_retrieval.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/18-system-design-fde/exercises/basic/03-acl-retrieval -q
---

## Mục tiêu

Trợ lý RAG của khách ngân hàng tìm trong tài liệu của mọi phòng ban, nhưng mỗi người chỉ được thấy tài liệu của nhóm mình.
Lỗi hay gặp: lấy top-k gần nhất **rồi** lọc theo quyền. Hệ quả hai chiều: người dùng nhận ít kết quả hơn (recall rơi) khi tài
liệu gần nhất thuộc nhóm khác, và nếu bước lọc nằm sau bước sinh câu trả lời thì trích dẫn bị cấm lọt ra. Bài này viết bước
truy hồi lọc quyền **trong** truy vấn.

## Đề bài

Viết lớp `Index(docs)` trong `starter/acl_retrieval.py`, với `search(query, groups, k)`:

- `docs`: list dict `{"id": str, "vector": list[float], "acl": set[str]}`. `id` trùng hay vector toàn 0 thì `ValueError`.
- Một tài liệu được phép khi `acl` và `groups` (nhóm của người hỏi) có **ít nhất một** phần tử chung.
- Điểm là **cosine similarity** giữa `query` và vector tài liệu.
- Trả tối đa `k` cặp `(id, điểm)` trong số tài liệu **được phép**, sắp điểm giảm dần, hoà thì `id` tăng dần. Ít hơn `k` tài
  liệu được phép thì trả hết. `k < 1` hay `query` toàn 0 thì `ValueError`.
- Không bao giờ trả tài liệu không được phép, kể cả khi `groups` rỗng.

## Tiêu chí đạt

`tests/test_acl_retrieval.py`:

- `test_simple_search`, `test_ties_broken_by_id`, `test_invalid_input`.
- `test_recall_when_nearest_are_forbidden`: 250 tài liệu gần nhất thuộc nhóm `board`, người hỏi thuộc `staff`: vẫn đủ 5
  kết quả, đúng 5 tài liệu `staff` gần nhất. `test_single_result_behind_many_forbidden`: 500 tài liệu cấm, `k = 1`.
- `test_no_forbidden_citation`, `test_fewer_allowed_than_k`.
- `test_random_against_reference`: 30 kho ngẫu nhiên × 5 truy vấn (seed cố định), so với lọc rồi xếp hạng vét cạn.
- Với `SOLUTION=1`, `test_filter_after_fetch_controls_are_caught` chạy hai bản sai trong `solutions/`: "top-k rồi lọc" và
  "lấy dư 10 × k rồi lọc", và đòi cả hai trượt test recall (bộ chấm tự kiểm rằng nó bắt được hai lỗi này).

## Gợi ý

### Gợi ý 1

Lọc trước, xếp hạng sau. Với kho lớn, vector database thật làm việc này bằng filter trong truy vấn (metadata filter); ở đây
quét tuyến tính là đủ.

### Gợi ý 2

`heapq.nsmallest(k, ..., key=lambda x: (-điểm, id))` cho đúng thứ tự và luật hoà.
