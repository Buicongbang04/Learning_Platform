# Quyền và người dùng

"Permission denied" là lỗi bạn gặp nhiều nhất trên Linux. Phần lớn người ta chữa bằng `chmod 777` hoặc `sudo`, và để lại một lỗ hổng. Module này giúp bạn đọc được vì sao bị từ chối, rồi cấp đúng phần còn thiếu.

Mở phòng tự do bằng `uv run python -m linuxkit play` và gõ theo các ví dụ. Phòng này có `sudo` không cần mật khẩu. Ví dụ của mỗi phần bắt đầu ở thư mục nhà, nên hãy gõ `cd` trước khi sang phần mới.

Sau module này bạn làm được:

- Nhìn `ls -l` và nói ngay ai làm được gì.
- Đặt quyền bằng số hoặc bằng chữ, cho một tệp hoặc cả cây.
- Tạo, khoá, xoá tài khoản và nhóm mà không để lại tệp mồ côi.
- Dựng thư mục dùng chung cho một nhóm.
- Cho người khác chạy đúng một lệnh với quyền root.

## 1. Đọc quyền

```console
$ touch a.sh; mkdir kho
$ ls -l
total 0
-rw-r--r-- 1 hoc hoc   0 Dec 23 09:17 a.sh
drwxr-xr-x 2 hoc hoc  40 Dec 23 09:17 kho
drwxr-xr-x 5 hoc hoc 140 Dec 23 09:17 webshop
$ stat -c '%a %A %U:%G %n' a.sh kho
644 -rw-r--r-- hoc:hoc a.sh
755 drwxr-xr-x hoc:hoc kho
```

Cột đầu có mười ký tự: một ký tự loại (`-` tệp, `d` thư mục, `l` link), rồi ba nhóm quyền. Sau đó là chủ và nhóm của tệp.

| Ký tự | Với tệp | Với thư mục | Số |
| --- | --- | --- | --- |
| `r` | Đọc nội dung | Xem danh sách tên | 4 |
| `w` | Sửa nội dung | Tạo, xoá, đổi tên thứ bên trong | 2 |
| `x` | Chạy như chương trình | Đi vào, mở thứ bên trong | 1 |

Cộng ba số của mỗi nhóm: `rw-r-----` là 640.

Kernel chọn **đúng một** nhóm quyền để xét, không cộng dồn:

```mermaid
flowchart TD
    A["Ai đó mở tệp"] --> R{"là root?"}
    R -->|có| OK["được đọc, ghi"]
    R -->|không| U{"là chủ của tệp?"}
    U -->|có| U2["xét ba ký tự đầu"]
    U -->|không| G{"thuộc nhóm của tệp?"}
    G -->|có| G2["xét ba ký tự giữa"]
    G -->|không| O["xét ba ký tự cuối"]
```

Vì vậy chủ của một tệp quyền `044` không đọc được nó, dù mọi người khác đọc được.

Hai điều hay gây bất ngờ:

- **Xoá tệp là quyền của thư mục.** Bạn xoá được tệp của root nếu nó nằm trong thư mục bạn được ghi.
- **Phải đi qua được mọi thư mục trên đường.** Tệp quyền 644 nằm trong thư mục 700 thì người khác vẫn không đọc được. `namei -l` in quyền của từng đoạn, và dừng ở chỗ bạn bị chặn:

```console
$ namei -l /root/.bashrc
f: /root/.bashrc
drwxr-xr-x root root /
drwx------ root root root
                     .bashrc - Permission denied
```

## 2. Đặt quyền: chmod, umask

Dạng chữ đổi một phần: ai (`u` chủ, `g` nhóm, `o` khác, `a` tất cả), làm gì (`+` thêm, `-` bớt, `=` đặt đúng), quyền nào.

```console
$ touch t.txt; stat -c %a t.txt
644
$ chmod g+w,o= t.txt; stat -c %a t.txt
660
$ chmod 600 t.txt; stat -c %A t.txt
-rw-------
```

| Số | Dùng cho |
| --- | --- |
| 644 | Tệp thường |
| 600 | Bí mật: khoá, mật khẩu |
| 755 | Chương trình, thư mục công khai |
| 700 | Thư mục riêng |
| 640, 750 | Chia sẻ cho một nhóm |

Làm với cả cây thì dùng dạng chữ. `chmod -R 755` biến mọi tệp thành chạy được. `X` hoa giải quyết việc này: nó chỉ thêm `x` cho thư mục và cho tệp vốn đã chạy được.

```console
$ mkdir -p web/anh; touch web/a.html web/anh/b.png; chmod -R go= web
$ chmod -R u=rwX,go=rX web
$ find web -printf '%m %p\n' | sort -k2
755 web
644 web/a.html
755 web/anh
644 web/anh/b.png
```

**`umask`** là phần quyền bị bỏ đi khi tạo mới. Tệp bắt đầu từ 666, thư mục từ 777:

```console
$ umask
0022
$ (umask 077; touch rieng; mkdir rieng.d; stat -c '%a %n' rieng rieng.d)
600 rieng
700 rieng.d
```

