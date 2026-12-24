# Lời giải: Chạy nền và chạy trước

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Chạy nền | `xu-ly &` | Ctrl-Z rồi `bg` |
| Hỏi rồi chạy | trả lời, Ctrl-Z, `bg` | `echo mã \| nhap-lieu &` |
| Một trong ba | `kill %2` | `pkill -f 'tai 2$'` |
| Sống tiếp | `nohup ... > log 2>&1 &` | `disown`, `setsid` |
| Chờ hết | `a & b & c & wait; touch xong.txt` | `xargs -P3` |

## Chỗ hay sai

- **Ctrl-Z rồi quên.** Việc đó đang **đứng yên**, không phải chạy nền. Khi thoát, Bash nhắc "There are stopped jobs".
- **Đóng terminal với việc nền chưa có `nohup`.** Phần lớn sẽ chết theo.
- **`a & b & touch xong`** không chờ ai cả. Thiếu `wait`.
