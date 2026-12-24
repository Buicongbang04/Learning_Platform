# Dịch vụ và gói phần mềm

Web server, database, SSH: những thứ chạy mãi ở phía sau được gọi là **dịch vụ**. Trên hầu hết các bản Linux hiện nay, `systemd` khởi động chúng, trông chừng chúng và giữ log của chúng. Module này dạy cách làm việc với systemd, và cách cài phần mềm bằng `apt`.

Trong module này, phòng tập là một **máy ảo** thật. Chuẩn bị một lần bằng `uv run python -m linuxkit prepare --vm`, rồi mở phòng tự do bằng `uv run python -m linuxkit play --vm` và gõ theo các ví dụ. Dấu … trong kết quả là phần sẽ khác trên máy bạn.

Sau module này bạn làm được:

- Bật, tắt, xem trạng thái dịch vụ, và nói được nó có tự chạy khi khởi động máy không.
- Tìm đúng dòng log giải thích vì sao một dịch vụ chết.
- Viết dịch vụ và lịch chạy định kỳ cho chương trình của mình.
- Cài, ghim, gỡ sạch một gói phần mềm.

## 1. systemd và unit

systemd là tiến trình số 1: kernel khởi động nó đầu tiên, và nó khởi động mọi thứ còn lại. Mỗi thứ nó quản lý là một **unit**, khai báo bằng một tệp văn bản.

| Đuôi | Là |
| --- | --- |
| `.service` | Dịch vụ |
| `.timer` | Lịch chạy một dịch vụ |
| `.socket` | Cổng chờ kết nối rồi mới bật dịch vụ |
| `.mount` | Một điểm gắn đĩa |
| `.target` | Một nhóm unit, như một mốc: "máy đã sẵn sàng phục vụ" |

```mermaid
flowchart LR
    K["Kernel"] --> S["systemd<br/>PID 1"]
    S --> B["basic.target<br/>đĩa, log, thời gian"]
    B --> M["multi-user.target"]
    M --> A["ssh.service"]
    M --> C["cron.service"]
    M --> D["dịch vụ của bạn"]
```

Tệp unit nằm ở hai nơi: `/lib/systemd/system` là của gói phần mềm, `/etc/systemd/system` là của bạn. Trùng tên thì bản ở `/etc` thắng.

```console
$ systemctl is-system-running
running
$ systemctl cat systemd-journald | head -3
# /lib/systemd/system/systemd-journald.service
#  SPDX-License-Identifier: LGPL-2.1-or-later
#
$ systemctl list-units --type=service --state=running --no-legend --plain | awk '{print $1}' | head -4
dbus.service
getty@tty1.service
lab-agent.service
serial-getty@ttyS0.service
```

## 2. Điều khiển dịch vụ

Hai câu hỏi độc lập: dịch vụ **đang** chạy không, và nó có **tự** chạy khi khởi động máy không?

| | Bây giờ | Khi khởi động |
| --- | --- | --- |
| Bật | `start` | `enable` |
| Tắt | `stop` | `disable` |
| Cả hai | `enable --now`, `disable --now` | |
| Hỏi | `is-active` | `is-enabled` |

`mask` mạnh hơn `disable`: không ai bật được nữa, kể cả dịch vụ khác. Nó chỉ dùng được cho unit do gói cài. Unit bạn tự viết trong `/etc/systemd/system` thì `disable` rồi xoá tệp.

```console
$ systemctl is-active ssh; systemctl is-enabled ssh
inactive
disabled
$ sudo systemctl enable --now ssh
Synchronizing state of ssh.service with SysV service script with /lib/systemd/systemd-sysv-install.
Executing: /lib/systemd/systemd-sysv-install enable ssh
Created symlink /etc/systemd/system/sshd.service → /lib/systemd/system/ssh.service.
Created symlink /etc/systemd/system/multi-user.target.wants/ssh.service → /lib/systemd/system/ssh.service.
$ systemctl is-active ssh; systemctl is-enabled ssh
active
enabled
$ sudo systemctl disable --now ssh
Synchronizing state of ssh.service with SysV service script with /lib/systemd/systemd-sysv-install.
Executing: /lib/systemd/systemd-sysv-install disable ssh
Removed "/etc/systemd/system/sshd.service".
Removed "/etc/systemd/system/multi-user.target.wants/ssh.service".
```

