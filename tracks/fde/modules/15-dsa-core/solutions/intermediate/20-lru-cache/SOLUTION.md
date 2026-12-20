# Lời giải: cache LRU cho kết quả tra cứu ở edge

## Hướng làm

Ghép hai cấu trúc:

- `dict` khoá → node, để tìm O(1);
- danh sách liên kết đôi với hai node canh `head`, `tail`: đầu danh sách là mục vừa dùng, cuối là mục lâu nhất chưa
  dùng. Gỡ một node và chèn vào đầu đều O(1) nhờ con trỏ `prev`/`next`.

`get`: không có thì `None`; có thì gỡ node, chèn lại vào đầu, trả giá trị. `put`: khoá đã có thì cập nhật và đưa lên
đầu (không bỏ mục nào); khoá mới mà đầy thì gỡ `tail.prev` và xoá khỏi `dict` trước, rồi chèn node mới vào đầu.

Lời giải: `solution.py`. Bản ngắn hơn dùng `collections.OrderedDict` với `move_to_end` và `popitem(last=False)`, cũng
O(1); bộ chấm chấp nhận cả hai.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 20/12/2026)

- 1 đơn vị máy ≈ 0,060 s; giới hạn = 10 đơn vị ≈ 0,60 s.
- Lời giải tham chiếu với 200.000 thao tác, `capacity` 100.000: 0,09 s, tức 0,15 × giới hạn.
- `naive.py` (thứ tự giữ trong list, `remove` và `pop(0)` O(capacity)): đo trực tiếp ở đúng input của bài: 19,6 s,
  khoảng 33 × giới hạn.

## Lỗi hay gặp

- `get` không làm mới thứ tự: bỏ nhầm mục vừa đọc.
- `put` ghi đè khoá đã có mà vẫn bỏ một mục khi đầy.
- Bỏ node khỏi danh sách nhưng quên xoá khỏi `dict` (rò bộ nhớ, `get` trả giá trị đã bị bỏ).
