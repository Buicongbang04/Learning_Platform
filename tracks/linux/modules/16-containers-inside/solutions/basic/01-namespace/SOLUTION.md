# Lời giải: Namespace: mỗi tiến trình thấy một máy khác

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Chung mạng | `sudo readlink /proc/PID/ns/net` | `sudo lsns -t net` |
| Bên trong | `sudo nsenter -t PID -u -n …` | `sudo ip netns exec hop …` khi namespace có tên |
| Hai PID | Dòng `NSpid` trong `/proc/PID/status` |  |
| Tệp bên trong | `sudo cat /proc/PID/root/…` | `sudo nsenter -t PID -m cat …` |
| Tên riêng | `sudo unshare -u bash -c 'hostname …; exec sleep …' &` | Cùng lệnh đó qua `systemd-run` |

## Chỗ hay sai

- **Quên `sudo` khi đọc `/proc/PID/ns`.** Tiến trình của user khác thì bạn không được xem, `readlink` in ra chuỗi trống. Hai chuỗi trống bằng nhau làm bạn tưởng cùng namespace.
- **Gõ `hostname TÊN` ngoài `unshare`.** Tên của cả máy đổi theo.
- **Nghĩ namespace giới hạn được tài nguyên.** Namespace chỉ quyết định tiến trình **thấy** gì. Dùng được bao nhiêu là việc của cgroup, ở bộ sau.
