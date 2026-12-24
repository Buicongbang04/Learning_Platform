# Lời giải: Cài và quản lý gói phần mềm

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Cài | `apt install gui-thu` | `apt-get install` |
| Tìm | `apt search 'anh bia'` | `apt-cache search` |
| Ghim bản | `apt install in-nhan=1.4`, `apt-mark hold` | Tệp trong `/etc/apt/preferences.d` |
| Gỡ sạch | `apt purge` | `apt remove` rồi `dpkg -P` |
| Gói nào | `dpkg -S /usr/bin/tree` |  |
| Nâng một gói | `apt install dem-kho` | `--only-upgrade` |

## Chỗ hay sai

- **`apt remove` rồi thắc mắc sao cài lại vẫn bị cấu hình cũ.** Cấu hình còn trong `/etc`. Dùng `purge`.
- **Quên `apt update`.** `apt` làm việc với danh sách đã tải về lần trước, không tự hỏi kho mỗi lần.
- **Dùng `apt` trong script.** Nó cảnh báo "does not have a stable CLI interface". Trong script dùng `apt-get` và `DEBIAN_FRONTEND=noninteractive`.
