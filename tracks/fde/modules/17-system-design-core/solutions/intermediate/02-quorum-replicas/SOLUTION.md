# Lời giải: mô phỏng quorum N/R/W

## Hướng làm

Mỗi replica một dict `key → (phiên bản, value)`, tập replica hỏng, bộ đếm phiên bản. `_live(size, order)` kiểm tham số và
trả tối đa `size` replica sống đầu tiên theo `order`. `write` tăng bộ đếm, ghi vào các replica đó, trả đủ hay chưa. `read`
đòi đủ `r` replica, trả giá trị của bộ `(phiên bản, value)` lớn nhất.

Lời giải: `quorum.py`.

## Vì sao R + W > N đủ

Tập ghi `W` và tập đọc `R` đều là tập con của `n` replica; nếu `|W| + |R| > n` thì chúng giao nhau (nguyên lý chuồng
bồ câu). Replica chung có phiên bản của lần ghi thành công gần nhất (hoặc mới hơn), nên giá trị lớn nhất mà lần đọc thấy
không cũ hơn. Replica hỏng chỉ làm thiếu quorum (ghi trả `False`, đọc raise), không làm đọc sai.

Ba giới hạn của mô phỏng so với hệ thống thật:

- Phiên bản ở đây là bộ đếm chung hoàn hảo. Hệ thống thật dùng đồng hồ (lệch giữa site) hay vector clock; hai lần ghi
  đồng thời có thể cần giải xung đột.
- Ghi thiếu quorum để lại dữ liệu "nửa vời" mà lần đọc sau có thể thấy: đọc không cũ hơn lần ghi **thành công**, nhưng có
  thể thấy một lần ghi mà client tưởng đã thất bại.
- Sloppy quorum và hinted handoff (ghi tạm vào replica ngoài danh sách) phá đảm bảo giao nhau ở trên.

PACELC: khi có phân vùng (P), chọn giữa sẵn sàng (A) và nhất quán (C); khi không (E), chọn giữa độ trễ (L) và nhất quán.
`R + W > N` là trả độ trễ (đọc chờ nhiều replica) lấy nhất quán.

## Lỗi hay gặp

- Chỉ tăng phiên bản khi ghi thành công: hai lần ghi có thể cùng phiên bản.
- Ghi vào **mọi** replica sống thay vì tối đa `w`: test luôn qua tính chất đọc mới nhất nhưng sai luật, và che mất bài học
  R + W ≤ N.
- Đọc từ replica hỏng.