Đặt `umask 077` trong `~/.bashrc` để mọi thứ mới tạo chỉ mình bạn dùng được.

## 3. User và nhóm

Mỗi user là một con số (UID). Tên chỉ để cho người đọc. Danh sách nằm ở `/etc/passwd`, bảy cột ngăn bằng dấu hai chấm:

```console
$ getent passwd hoc
hoc:x:1000:1000::/home/hoc:/bin/bash
$ id
uid=1000(hoc) gid=1000(hoc) groups=1000(hoc)
```

| Tệp | Chứa |
| --- | --- |
| `/etc/passwd` | Tên, UID, GID, thư mục nhà, shell. Ai cũng đọc được |
| `/etc/shadow` | Mật khẩu đã băm. Chỉ root và nhóm `shadow` đọc được |
| `/etc/group` | Nhóm và thành viên |

UID 0 là root. Trên Debian, 1–999 dành cho dịch vụ, từ 1000 là người. Tài khoản dịch vụ có shell `/usr/sbin/nologin` để không ai đăng nhập vào được.

| Việc | Lệnh |
| --- | --- |
| Tạo user có thư mục nhà | `useradd -m -s /bin/bash lan` |
| Đặt mật khẩu | `passwd lan` |
| Tạo nhóm, thêm người | `groupadd kho`, `usermod -aG kho lan` |
| Bỏ khỏi nhóm | `gpasswd -d lan kho` |
| Khoá, mở mật khẩu | `usermod -L lan`, `usermod -U lan` |
| Xoá kèm thư mục nhà | `userdel -r lan` |

```console
$ sudo groupadd kho
$ sudo useradd -m -s /bin/bash lan
$ sudo usermod -aG kho lan
$ id lan
uid=1001(lan) gid=1002(lan) groups=1002(lan),1001(kho)
$ sudo passwd -S lan
lan L … 0 99999 7 -1
```

- **`usermod -G` không có `-a` thay sạch các nhóm cũ.** Lỗi này làm nhiều người tự mất quyền `sudo`.
- Nhóm mới chỉ có hiệu lực từ lần đăng nhập sau. `newgrp kho` cho dùng ngay trong một shell mới.
- Khoá mật khẩu không chặn SSH key. Muốn chặn hẳn: `usermod -e 1 lan`.

Người nghỉ việc: tìm và chuyển tệp của họ trước, rồi mới xoá tài khoản. Nếu không, tệp chỉ còn ghi UID, và người mới nhận trúng UID đó sẽ thành chủ của chúng. `find / -xdev \( -nouser -o -nogroup \)` tìm những tệp mồ côi như vậy.

## 4. Chủ, nhóm và thư mục chung

`chown CHỦ:NHÓM tệp` đổi chủ và nhóm, `chgrp` chỉ đổi nhóm. Chỉ root đổi được chủ.

```console
$ sudo mkdir /srv/chung
$ sudo chown root:kho /srv/chung; sudo chmod 2770 /srv/chung
$ sudo -u lan touch /srv/chung/ghi-chu
$ sudo ls -l /srv/chung
total 0
-rw-r--r-- 1 lan kho 0 Dec 23 09:17 ghi-chu
```

Chữ số `2` ở đầu là **setgid**. Trên thư mục, nó khiến mọi thứ mới tạo bên trong tự thuộc về nhóm của thư mục, thay vì nhóm chính của người tạo. Đó là mảnh còn thiếu khi "tôi tạo tệp mà đồng nghiệp không thấy".

Setgid lo phần nhóm, còn quyền ghi của nhóm vẫn do `umask` quyết định. Với `umask 022`, tệp mới là 644, đồng nghiệp chỉ đọc được. Nhóm làm việc chung thường đặt `umask 002`.

Chép mà giữ nguyên chủ, quyền, giờ: `sudo cp -a nguồn đích`.

## 5. Ba bit đặc biệt

| Bit | Số | Trên tệp chạy được | Trên thư mục |
| --- | --- | --- | --- |
| setuid | 4000 | Chạy với quyền của **chủ tệp** | Không có tác dụng |
| setgid | 2000 | Chạy với quyền của nhóm | Tệp mới theo nhóm của thư mục |
| sticky | 1000 | Không có tác dụng | Chỉ chủ tệp (hoặc chủ thư mục, root) xoá được |

```console
$ stat -c '%a %A %n' /usr/bin/passwd /tmp
4755 -rwsr-xr-x /usr/bin/passwd
1777 drwxrwxrwt /tmp
```

`passwd` cần sửa `/etc/shadow`, nơi user thường không được đụng tới, nên nó mang setuid root. `/tmp` ai cũng ghi được, và sticky bit giữ cho không ai xoá tệp của người khác.

Chương trình setuid root có lỗi là đường lên root. Vì vậy hãy biết trên máy có những cái nào:

