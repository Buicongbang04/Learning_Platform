# Lời giải: Tự dựng một container

Cả container, gom vào một chỗ:

```bash
sudo mount -t overlay overlay -o lowerdir=/srv/goc,upperdir=/srv/lop-ghi,workdir=/srv/lop-tam /srv/chay
sudo unshare -p -f -u -m -n bash -c '
    hostname hop-mot
    mount -t proc proc /srv/chay/proc
    exec chroot /srv/chay sleep 100000' &
```

| Mảnh | Lệnh ở đây | Docker làm |
| --- | --- | --- |
| Hệ thống tệp | `/srv/goc` | Các lớp của image |
| Lớp ghi | `mount -t overlay` | Lớp của container, mất khi `docker rm` |
| Tiến trình, tên máy | `unshare -p -f -u -m`, `/proc` riêng | `docker run --hostname` |
| Mạng | `ip link add … type veth` | Cặp veth cắm vào `docker0` |
| Cổng | `nft … dnat to` | `-p 8080:80` |
| Trần tài nguyên | `memory.max`, `cpu.max` | `--memory`, `--cpus` |

Docker thật dùng `pivot_root` thay cho `chroot` vì `chroot` thoát ra được khi có quyền root, và còn bỏ bớt quyền (capabilities), lọc lời gọi hệ thống (seccomp).

## Chỗ hay sai

- **Quên `-f` khi dùng `unshare -p`.** Chỉ tiến trình **con** mới vào PID namespace mới. Không có `-f` thì lệnh đầu tiên chạy nhờ, và lệnh sau báo "Cannot allocate memory".
- **Quên gắn `/proc`.** `ps` bên trong hỏng, hoặc tệ hơn, thấy mọi tiến trình của máy.
- **Quên bật đầu dây phía container.** Địa chỉ có đủ, `ping` vẫn không thông.
- **Quên `ip_forward`.** Gói tới máy đúng cổng, được đổi địa chỉ, rồi bị bỏ.