| Lệnh | Việc |
| --- | --- |
| `status X` | Trạng thái, PID, vài dòng log cuối |
| `restart X` | Dừng rồi bật lại, có một khoảng không phục vụ |
| `reload X` | Bảo dịch vụ tự đọc lại cấu hình, không dừng |
| `mask X` | Chặn hẳn: không ai bật được |
| `--failed` | Những unit đang hỏng |
| `cat X`, `show X` | Tệp unit; mọi thuộc tính |

`status` và `journalctl` mở kết quả trong `less`. Bấm `q` để thoát, hoặc thêm `--no-pager`.

`reload` khác `daemon-reload`: cái đầu nói với **dịch vụ**, cái sau bảo **systemd** đọc lại tệp unit.

## 3. journalctl: log ở một chỗ

Mọi thứ dịch vụ in ra stdout và stderr đều vào **journal**. Người dùng thường chỉ thấy log của mình; thành viên nhóm `adm` hoặc `systemd-journal` thấy tất cả, còn lại thì cần `sudo`.

| Muốn | Gõ |
| --- | --- |
| Log của một dịch vụ, 30 dòng cuối | `journalctl -u ssh -n 30` |
| Xem trực tiếp | `journalctl -u ssh -f` |
| Từ mức lỗi trở lên | `journalctl -p err` |
| Theo giờ | `--since '10 min ago'`, `--since 14:00 --until 14:30` |
| Lần khởi động này, lần trước | `-b`, `-b -1` |
| Của kernel | `-k` |
| Chỉ nội dung | `-o cat` |

```console
$ logger -p user.err -t thu-nghiem 'lỗi thử'
$ logger -p user.info -t thu-nghiem 'chuyện thường'
$ journalctl -t thu-nghiem -o cat --no-pager
lỗi thử
chuyện thường
$ journalctl -t thu-nghiem -p err -o cat --no-pager
lỗi thử
```

Mức là một trường riêng của mỗi dòng log, từ `emerg` (0) tới `debug` (7). `-p err` không tìm chữ "error" trong nội dung.

Log chỉ sống qua khởi động lại khi có thư mục `/var/log/journal`. Giới hạn dung lượng bằng một tệp trong `/etc/systemd/journald.conf.d/`, ví dụ `gioi-han.conf`:

```ini
[Journal]
SystemMaxUse=200M
```

Thiếu dòng `[Journal]` thì journald bỏ qua mà không báo ra màn hình. Sửa xong: `sudo systemctl restart systemd-journald`.

## 4. Viết unit

```ini
[Unit]
Description=Đếm khách vào quán
After=network.target

[Service]
ExecStart=/opt/dem-khach/chay.py
User=dem
Restart=on-failure
RestartSec=2

[Install]
WantedBy=multi-user.target
```

| Khoá | Nghĩa |
| --- | --- |
| `ExecStart` | Lệnh chạy, đường dẫn đầy đủ. Không phải shell: `>`, `\|`, `&&` không có tác dụng |
| `User` | Chạy dưới user nào. Không ghi là root |
| `Restart=on-failure` | Tự bật lại khi chết bất thường |
| `EnvironmentFile` | Nạp biến môi trường từ tệp |
| `Type=oneshot` | Việc chạy xong rồi thôi, không phải dịch vụ chạy mãi |
| `Requires`, `Wants` | Cần thứ kia; mong có thứ kia |
| `After` | Chỉ là thứ tự, không kéo theo |
| `WantedBy` | `enable` sẽ gắn nó vào mốc nào |

Trình tự mỗi lần sửa: tệp, `sudo systemctl daemon-reload`, `sudo systemctl restart X`, `systemctl status X`.

```console
$ printf '[Service]\nExecStart=/bin/sleep 1000\nNice=7\n[Install]\nWantedBy=multi-user.target\n' | sudo tee /etc/systemd/system/ngu.service > /dev/null
$ sudo systemctl daemon-reload; sudo systemctl enable --now ngu
Created symlink /etc/systemd/system/multi-user.target.wants/ngu.service → /etc/systemd/system/ngu.service.
$ systemctl show -p ActiveState,Nice ngu
Nice=7
ActiveState=active
```

