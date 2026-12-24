# Khám máy chủ và tìm lỗi

Mười bốn module trước dạy từng công cụ. Module này dạy dùng chúng khi không ai nói cho bạn biết phải nhìn vào đâu: một máy lạ, một trang web hỏng, một dịch vụ chậm không rõ lý do.

Mở phòng tự do bằng `uv run python -m linuxkit play --vm`. Dấu … trong kết quả là phần sẽ khác trên máy bạn.

Sau module này bạn làm được:

- Nắm được tình trạng một máy lạ trong năm phút.
- Đọc nhật ký đăng nhập và biết khi nào phải lo.
- Phân biệt thiếu CPU, thiếu RAM, đĩa bận và bị giới hạn.
- Lần từ triệu chứng về nguyên nhân gốc, và sửa để nó không quay lại.

## 1. Năm phút đầu trên một máy lạ

Chỉ xem, chưa sửa. Mười lệnh này trả lời gần hết những câu hỏi đầu tiên:

| Câu hỏi | Lệnh |
| --- | --- |
| Máy sống bao lâu, load bao nhiêu, ai đang ở trong | `w` |
| Mấy CPU | `nproc` |
| RAM còn bao nhiêu, có dùng swap không | `free -m` |
| Ổ nào sắp đầy, hết inode không | `df -h`, `df -i` |
| Dịch vụ nào hỏng | `systemctl --failed` |
| Cái gì đang nghe mạng | `sudo ss -tlnp` |
| Tiến trình nào nặng nhất | `ps aux --sort=-%cpu \| head`, `--sort=-%mem` |
| Lỗi gần đây | `journalctl -p err -b --no-pager \| tail` |
| Kernel có kêu gì không | `sudo dmesg -T \| tail` |
| Vừa có gì thay đổi | `last reboot`, `/var/log/dpkg.log`, `/var/log/apt/history.log` |

```console
$ uptime
 … up … min,  1 user,  load average: …
$ nproc
2
$ free -m
               total        used        free      shared  buff/cache   available
Mem:             …
Swap:              0           0           0
$ systemctl --failed --no-legend | wc -l
0
```

**Load** là số tiến trình đang chạy hoặc đang chờ được chạy, tính trung bình trong 1, 5 và 15 phút. Trên Linux nó tính cả tiến trình đang chờ đĩa. So với số CPU: load 4 trên máy 8 CPU là thảnh thơi, trên máy 2 CPU là quá tải. Ba số tăng dần từ trái sang phải nghĩa là đang đỡ hơn trước.

**RAM.** Kernel dùng RAM trống làm bộ nhớ đệm cho đĩa và trả lại ngay khi cần. Vì vậy cột `free` thấp là bình thường. Cột `available` mới là chỗ còn dùng được.

**Khởi động lại.** `last -x` cho thấy cả lần tắt máy. Nó in lần mới nhất ở trên, nên một dòng `reboot` mà ngay bên dưới không phải `shutdown` là máy sập hoặc mất điện.

**Chương trình lạ.** Tên trong `ps` do chương trình tự đặt. Hỏi kernel:

```console
$ sudo readlink /proc/1/exe
/usr/lib/systemd/systemd
$ sudo ls -l /proc/1/cwd | cut -d' ' -f9-
/proc/1/cwd -> /
```

## 2. Nhật ký đăng nhập

| Nguồn | Có gì |
| --- | --- |
| `journalctl -u ssh`, `-t sudo` | Đăng nhập SSH, lệnh `sudo`. Debian 12 trở đi |
| `/var/log/auth.log` | Cùng nội dung, trên máy có rsyslog: Ubuntu, Debian cũ |
| `/var/log/secure` | Như trên, ở RHEL, Fedora |
| `last`, `sudo lastb` | Đăng nhập thành công, thất bại |

Những dòng cần biết mặt:

```text
Failed password for root from 185.4.3.2 port 50122 ssh2
Failed password for invalid user admin from 185.4.3.2 port 50130 ssh2
Accepted publickey for lan from 10.0.0.21 port 40512 ssh2: ED25519 SHA256:…
sudo:      lan : TTY=pts/0 ; PWD=/home/lan ; USER=root ; COMMAND=/usr/bin/systemctl restart web
```

