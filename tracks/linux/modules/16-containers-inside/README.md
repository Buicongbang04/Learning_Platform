# Container nhìn từ bên trong

Container không phải là một máy ảo nhỏ. Nó là một tiến trình bình thường của Linux, được cho thấy một thế giới riêng và bị đặt vài mức trần. Module này tự dựng một cái từ những lệnh bạn đã biết, để khi container thật hỏng, bạn biết phải nhìn vào mảnh nào.

Mở phòng tự do bằng `uv run python -m linuxkit play --vm`. Dấu … trong kết quả là phần sẽ khác trên máy bạn. Phòng tập không có Docker, và bạn không cần cài nó: mọi thứ Docker dùng đều nằm sẵn trong kernel.

Sau module này bạn làm được:

- Nói được container khác máy ảo ở đâu.
- Nhìn vào một container từ bên ngoài, kể cả khi trong đó không có shell.
- Đặt và đọc mức trần CPU, RAM, số tiến trình.
- Tìm ra vì sao container chết, mất mạng, mất dữ liệu.

## 1. Container là gì

```mermaid
flowchart TB
    subgraph VM["Máy ảo"]
        A1["Ứng dụng"] --> K1["Kernel riêng"] --> H1["Phần cứng giả lập"]
    end
    subgraph CT["Container"]
        A2["Ứng dụng"] --> N["Namespace: thấy gì<br/>cgroup: dùng bao nhiêu<br/>rootfs: tệp nào"]
    end
    H1 --> K["Kernel của máy"]
    N --> K
```

| | Máy ảo | Container |
| --- | --- | --- |
| Kernel | Riêng | Dùng chung với máy |
| Khởi động | Vài giây tới vài phút | Bằng thời gian khởi động một tiến trình |
| Cách ly | Mạnh, qua phần cứng ảo | Yếu hơn: một lỗ hổng của kernel là đủ để thoát ra |
| Chạy hệ điều hành khác | Được | Không: container Linux cần kernel Linux |

Ba mảnh ghép lại thành container:

1. **Namespace**: tiến trình **thấy** gì.
2. **cgroup**: tiến trình **dùng được** bao nhiêu.
3. **rootfs**: tiến trình coi thư mục nào là `/`. Image là các lớp tệp để dựng nên nó.

## 2. Namespace

| Namespace | Tách riêng | Cờ của `unshare`, `nsenter` |
| --- | --- | --- |
| `mnt` | Các điểm gắn | `-m` |
| `pid` | Danh sách tiến trình | `-p`, kèm `-f` |
| `net` | Card mạng, địa chỉ, cổng, tường lửa | `-n` |
| `uts` | Tên máy | `-u` |
| `ipc` | Bộ nhớ chia sẻ | `-i` |
| `user` | UID, GID: root bên trong là người thường bên ngoài | `-U` |
| `cgroup` | Cây cgroup nhìn thấy | `-C` |

`unshare` chạy một chương trình trong namespace **mới**. `nsenter` vào namespace của một tiến trình **đang chạy**.

```console
$ sudo unshare -u bash -c 'hostname trong-hop; hostname'; hostname
trong-hop
lab
$ sudo unshare -p -f --mount-proc ps -o pid,comm
    PID COMMAND
      1 ps
$ readlink /proc/self/ns/net; sudo unshare -n readlink /proc/self/ns/net
net:[…]
net:[…]
```

Hai tiến trình có cùng số trong `/proc/PID/ns/…` là cùng một namespace. `nsenter` không tự đổi thư mục gốc: với container dựng bằng `chroot`, thiếu `-r` thì `ps` vẫn đọc `/proc` của máy và cho thấy tiến trình của máy.

**Nhìn vào từ bên ngoài**, dùng được cả khi container không có shell:

| Muốn | Gõ |
| --- | --- |
| Chạy lệnh của máy trong mạng của container | `sudo nsenter -t PID -n ss -tln` |
| Xem tệp bên trong | `sudo ls /proc/PID/root/etc` |
| PID bên trong ứng với PID nào ở ngoài | `grep NSpid /proc/PID/status` |
| Mọi namespace trên máy | `sudo lsns` |

**PID 1 là một vai đặc biệt.** Trong PID namespace, tiến trình đầu tiên mang số 1, và:

- Nó kết thúc thì cả container kết thúc.
- Tín hiệu mà nó không đăng ký nhận thì bị bỏ qua, kể cả SIGTERM. Vì vậy `docker stop` hay phải chờ 10 giây rồi `kill -9`.
- Nó phải nhận con mồ côi về nuôi. Không làm thì tiến trình zombie tích lại.

Script khởi động nên kết thúc bằng `exec ứng-dụng`, để ứng dụng thay chỗ script làm số 1. `docker run --init` đặt một chương trình nhỏ làm số 1 để chuyển tín hiệu và nuôi con mồ côi, nhưng nó chỉ báo cho con trực tiếp: có script đứng giữa thì vẫn cần `exec`.