### Tệp bổ sung (drop-in)

Unit do gói cài vào nằm ở `/lib/systemd/system` và bị ghi đè khi nâng cấp. Muốn đổi một khoá, đặt tệp bổ sung vào `/etc/systemd/system/TÊN.service.d/`, chỉ ghi phần cần đổi. `sudo systemctl edit TÊN` tạo tệp đó và tự `daemon-reload`; `systemctl cat TÊN` in cả tệp gốc lẫn tệp bổ sung.

```console
$ sudo mkdir /etc/systemd/system/ngu.service.d
$ printf '[Service]\nNice=12\n' | sudo tee /etc/systemd/system/ngu.service.d/nice.conf > /dev/null
$ sudo systemctl daemon-reload; sudo systemctl restart ngu; systemctl show -p Nice ngu
Nice=12
```

`ExecStart` là khoá cộng dồn: muốn thay thì ghi `ExecStart=` trống trước, rồi mới ghi dòng mới.

### Timer: chạy theo lịch

Một timer là hai tệp cùng tên: `sao-luu.service` nói **làm gì** (`Type=oneshot`), `sao-luu.timer` nói **khi nào**:

```ini
[Unit]
Description=Sao lưu mỗi đêm

[Timer]
OnCalendar=*-*-* 02:30:00
Persistent=true

[Install]
WantedBy=timers.target
```

`Persistent=true` chạy bù nếu máy tắt đúng giờ đó. Bật **timer**, không bật service: `sudo systemctl enable --now sao-luu.timer`. `systemctl list-timers` cho xem lần chạy kế tiếp. Kiểm lịch trước khi dùng:

```console
$ systemd-analyze calendar --iterations=1 '*-*-* 02:30:00' | head -2
Normalized form: *-*-* 02:30:00
    Next elapse: …
```

## 5. apt và gói phần mềm

Một **gói** gồm tệp chương trình, cấu hình mẫu và danh sách những gói nó cần. **Kho** (repository) là nơi chứa gói, khai báo trong `/etc/apt/sources.list` và `/etc/apt/sources.list.d/`.

```mermaid
flowchart LR
    R[("Kho gói")] -->|"apt update<br/>tải danh sách"| L["Danh sách trên máy"]
    L -->|"apt search, show"| N["Bạn chọn gói"]
    N -->|"apt install"| D["dpkg mở gói,<br/>đặt tệp vào chỗ"]
    R -->|"tải .deb"| D
```

Máy ảo không có mạng nên dùng một kho nhỏ nằm sẵn trong máy. Lệnh thì y như thật.

```console
$ apt-cache policy in-nhan | head -3
in-nhan:
  Installed: (none)
  Candidate: 2.0
$ sudo apt-get install -y -qq in-nhan=1.0 > /dev/null 2>&1; in-nhan
in-nhan 1.0
$ apt list --upgradable 2> /dev/null | tail -n +2
in-nhan/unknown 2.0 all [upgradable from: 1.0]
$ dpkg -S /usr/bin/in-nhan
in-nhan: /usr/bin/in-nhan
$ dpkg -L in-nhan | grep conf
/etc/in-nhan.conf
$ sudo apt-get purge -y -qq in-nhan > /dev/null 2>&1; ls /etc/in-nhan.conf
ls: cannot access '/etc/in-nhan.conf': No such file or directory
```

| Muốn | Gõ |
| --- | --- |
| Tải danh sách mới | `sudo apt update` |
| Tìm, xem mô tả | `apt search chữ`, `apt show X` |
| Cài, cài đúng bản | `sudo apt install X`, `X=1.4` |
| Nâng cấp mọi thứ, một gói | `sudo apt upgrade`, `sudo apt install X` |
| Gỡ, gỡ cả cấu hình | `apt remove X`, `apt purge X` |
| Dọn gói không ai cần | `sudo apt autoremove` |
| Giữ nguyên bản | `sudo apt-mark hold X` |
| Tệp này của gói nào, gói này có tệp gì | `dpkg -S tệp`, `dpkg -L X` |