```mermaid
flowchart TD
    A["Nhiều Failed password"] --> B{"Địa chỉ đó có<br/>Accepted không?"}
    B -->|không| C["Chuyện hằng ngày.<br/>Tắt mật khẩu, chỉ dùng khoá"]
    B -->|có| D{"Chủ tài khoản<br/>có nhận không?"}
    D -->|có| E["Gõ nhầm"]
    D -->|không| F["Coi như mất máy:<br/>cô lập, giữ log, báo người phụ trách"]
```

Khi nghi máy bị chiếm: đừng tắt máy, đừng dọn, đừng khởi động lại. Ngắt mạng, chép log ra nơi khác, rồi mới xem tiếp. Người đã có quyền root sửa được log trên máy, nên log gửi đi nơi khác mới đáng tin. Máy đã bị chiếm thì dựng lại từ đầu, không vá.

## 3. Máy chậm vì thiếu thứ gì?

Có bốn tài nguyên. Với mỗi thứ, hỏi ba câu: đang dùng bao nhiêu, có ai phải xếp hàng không, có lỗi không.

| Tài nguyên | Đang dùng | Xếp hàng | Lỗi |
| --- | --- | --- | --- |
| CPU | `top`, `pidstat 1` | Load lớn hơn số CPU, cột `r` của `vmstat 1` | |
| RAM | `free -m` | `si`, `so` của `vmstat 1` khác 0 liên tục | `journalctl -k \| grep -i oom` |
| Đĩa | `iostat -x 1`, `sudo pidstat -d 1` | `%util` gần 100, `await` cao, cột `wa` | `sudo dmesg \| grep -i 'i/o error'` |
| Mạng | `sar -n DEV 1` | `ss -tn`, cột Recv-Q, Send-Q | `ip -s link` |

```console
$ vmstat | sed -n 2p
 r  b   swpd   free   buff  cache   si   so    bi    bo   in   cs us sy id wa st
$ cat /proc/pressure/memory | cut -d' ' -f1,2
some avg10=0.00
full avg10=0.00
```

`/proc/pressure/` nói phần trăm thời gian có tiến trình phải chờ CPU, RAM hay đĩa. Số này dễ đọc hơn load.

**Bị giết không lời trăn trối.** Hết RAM thì kernel chọn một tiến trình và giết bằng tín hiệu 9 (OOM killer). Chương trình không kịp ghi gì. Lời giải thích nằm ở `journalctl -k` và ở dòng `Result: oom-kill` của `systemctl status`.

**Bị giới hạn chứ không phải thiếu.** Dịch vụ của systemd và container đều có thể bị đặt mức trần, khi đó máy rảnh mà dịch vụ vẫn chậm hoặc chết:

| Trần | Triệu chứng | Xem ở |
| --- | --- | --- |
| `MemoryMax` | Bị giết dù máy còn RAM | `systemctl show -p MemoryMax X` |
| `CPUQuota` | Chậm đều, `%CPU` thấp | `nr_throttled` trong `/sys/fs/cgroup/…/cpu.stat` |
| `LimitNOFILE` | `Too many open files` | `/proc/PID/limits` |
| `TasksMax` | `Resource temporarily unavailable` khi tạo tiến trình | `systemctl status X`, dòng Tasks |

**Không bận, cũng không trả lời.** Tiến trình đang chờ thứ khác. `sudo strace -p PID` cho thấy nó kẹt ở lời gọi nào, `sudo ss -tnp` cho thấy nó đang nối tới đâu. Trạng thái `D` trong `ps` là đang chờ đĩa hoặc ổ mạng.

## 4. Lần từ triệu chứng về nguyên nhân

```mermaid
flowchart LR
    A["Xem tận mắt<br/>triệu chứng"] --> B["Hỏi: vừa có<br/>gì thay đổi?"]
    B --> C["Chia đôi<br/>đường đi"]
    C --> D["Đoán một nguyên nhân,<br/>tìm bằng chứng"]
    D -->|sai| C
    D -->|đúng| E["Đổi đúng<br/>một thứ"]
    E --> F["Thử lại bằng<br/>chính triệu chứng"]
```

1. **Xem tận mắt.** "Web hỏng" có thể là chậm, là 502, là sai trang. Tự gõ `curl -v` và giữ lại kết quả: đó cũng là phép thử khi sửa xong.
2. **Vừa có gì thay đổi?** Bản mới, gói nâng cấp, cấu hình, chứng chỉ hết hạn, lần khởi động lại. Phần lớn sự cố nằm ở đây.
3. **Chia đôi đường đi.** Trang web đi qua cửa trước, ứng dụng, cơ sở dữ liệu. Thử thẳng từng tầng: tầng trong tốt thì lỗi nằm ở ngoài, và ngược lại.
4. **Một giả thuyết, một bằng chứng.** Viết ra "nếu đúng là X thì tôi sẽ thấy Y", rồi đi xem Y.
5. **Đổi một thứ mỗi lần**, ghi lại đã đổi gì. Không ăn thì trả về như cũ.