```console
$ sudo find / -xdev -type f -perm -4000 | sort
/usr/bin/chfn
/usr/bin/chsh
/usr/bin/gpasswd
/usr/bin/mount
/usr/bin/newgrp
/usr/bin/passwd
/usr/bin/su
/usr/bin/sudo
/usr/bin/umount
```

Linux bỏ qua setuid trên script (tệp bắt đầu bằng `#!`), vì không thể làm cho nó an toàn.

## 6. sudo: cho đúng một việc

Luật nằm ở `/etc/sudoers` và `/etc/sudoers.d/`. Mỗi luật trả lời bốn câu hỏi:

```text
lan  ALL=(root)  NOPASSWD:  /usr/local/bin/khoi-dong-web
ai   ở máy nào=(làm ai)   có hỏi mật khẩu không   lệnh nào
```

`%kho` thay cho tên là cả nhóm. Lệnh phải ghi đường dẫn đầy đủ. Có ghi tham số thì chỉ khớp đúng những tham số đó; **không ghi thì cho phép mọi tham số**.

```console
$ echo 'lan ALL=(root) NOPASSWD: /usr/bin/id' | sudo tee /etc/sudoers.d/lan
lan ALL=(root) NOPASSWD: /usr/bin/id
$ sudo chmod 440 /etc/sudoers.d/lan; sudo visudo -c | tail -1
/etc/sudoers.d/lan: parsed OK
$ sudo -l -U lan | tail -1
    (root) NOPASSWD: /usr/bin/id
$ sudo -u lan sudo -n /usr/bin/id -un
root
```

```mermaid
flowchart LR
    Q["Cần quyền root<br/>cho một việc"] --> A{"Việc đó gói gọn<br/>trong một lệnh?"}
    A -->|có| B["Luật cho đúng lệnh,<br/>đúng tham số"]
    A -->|không| C{"Có thể chạy bằng<br/>user khác, không phải root?"}
    C -->|có| D["Luật với (user đó)"]
    C -->|không| E["Viết script của root,<br/>cấp quyền chạy script"]
```

Các bẫy:

- Luôn sửa bằng `visudo` hoặc kiểm bằng `visudo -c`. Dòng sai cú pháp bị bỏ qua; nếu đó là dòng cấp quyền cho chính bạn thì bạn mất `sudo`. Tệp mới tạo cần `chmod 440`, kể cả khi tạo bằng `visudo -f`.
- Tệp trong `sudoers.d` có **dấu chấm** trong tên thì bị bỏ qua, không báo gì.
- Dấu `*` trong tham số khớp cả dấu cách và `/`, nên rộng hơn nhiều so với vẻ ngoài. Tránh dùng nó.
- Cho chạy `vim`, `less`, `find`, `tar`… là cho cả shell root, vì chúng gọi được lệnh khác.
- Script được cấp quyền phải thuộc về root và người kia không sửa được, kể cả thư mục chứa nó.

## 7. Bảng tra nhanh

| Muốn | Gõ |
| --- | --- |
| Quyền dạng số | `stat -c '%a %U:%G %n' t` |
| Vì sao không vào được | `namei -l /đường/dẫn` |
| Tôi là ai, thuộc nhóm nào | `id` |
| Người kia đọc được không | `sudo -u lan test -r t && echo được` |
| Thêm quyền chạy | `chmod u+x t` |
| Sửa quyền cả cây | `chmod -R u=rwX,go=rX dir` |
| Đổi chủ cả cây | `chown -R lan:kho dir` |
| Mặc định riêng tư | `umask 077` |
| Tạo user, thêm vào nhóm | `useradd -m -s /bin/bash lan`, `usermod -aG kho lan` |
| Tạo tài khoản cho một chương trình, không đăng nhập được | `useradd -r -s /usr/sbin/nologin dichvu` |
| Khoá, xem trạng thái | `usermod -L lan`, `passwd -S lan` |
| Tệp của một người | `find / -xdev -user lan` |
| Tệp mồ côi | `find / -xdev -nouser` |
| Thư mục chung của nhóm | `chmod 2770 dir` |
| Ai cũng bỏ vào, không xoá của nhau | `chmod 1777 dir` |
| Chương trình setuid | `find / -xdev -perm -4000 -type f` |
| Quyền sudo của một người | `sudo -l -U lan` |
| Kiểm sudoers | `visudo -c` |

## 8. Tài liệu tham khảo

- [Debian Wiki: Permissions](https://wiki.debian.org/Permissions) và [Debian Wiki: sudo](https://wiki.debian.org/sudo).
- [GNU Coreutils: File permissions](https://www.gnu.org/software/coreutils/manual/html_node/File-permissions.html).
- [sudoers manual](https://www.sudo.ws/docs/man/sudoers.man/).
- [GTFOBins](https://gtfobins.github.io/): chương trình nào biến quyền sudo hẹp thành quyền root.
- Trong phòng tập: `man chmod`, `man 5 passwd`, `man useradd`, `man sudoers`, `man namei`.
- Kiểm quyền cả một bản phát hành bằng script: [DevOps module 01](../../../devops/modules/01-linux-terminal/README.md).
