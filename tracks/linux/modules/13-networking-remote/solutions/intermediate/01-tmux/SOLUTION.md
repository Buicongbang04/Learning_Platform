# Lời giải: tmux: việc sống tiếp khi bạn rời đi

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Rời đi | `tmux new -s TÊN`, chạy lệnh, Ctrl-B d | `tmux new -d -s TÊN LỆNH` |
| Vào lại | `tmux attach -t TÊN` | `tmux send-keys -t TÊN CHỮ Enter` |
| Cửa sổ | Ctrl-B c, Ctrl-B , | `tmux new-window -t PHIÊN -n TÊN LỆNH` |
| Khung | Ctrl-B % | `tmux split-window -h` |
| Dọn phiên | `tmux list-panes -a`, `tmux kill-session -t =TÊN` | Vào từng phiên rồi gõ `exit` |
| Cấu hình | `~/.tmux.conf` | `~/.config/tmux/tmux.conf` |

Các phím hay dùng nhất, sau Ctrl-B:

| Phím | Làm |
| --- | --- |
| `d` | Tách ra, mọi thứ chạy tiếp |
| `c`, `,`, `0`–`9`, `n`, `p` | Cửa sổ mới, đổi tên, chuyển tới số, kế tiếp, trước đó |
| `%`, `"`, mũi tên, `z` | Chia trái phải, chia trên dưới, sang khung khác, phóng to |
| `[` | Cuộn lại, `q` để thoát |
| `?` | Danh sách mọi phím |

## Chỗ hay sai

- **Gõ `exit` để rời đi.** Đó là đóng shell: hết shell cuối cùng thì phiên biến mất cùng việc đang chạy. Tách ra bằng Ctrl-B d.
- **Mở tmux ở máy mình rồi ssh.** Mất mạng thì việc ở máy xa vẫn chết. tmux phải chạy **trên máy xa**.
- **Quên đang ở trong tmux và mở tmux nữa.** Nó từ chối: `sessions should be nested with care`.
- **Đóng cả server (`kill-server`) để dọn.** Mọi phiên mất, kể cả việc đang chạy của bạn.