## 3. Mức trần: ulimit và cgroup

**ulimit** là giới hạn của từng tiến trình, con thừa hưởng từ cha. Có hai mức: **mềm** đang áp dụng, **cứng** là mức cao nhất mà người thường tự nâng lên được.

```console
$ ulimit -Sn; ulimit -Hn
1024
1048576
$ grep 'open files' /proc/self/limits
Max open files            1024                 1048576              files     
```

**cgroup** giới hạn cả một nhóm tiến trình cộng lại. Nó là một cây thư mục ở `/sys/fs/cgroup`: tạo nhóm bằng `mkdir`, đặt trần bằng cách ghi vào tệp, thêm tiến trình bằng cách ghi PID.

```console
$ sudo mkdir /sys/fs/cgroup/thu
$ echo 50M | sudo tee /sys/fs/cgroup/thu/memory.max
50M
$ cat /sys/fs/cgroup/thu/memory.max /sys/fs/cgroup/thu/pids.max
52428800
max
$ sudo bash -c 'echo $$ > /sys/fs/cgroup/thu/cgroup.procs; cat /proc/self/cgroup'
0::/thu
$ sudo rmdir /sys/fs/cgroup/thu
```

| Tệp | Ý nghĩa | Chạm trần thì |
| --- | --- | --- |
| `memory.max` | RAM tối đa | OOM killer giết một tiến trình trong nhóm: mã 137 |
| `memory.current`, `memory.peak` | Đang dùng, từng dùng nhiều nhất | |
| `cpu.max` | `50000 100000` là nửa CPU | Bị bắt chờ, không bị giết |
| `cpu.stat` | `nr_throttled`: số lần bị bắt chờ | |
| `pids.max` | Số tiến trình | Không tạo được tiến trình mới |

systemd đặt mỗi dịch vụ vào một cgroup, nên cùng những trần đó dùng được cho dịch vụ: `MemoryMax=`, `CPUQuota=`, `TasksMax=`. Thử nhanh với một lệnh (dòng đầu để kernel không in cả trang ra màn hình khi giết tiến trình):

```console
$ sudo dmesg -n 1
$ sudo systemd-run --wait -p MemoryMax=30M -p MemorySwapMax=0 python3 -c 'x = bytearray(10**8)' 2>&1 | grep result
Finished with result: oom-kill
$ sudo journalctl -k -o cat --no-pager | grep -c 'Killed process'
1
```

`free` và `nproc` bên trong container thường vẫn cho thấy cả máy: `free` đọc `/proc/meminfo`, `nproc` đếm CPU được phép chạy, và cả hai không biết `memory.max` hay `cpu.max`. Chương trình tự chọn số luồng hay cỡ bộ nhớ theo máy sẽ chọn quá tay.

## 4. Hệ thống tệp và mạng

**Image là các lớp chỉ đọc.** Overlay xếp chúng chồng lên nhau và phủ một lớp ghi được ở trên cùng:

```mermaid
flowchart TB
    M["/srv/chay (merged)<br/>container thấy cái này"]
    U["upperdir: lớp ghi<br/>mất khi xoá container"] --> M
    L1["lowerdir: ứng dụng"] --> U
    L2["lowerdir: Python"] --> L1
    L3["lowerdir: Debian"] --> L2
```

- Sửa một tệp ở lớp dưới thì cả tệp được **chép lên** lớp ghi. Bản gốc còn nguyên.
- Xoá tệp là đặt một dấu che ở lớp ghi. Vì vậy `RUN rm` ở một dòng sau trong Dockerfile không làm image nhỏ đi, và bí mật đã nằm trong một lớp thì vẫn lấy ra được.
- Dữ liệu cần giữ phải nằm ở **volume**: một thư mục của máy được gắn (`mount --bind`) vào bên trong.

```console
$ mkdir -p goc ghi tam chay; echo cũ > goc/a.txt
$ sudo mount -t overlay overlay -o lowerdir=goc,upperdir=ghi,workdir=tam chay
$ echo mới > chay/a.txt; cat goc/a.txt ghi/a.txt
cũ
mới
$ sudo umount chay
```

**`chroot`** đổi thư mục gốc của một tiến trình. Chương trình bên trong cần đủ mọi thứ nó dùng: thiếu thư viện hay bộ nạp thì báo `No such file or directory`, dù tệp chương trình có ở đó. `ldd` cho biết nó cần gì. Docker dùng `pivot_root` vì `chroot` thoát ra được khi có quyền root.

**Mạng.** Container có mạng riêng, trống. Người ta kéo một cặp card ảo (**veth**) như một sợi dây: một đầu trong container, một đầu cắm vào bridge trên máy.

