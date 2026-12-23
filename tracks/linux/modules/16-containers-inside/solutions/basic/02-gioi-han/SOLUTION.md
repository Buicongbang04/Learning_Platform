# Lời giải: ulimit và cgroup: dùng được bao nhiêu

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Nâng tệp | `sudo prlimit --pid PID --nofile=4096:4096` |  |
| Thuộc về | `cat /proc/PID/cgroup` | `systemctl status PID`, `ps -o unit= -p PID` |
| Tự tạo | `mkdir`, `memory.max`, `pids.max`, `cgroup.procs` | Ghi số byte thay cho `200M` |
| CPU | `systemctl set-property TÊN CPUQuota=…%` | Drop-in rồi `daemon-reload` |
| Ai hết RAM | `systemctl show -p Result` | `journalctl -k`, tìm `oom-kill` |

## Chỗ hay sai

- **`sudo echo 200M > memory.max`.** Dấu `>` là của shell bạn. Dùng `echo … | sudo tee`.
- **Quên chữ `M`.** `echo 200 > memory.max` là 200 byte: tiến trình đưa vào có thể chết ngay.
- **Coi mã 137 luôn là hết RAM.** 137 là 128 + 9, tức bị `kill -9`. Ai kill thì phải xem log của kernel.
- **Dùng `ulimit` cho tiến trình đang chạy.** Nó chỉ đổi shell hiện tại và những gì sinh ra từ đó.