Thêm kho ngoài là trao quyền root cho người giữ kho đó: gói chạy script bằng root khi cài. Chỉ thêm kho bạn tin, và để khoá ký của nó trong `/etc/apt/keyrings` với `signed-by=`.

### Các công cụ khác

| Việc | Debian, Ubuntu | Fedora, RHEL |
| --- | --- | --- |
| Cài | `apt install X` | `dnf install X` |
| Cập nhật tất cả | `apt update && apt upgrade` | `dnf upgrade` |
| Tệp của gói nào | `dpkg -S tệp` | `rpm -qf tệp` |
| Liệt kê tệp của gói | `dpkg -L X` | `rpm -ql X` |
| Gói đã cài | `apt list --installed` | `dnf list --installed` |
| Định dạng gói | `.deb` | `.rpm` |

**Snap** (Ubuntu) và **Flatpak** đóng gói ứng dụng kèm mọi thư viện nó cần, chạy tách khỏi hệ thống. Được: bản mới trên mọi bản Linux. Mất: tốn chỗ hơn, và phần mềm có hai nguồn cập nhật. Snap tự cập nhật theo lịch của nó, điều cần biết trước khi dùng cho máy chủ. Lệnh cơ bản: `snap find`, `snap install`, `snap list`, `snap remove`.

## 6. Khi dịch vụ không lên

```mermaid
flowchart TD
    A["systemctl status X"] --> B{"Thấy gì?"}
    B -->|"203/EXEC"| C["ExecStart: đường dẫn,<br/>quyền chạy"]
    B -->|"217/USER, 200/CHDIR"| D["User, WorkingDirectory<br/>có thật không"]
    B -->|"Dependency failed"| E["Sửa thứ nó cần trước"]
    B -->|"repeated too quickly"| F["Sửa nguyên nhân,<br/>rồi reset-failed"]
    B -->|"mã khác"| G["journalctl -u X -n 30:<br/>chương trình tự nói"]
```

Chương trình chạy được khi bạn gõ tay mà không chạy được dưới systemd thì khác nhau ở bốn thứ: **user**, **thư mục hiện tại**, **biến môi trường** (systemd không đọc `~/.bashrc`) và **PATH**. Thử lại bằng đúng user đó: `sudo -u dem /opt/dem-khach/chay.py`.

## 7. Bảng tra nhanh

| Muốn | Gõ |
| --- | --- |
| Bật ngay và mãi mãi | `sudo systemctl enable --now X` |
| Tắt hẳn | `sudo systemctl disable --now X` |
| Vì sao nó hỏng | `systemctl status X`, `journalctl -u X -n 50` |
| Những gì đang hỏng | `systemctl --failed` |
| Nạp lại cấu hình | `sudo systemctl reload X` |
| Sửa tệp unit xong | `sudo systemctl daemon-reload` |
| Chỉnh dịch vụ của gói | `sudo systemctl edit X` |
| Cấm bật | `sudo systemctl mask X` |
| Xoá bộ đếm lỗi | `sudo systemctl reset-failed X` |
| Log trực tiếp | `journalctl -u X -f` |
| Lỗi từ lúc khởi động máy | `journalctl -b -p err` |
| Lịch của các timer | `systemctl list-timers` |
| Tìm và cài gói | `apt search chữ`, `sudo apt install X` |
| Cài đúng bản và giữ | `sudo apt install X=1.4`, `sudo apt-mark hold X` |
| Gỡ sạch | `sudo apt purge X` |
| Tệp của gói nào | `dpkg -S /đường/dẫn` |

## 8. Tài liệu tham khảo

- [systemd.service](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html), [systemd.timer](https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html), [journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html).
- [Debian Wiki: systemd](https://wiki.debian.org/systemd) và [Debian Reference, chương quản lý gói](https://www.debian.org/doc/manuals/debian-reference/ch02.en.html).
- [Arch Wiki: systemd](https://wiki.archlinux.org/title/Systemd), đọc được cho mọi bản Linux.
- [Snapcraft documentation](https://snapcraft.io/docs).
- Trong phòng tập: `man systemctl`, `man systemd.unit`, `man systemd.exec`, `man apt`.
- Đặt giới hạn và khoá chặt một unit cho production: [DevOps module 01](../../../devops/modules/01-linux-terminal/README.md).