| Chiều | Nhờ |
| --- | --- |
| Container ra ngoài | `net.ipv4.ip_forward=1`, và luật `masquerade` đổi địa chỉ nguồn thành địa chỉ của máy |
| Bên ngoài vào container | Luật `dnat`: cổng 8080 của máy chuyển tới cổng 80 của container. Đó là `-p 8080:80` |
| Container gọi nhau | Cùng một bridge; với mạng do bạn tạo (`docker network create`), Docker thêm một máy chủ DNS nhỏ để gọi bằng tên |

`127.0.0.1` trong container là của riêng nó. Ứng dụng nghe ở đó thì không ai bên ngoài vào được, dù đã mở cổng.

## 5. Docker làm gì hộ bạn

```mermaid
flowchart LR
    C["docker"] --> D["dockerd"] --> CD["containerd<br/>image, vòng đời"] --> R["runc<br/>namespace, cgroup"] --> P["Tiến trình<br/>của bạn"]
```

`runc` làm đúng những việc bạn vừa làm bằng tay, rồi biến mất. Kubernetes nói chuyện thẳng với containerd. Podman không cần tiến trình nền và chạy được bằng người thường nhờ user namespace.

| Lệnh | Mảnh bên dưới |
| --- | --- |
| `docker run --memory 200m --cpus 0.5` | `memory.max`, `cpu.max` |
| `docker run -p 8080:80` | Luật `dnat` ở prerouting. Vì vậy `ufw` không chặn được nó |
| `docker run -v /srv/a:/data` | `mount --bind` |
| `docker exec -it web sh` | `nsenter` vào mọi namespace |
| `docker logs web` | Luồng ra của PID 1, Docker giữ lại |
| `docker stop web` | SIGTERM cho PID 1, chờ 10 giây, SIGKILL |

**An toàn hơn nữa**: container chạy bằng root thì root đó là root của máy, trừ khi có user namespace. Kernel chia quyền root thành các **capability**; Docker bỏ bớt phần lớn, seccomp chặn các lời gọi hệ thống hiếm dùng. `--privileged` tắt hết những lớp đó. Gắn `/var/run/docker.sock` vào container là trao cho nó quyền root trên máy.

**Khi container hỏng**, hỏi theo thứ tự:

| Triệu chứng | Nhìn |
| --- | --- |
| Mã 137 | Bị `kill -9`. Hết RAM? `docker inspect`, mục `OOMKilled`; `journalctl -k` |
| Mã 126, 127 | Lệnh không chạy được; không tìm thấy lệnh |
| Mã 0 mà container dừng | PID 1 làm xong việc, hoặc tự chuyển xuống nền |
| `exec format error` | Image của kiến trúc CPU khác, hoặc script thiếu dòng `#!` |
| Không vào được cổng | Ứng dụng nghe ở `127.0.0.1`, hoặc ánh xạ sai cổng |
| Không ra được mạng | `ip_forward`, `masquerade`, chain forward |
| Dữ liệu mất | Nằm trong lớp ghi, chưa có volume |

## 6. Bảng tra nhanh

| Muốn | Gõ |
| --- | --- |
| Namespace của một tiến trình | `sudo ls -l /proc/PID/ns` |
| Mọi namespace | `sudo lsns` |
| Chạy với tên máy, tiến trình riêng | `sudo unshare -u -p -f --mount-proc bash` |
| Vào mạng của container | `sudo nsenter -t PID -n bash` |
| Vào mọi namespace, và cả thư mục gốc của nó | `sudo nsenter -t PID -a -r` |
| Tệp bên trong | `sudo ls /proc/PID/root/` |
| cgroup của tiến trình | `cat /proc/PID/cgroup` |
| Chạy một lệnh có trần | `sudo systemd-run --pty -p MemoryMax=200M LỆNH` |
| Trần của dịch vụ | `sudo systemctl set-property X CPUQuota=50%` |
| Trần của tiến trình đang chạy | `sudo prlimit --pid PID --nofile=4096:4096` |
| Nhóm nào dùng nhiều | `systemd-cgtop` |
| Thư viện mà chương trình cần | `ldd /bin/bash` |
| Bị giết vì hết RAM | `sudo journalctl -k \| grep oom-kill` |

## 7. Tài liệu tham khảo

- [Linux Containers in 500 lines of code](https://blog.lizzie.io/linux-containers-in-500-loc.html).
- [Julia Evans: What even is a container](https://jvns.ca/blog/2016/10/10/what-even-is-a-container/).
- [Kernel: cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html), [overlayfs](https://docs.kernel.org/filesystems/overlayfs.html).
- [OCI Runtime Specification](https://github.com/opencontainers/runtime-spec): tệp mà `runc` đọc.
- Trong phòng tập: `man 7 namespaces`, `man 7 cgroups`, `man unshare`, `man nsenter`, `man capabilities`.
- Dùng Docker thật để đóng gói và triển khai: [DevOps module 06](../../../devops/modules/06-containers/README.md).
