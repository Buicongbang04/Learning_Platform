# Lời giải: Máy chạy chậm, tìm thủ phạm

Cách nghĩ chung: **triệu chứng → tài nguyên → tiến trình → hành động nhỏ nhất**.

| Triệu chứng | Hỏi về | Lệnh |
| --- | --- | --- |
| Máy nóng, chậm | CPU | `ps -C xu-ly -o pid,%cpu --sort=-%cpu`, `top` |
| Tệp phình | Ai đang mở tệp | `fuser tệp`, `lsof tệp` |
| Address already in use | Ai giữ cổng | `lsof -nP -i :8080` |
| Dừng rồi sống lại | Ai là cha | `ps -o ppid= -C thu-thap` |
| Chạy mãi không xong | Nó mở tệp nào, chờ gì | `ls -l /proc/PID/fd`, rồi đọc log |

```bash
kill $(ps -C xu-ly -o pid= --sort=-%cpu | head -1)

cd nhat-ky && ls -l; sleep 2; ls -l
kill $(fuser app.log 2> /dev/null)

kill $(lsof -t -i :8080); web &

kill $(ps -o ppid= -C thu-thap); pkill -x thu-thap

cat ~/.tong-ket/khoa; ps -p $(cat ~/.tong-ket/khoa) || rm ~/.tong-ket/khoa
```

Cách khác cũng đạt: `top -bn2` để lấy số CPU tức thời; `lsof -t` thay cho `fuser`; dừng cả cha lẫn con trong một lệnh.

## Chỗ hay sai

- **Dừng tất cả cho chắc.** Năm tiến trình kia đang phục vụ người dùng.
- **Dừng con trước, cha sau.** Cha kịp tạo con mới. Dừng cha trước.
- **Xoá tệp log đang được ghi.** Dung lượng không được trả lại, và log về sau mất luôn. Cần làm rỗng thì `: > tệp` hoặc `truncate -s 0`.
- **Xoá khoá mà không kiểm PID.** Nếu người giữ còn sống, dữ liệu có thể hỏng.
