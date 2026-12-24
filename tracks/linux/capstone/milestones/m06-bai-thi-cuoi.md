# M06: Bài thi cuối

## Mục tiêu

Một máy chủ được bàn giao lại với lời nhắn "mọi thứ vẫn ổn". Có năm chỗ không ổn. Không ai nói cho bạn biết ở đâu.

Bài thi dùng toàn bộ track: dịch vụ, đĩa, quyền, SSH, tường lửa, tên máy, sudo, lịch chạy, và thói quen kiểm tra từng thứ một.

## Việc cần làm

Ở thư mục gốc của repo, gõ:

```bash
uv run python -m linuxkit play m06
```

Chỉ có một việc:

1. **Đọc bản bàn giao** ở `/srv/ban-giao.txt`, gồm mười mục mô tả máy phải như thế nào.
2. **Tìm năm mục đang sai** và sửa, sao cho vẫn đúng sau khi khởi động lại máy.

`check` chỉ nói còn bao nhiêu mục chưa đúng, không nói mục nào. Nó thử thật từng mục nên mất khoảng mười giây.

Gợi ý về cách làm, không phải về đáp án: viết ra mười phép thử, mỗi mục một phép, chạy hết một lượt rồi mới bắt đầu sửa. Sửa xong một chỗ thì thử lại đúng chỗ đó.

Đừng khởi động lại máy ảo: các máy khác trong bài là giả lập và sẽ mất. Bộ chấm tự thử việc khởi động lại.

**Thi lại** thì ra năm chỗ hỏng khác, chọn từ hơn hai mươi kiểu. Gõ `redo` trong phòng, hoặc chạy lại lệnh trên.

## Kết quả nộp

Không phải nộp tệp nào. Kết quả được lưu ở `.linux-lab/results.json`; xem lại bằng `uv run python -m linuxkit stats`.

## Tiêu chí đạt

- [ ] `check` báo đạt, `linuxkit` in "Đạt cả milestone".
- [ ] (Tự đánh giá) Lần thi thứ hai, với năm chỗ hỏng khác, bạn xong trong 30 phút mà không mở lại bài học.
- [ ] (Tự đánh giá) Bạn kể lại được từng chỗ: thấy triệu chứng gì, bằng chứng nào, sửa ở đâu, vì sao không quay lại.