| Mã HTTP | Thường là |
| --- | --- |
| 502 | Cửa trước còn sống, tầng sau từ chối hoặc chết |
| 504 | Tầng sau nhận rồi mà không trả lời kịp |
| 500 | Ứng dụng tự gặp lỗi: đọc log của nó |
| 503 | Quá tải, hoặc đang bảo trì |

**Nhiều dịch vụ cùng kêu** thì tìm dòng lỗi **đầu tiên**, không phải dòng nhiều nhất. `journalctl -p err --since -1h -o short-precise` xếp mọi dịch vụ theo một trục thời gian.

Sự cố đang làm khách hàng thiệt hại thì **khôi phục trước, tìm hiểu sau**: quay về bản cũ, chuyển sang máy dự phòng. Nhưng chép lại log trước khi khởi động lại.

## 5. Sửa để nó không quay lại

| Sửa tạm | Vì sao quay lại | Sửa thật |
| --- | --- | --- |
| Dọn đĩa | Thứ sinh ra tệp vẫn chạy | Tắt mức ghi thừa, đặt logrotate, cảnh báo ở 80% |
| `systemctl start` | Lần khởi động sau không tự lên | `enable` |
| `mount`, `sysctl -w`, `ip addr add` | Mất khi khởi động lại | `fstab`, `/etc/sysctl.d`, cấu hình mạng |
| Sửa tệp trong `/etc` | Công cụ quản lý cấu hình chép đè | Sửa ở nguồn |
| Khởi động lại dịch vụ | Rò RAM, quên đóng tệp | Tìm và báo người viết |

Xong việc thì viết lại, ngắn thôi: ảnh hưởng gì và bao lâu, dòng thời gian, nguyên nhân gốc, đã sửa gì, việc còn lại để không lặp lại. Nói về hệ thống, không nói về người: "không có gì chặn việc đó xảy ra", thay vì "anh A gõ nhầm".

## 6. Bảng tra nhanh

| Muốn | Gõ |
| --- | --- |
| Tổng quan | `w`, `nproc`, `free -m`, `df -h`, `systemctl --failed` |
| Lịch sử khởi động | `last -x reboot shutdown`, `journalctl --list-boots` |
| Gói vừa đổi | `grep ' upgrade ' /var/log/dpkg.log` |
| Tệp thật của một tiến trình | `sudo readlink /proc/PID/exe` |
| Ai dò mật khẩu | `journalctl -u ssh \| grep -oP 'Failed password.* from \K\S+' \| sort \| uniq -c \| sort -n` |
| Ai vào được | `last -w`, `journalctl -u ssh \| grep Accepted` |
| Có bị OOM không | `sudo journalctl -k \| grep -i 'killed process'` |
| Ai đang ghi đĩa | `sudo pidstat -d 1` |
| Các mức trần của dịch vụ | `systemctl show -p MemoryMax,CPUQuotaPerSecUSec,LimitNOFILE X` |
| Tiến trình đang chờ gì | `sudo strace -p PID`, `sudo ss -tnp` |
| Lỗi của mọi dịch vụ theo thời gian | `journalctl -p err --since -1h -o short-precise` |
| Ai vừa chạy theo lịch | `systemctl list-timers` |

## 7. Tài liệu tham khảo

- [Brendan Gregg: Linux Performance Analysis in 60 seconds](https://www.brendangregg.com/Articles/Netflix_Linux_Perf_Analysis_60s.pdf) và [phương pháp USE](https://www.brendangregg.com/usemethod.html).
- [Google SRE Book: Effective Troubleshooting](https://sre.google/sre-book/effective-troubleshooting/), [Postmortem Culture](https://sre.google/sre-book/postmortem-culture/).
- [Linux ate my RAM](https://www.linuxatemyram.com/).
- [Kernel: Pressure Stall Information](https://docs.kernel.org/accounting/psi.html).
- Trong phòng tập: `man proc`, `man vmstat`, `man pidstat`, `man systemd.resource-control`.
- Bài sự cố dài hơn, có SLO và postmortem chấm điểm: [DevOps module 16](../../../devops/modules/16-sre-operations/README.md).
