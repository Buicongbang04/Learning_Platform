---
title: "Sequencing: thứ tự việc theo phụ thuộc, rủi ro rồi giá trị"
level: basic
services: []
files:
  - path: starter/sequence.py
    note: Hàm sequence là TODO; kiểm trường và hai lớp lỗi đã có
  - path: tests/test_sequence.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/12-scoping-sequencing/exercises/basic/02-sequence -q
---

## Mục tiêu

Pilot ở chỗ khách có vài tuần. Việc nào có thể giết cả dự án (SSO với hệ thống danh tính của khách, quyền đọc dữ liệu,
máy chủ chưa có GPU) phải làm **đầu tiên**, khi còn thời gian đổi hướng. Việc đẹp nhưng an toàn để sau. Bài này viết luật
sắp xếp đó thành mã: một thứ tự thoả mọi phụ thuộc, ưu tiên rủi ro cao rồi giá trị cao, và báo đúng chu trình khi kế
hoạch tự mâu thuẫn ("SSO chờ nghiệm thu, nghiệm thu chờ SSO").

## Đề bài

Viết `sequence(items) -> list[str]` trong `starter/sequence.py` (Python 3.12, chỉ thư viện chuẩn).

**Đầu vào:** danh sách việc, mỗi việc là mapping:

| Trường | Kiểu | Ý nghĩa |
| --- | --- | --- |
| `id` | chuỗi không rỗng, duy nhất | Tên việc |
| `risk` | số nguyên 1–5 (không phải bool) | 5 là việc mà nếu hỏng thì pilot dừng hoặc phải đổi kiến trúc |
| `value` | số nguyên 1–5 (không phải bool) | 5 là việc khách thấy giá trị rõ nhất |
| `deps` | danh sách id, có thể thiếu hoặc rỗng; một id lặp lại coi như một | Việc phải xong trước việc này |

`check(items)` (đã viết sẵn) kiểm các trường trên, sai thì `ValueError`; phụ thuộc trỏ tới id không có thì
`UnknownDependencyError(item, dep)` (lớp con của `ValueError`, thông báo nêu cả hai tên). Lỗi phụ thuộc lạ được báo trước
lỗi chu trình.

**Luật sắp xếp** (xác định hoàn toàn, không phụ thuộc thứ tự đầu vào):

1. Một việc **sẵn sàng** khi mọi phụ thuộc của nó đã có trong kết quả.
2. Lặp: trong các việc sẵn sàng chưa xếp, chọn việc có `risk` **lớn nhất**; hoà thì `value` **lớn nhất**; vẫn hoà thì
   `id` **nhỏ nhất** theo so sánh chuỗi của Python (`"B3" < "b10" < "b2"`). Thêm nó vào cuối kết quả.
3. Hết việc sẵn sàng mà vẫn còn việc chưa xếp thì kế hoạch có chu trình: raise `CycleError(cycle)`.

Luật này tham lam: nó không kéo một việc rủi ro thấp lên sớm chỉ vì việc đó mở khoá một việc rủi ro cao. Muốn vậy, người
lập kế hoạch nâng `risk` của việc mở khoá, và lý do được ghi lại.

**`CycleError`** (đã viết sẵn) nhận `cycle`: danh sách id không lặp, trong đó `cycle[i]` phụ thuộc `cycle[i+1]`, phần tử
cuối phụ thuộc phần tử đầu; việc tự phụ thuộc là chu trình một phần tử. Có nhiều chu trình thì nêu một chu trình bất kỳ.
Thông báo lỗi chứa mọi id của chu trình. Chỉ nêu các việc **trên** chu trình, không nêu việc chỉ đứng chờ sau nó.

`sequence` không được sửa danh sách đầu vào.

## Tiêu chí đạt

`tests/test_sequence.py`, chỉ chấm xác định:

- `test_sequence_cases` (12 ca có thứ tự đúng ghi sẵn): không phụ thuộc, phụ thuộc ép thứ tự, hoà `risk`, hoà cả hai,
  chuỗi, kim cương, việc chặn rủi ro cao, việc mở khoá giữa chừng, so sánh chuỗi id, một việc, phụ thuộc lặp, backlog pilot ngân hàng.
- `test_properties_on_random_backlogs` (15 backlog sinh ngẫu nhiên): mỗi việc đúng một lần, mọi phụ thuộc đứng trước,
  mỗi bước chọn đúng việc theo luật, đổi thứ tự đầu vào không đổi kết quả.
- `test_input_not_modified`.
- `test_cycle_named` (4 đồ thị, gồm tự phụ thuộc và hai chu trình tách rời): đúng lớp lỗi, `cycle` là chu trình có thật,
  thông báo nêu đủ tên.
- `test_unknown_dependency_named`, `test_invalid_input_rejected` (8 dạng đầu vào sai).

## Gợi ý

### Gợi ý 1

Thuật toán Kahn: đếm số phụ thuộc còn chờ của mỗi việc; việc có số đếm 0 vào một hàng đợi ưu tiên. Khoá ưu tiên
`(-risk, -value, id)` với `heapq` cho đúng luật hoà.

### Gợi ý 2

Khi Kahn dừng sớm, mọi việc còn lại đều có ít nhất một phụ thuộc cũng còn lại. Bắt đầu từ một việc bất kỳ trong số đó,
cứ đi theo một phụ thuộc còn lại, chắc chắn sẽ quay về một việc đã đi qua. Đoạn từ lần gặp đầu tới đó là chu trình.
