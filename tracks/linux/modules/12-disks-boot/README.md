# Đĩa và quá trình khởi động

Đĩa đầy, thêm ổ mới, máy khởi động lại rồi không lên: đây là những lúc làm sai có thể mất dữ liệu. Module này cho bạn làm sai thoải mái trên máy ảo, để khi gặp thật thì tay đã quen.

Mở phòng tự do bằng `uv run python -m linuxkit play --vm`. Máy ảo có thêm hai đĩa trống 1 GB là `/dev/vdb` và `/dev/vdc`. Dấu … trong kết quả là phần sẽ khác trên máy bạn.

Sau module này bạn làm được:

- Nói được vì sao đĩa đầy, và thứ gì chiếm chỗ.
- Thêm một ổ đĩa từ lúc trống tới lúc dùng được, sống qua khởi động lại.
- Nới dung lượng bằng LVM khi dịch vụ vẫn chạy.
- Đưa một máy không khởi động được trở lại làm việc.

## 1. Các tầng của một ổ đĩa

```mermaid
flowchart TB
    D["Đĩa /dev/vdb"] --> P["Phân vùng /dev/vdb1<br/>một khúc của đĩa"]
    P --> F["Filesystem ext4<br/>cách sắp tệp trên khúc đó"]
    F --> M["Gắn vào /srv/kho<br/>một nhánh của cây thư mục"]
```

| Tên | Là |
| --- | --- |
| `/dev/sda`, `sdb` | Đĩa SATA, SAS, USB |
| `/dev/nvme0n1` | Đĩa NVMe. Phân vùng là `nvme0n1p1` |
| `/dev/vda` | Đĩa của máy ảo |
| `/dev/kho/anh` | Volume của LVM |

Chữ cái được đặt theo thứ tự tìm thấy, nên **có thể đổi** khi thêm bớt đĩa. **UUID** nằm trong filesystem và đi theo dữ liệu, vì vậy cấu hình luôn dùng UUID.

```console
$ lsblk
NAME    MAJ:MIN RM  SIZE RO TYPE MOUNTPOINTS
vda     254:0    0    3G  0 disk 
├─vda1  254:1    0  2.9G  0 part /
├─vda14 254:14   0    3M  0 part 
└─vda15 254:15   0  124M  0 part /boot/efi
vdb     254:16   0    1G  0 disk 
vdc     254:32   0    1G  0 disk 
$ lsblk -no FSTYPE,MOUNTPOINT /dev/vda1
ext4   /
```

**Inode** là bản ghi về một tệp: chủ, quyền, cỡ, giờ sửa, và dữ liệu nằm ở đâu. Tên tệp không nằm trong inode mà nằm trong thư mục; nhờ vậy một inode có nhiều tên được (hard link, module 01). ext4 cấp sẵn một số lượng inode cố định lúc định dạng.

| Filesystem | Khi nào |
| --- | --- |
| ext4 | Mặc định an toàn trên Debian, Ubuntu |
| XFS | Mặc định của RHEL, tệp lớn. Nới được, không thu nhỏ được |
| btrfs, ZFS | Cần snapshot, kiểm lỗi dữ liệu, nén |
| tmpfs | Nằm trong RAM: `/run`, thường cả `/dev/shm` |
| vfat | Phân vùng khởi động EFI, USB dùng với Windows |

### Khi đĩa báo đầy

| Hỏi | Gõ |
| --- | --- |
| Nơi nào đầy | `df -h` |
| Hết inode chăng | `df -i` |
| Cái gì chiếm chỗ | `sudo du -xsh /var/* \| sort -h`, rồi đi dần vào trong |
| `df` đầy mà `du` không thấy | `sudo lsof +L1`: tệp đã xoá nhưng có chương trình còn giữ |

```console
$ df -h --output=target,pcent /
Mounted on Use%
/           …%
$ df -i / | tail -1
/dev/vda1      188416 … /
```

## 2. Từ đĩa trống tới thư mục dùng được

Bốn bước, theo đúng thứ tự: phân vùng, định dạng, gắn, ghi `fstab`.

Bạn đang ngồi ở **console** của máy, nơi kernel in thẳng thông báo ra màn hình, ví dụ `[    2.59] EXT4-fs (vdb1): mounted filesystem`. Chúng xen vào giữa lúc bạn gõ nhưng không làm hỏng lệnh. Muốn yên tĩnh thì hạ mức in xuống; thông báo vẫn còn trong `dmesg`:

```console
$ sudo dmesg -n 1
```

```console
$ sudo parted -s /dev/vdb mklabel gpt mkpart kho ext4 1MiB 100%
$ sudo mkfs.ext4 -q -L KHO /dev/vdb1
$ sudo mkdir /srv/kho; sudo mount /dev/vdb1 /srv/kho
$ findmnt -no SOURCE,FSTYPE /srv/kho
/dev/vdb1 ext4
```

- `parted` làm trong một dòng. `fdisk` hỏi từng bước, `cfdisk` có giao diện.
- **`mkfs` xoá mọi thứ và không hỏi lại.** Ngay trước đó, chạy `lsblk -f` và đọc lại tên thiết bị.
- Gắn vào thư mục có sẵn tệp thì các tệp đó bị che, tới khi gỡ đĩa mới thấy lại.
- Quyền của thư mục gốc trên đĩa mới thuộc về root. `chown` **sau khi** gắn.

Gỡ bằng `umount`. Báo "target is busy" thì có chương trình đang dùng, hoặc shell của bạn đang đứng trong đó: `sudo fuser -vm /srv/kho`.

## 3. fstab: gắn tự động

Mỗi dòng của `/etc/fstab` có sáu cột:

```text
UUID=6248d285-…   /srv/kho   ext4   defaults   0   2
thiết bị          thư mục    loại   tuỳ chọn   dump thứ tự kiểm lỗi (gốc 1, khác 2, bỏ qua 0)
```

| Tuỳ chọn | Tác dụng |
| --- | --- |
| `defaults` | Bình thường |
| `nofail` | Đĩa vắng mặt thì máy vẫn khởi động |
| `noatime` | Không ghi giờ đọc tệp, bớt việc ghi đĩa |
| `ro` | Chỉ đọc |
| `x-systemd.device-timeout=10s` | Chỉ chờ đĩa 10 giây thay vì 90 |

```console
$ echo "UUID=$(lsblk -no UUID /dev/vdb1) /srv/kho ext4 defaults,nofail 0 2" | sudo tee -a /etc/fstab > /dev/null
$ sudo umount /srv/kho; sudo systemctl daemon-reload; sudo mount -a
$ findmnt -no SOURCE /srv/kho
/dev/vdb1
$ sudo findmnt --verify | tail -1
Success, no errors or warnings detected
```

**Dòng sai trong `fstab` khiến máy không khởi động được.** Luôn chạy `sudo mount -a` và `findmnt --verify` trước khi khởi động lại.

## 4. Swap

Swap là chỗ trên đĩa để kernel cất phần bộ nhớ ít dùng. Nó cho máy thêm chỗ thở khi thiếu RAM, nhưng chậm hơn RAM rất nhiều.

```console
$ sudo fallocate -l 256M /swapfile
$ sudo chmod 600 /swapfile; sudo mkswap /swapfile > /dev/null; sudo swapon /swapfile
$ sudo swapon --show --noheadings
/swapfile file 256M   0B   -2
$ sudo swapoff /swapfile; sudo rm /swapfile
```

Các lệnh này nằm trong `/usr/sbin`, nơi shell của người dùng thường không tìm tới, nên cả lệnh xem cũng cần `sudo`.

Muốn giữ qua khởi động lại: `/swapfile none swap sw 0 0` trong `fstab`. Quyền phải là 600, vì swap chứa bộ nhớ của mọi chương trình.

`vm.swappiness` (0–200, mặc định 60) là mức sẵn sàng dùng swap. Đặt lâu dài trong `/etc/sysctl.d/90-swap.conf`, nạp bằng `sudo sysctl --system`.

Nhìn cột `si`, `so` của `vmstat 1`: khác 0 liên tục nghĩa là máy đang thiếu RAM thật.

## 5. LVM

LVM thêm một tầng giữa đĩa và filesystem, để dung lượng co giãn được.

```mermaid
flowchart LR
    A["/dev/vdb"] -->|pvcreate| PA["PV"]
    B["/dev/vdc"] -->|pvcreate| PB["PV"]
    PA & PB -->|vgcreate, vgextend| VG["Nhóm kho<br/>một kho dung lượng chung"]
    VG -->|lvcreate| L1["/dev/kho/anh"]
    VG -->|lvcreate| L2["/dev/kho/thu"]
```

```console
$ sudo vgcreate -q bai /dev/vdc
  Physical volume "/dev/vdc" successfully created.
  Volume group "bai" successfully created
$ sudo lvcreate -q -n anh -L 300M bai
  Logical volume "anh" created.
$ sudo mkfs.ext4 -q /dev/bai/anh; sudo mount --mkdir /dev/bai/anh /srv/anh
$ df -h --output=size /srv/anh | tail -1
 272M
$ sudo lvextend -q -r -L +200M /dev/bai/anh > /dev/null 2>&1; df -h --output=size /srv/anh | tail -1
 459M
```

| Muốn | Gõ |
| --- | --- |
| Xem ba tầng | `sudo pvs`, `sudo vgs`, `sudo lvs` |
| Nới, kèm filesystem | `lvextend -r -L +5G /dev/kho/anh` |
| Lấy hết phần trống | `lvextend -r -l +100%FREE /dev/kho/anh` |
| Thêm đĩa vào nhóm | `vgextend kho /dev/vdc` |
| Chụp lại trạng thái | `lvcreate -s -n anh-truoc -L 1G /dev/kho/anh` |

- Quên `-r` thì volume rộng ra mà `df` không đổi. Chữa bằng `resize2fs` (ext4) hoặc `xfs_growfs` (XFS).
- Nới thì làm khi đang chạy được. Thu nhỏ thì phải gỡ ra, và XFS không thu nhỏ được.
- Snapshot dùng để sao lưu nhất quán hoặc thử nâng cấp. Nó đầy là hỏng, nên xoá sớm.
- Volume trải trên hai đĩa thì hỏng một đĩa là mất cả. LVM không thay cho sao lưu.

## 6. Máy khởi động thế nào, và cứu nó ra sao

```mermaid
flowchart LR
    F["Firmware<br/>BIOS, UEFI"] --> G["GRUB<br/>chọn kernel"]
    G --> K["Kernel và initramfs<br/>tìm ổ gốc"]
    K --> S["systemd<br/>gắn đĩa theo fstab"]
    S --> T["multi-user.target<br/>dịch vụ, đăng nhập"]
```

Dừng ở đâu thì hỏng ở đó:

| Thấy | Hỏng ở | Hướng xử lý |
| --- | --- | --- |
| Không thấy GRUB | Firmware, đĩa, GRUB | Khởi động từ USB, cài lại GRUB |
| `grub>` hoặc `grub rescue>` | GRUB không thấy cấu hình | Trỏ lại phân vùng, rồi `grub-install`, `update-grub` |
| `(initramfs)` | Kernel không thấy ổ gốc | Tham số `root=`, driver, đĩa |
| "Give root password for maintenance" | systemd: thường là `fstab` | Gõ mật khẩu root, sửa |
| Màn hình đăng nhập nhưng dịch vụ chết | Dịch vụ | Module 11 |

**Menu GRUB.** Bấm `e` để sửa dòng khởi động **cho riêng lần này**, Ctrl-X để chạy. Thêm vào cuối dòng bắt đầu bằng `linux`:

| Thêm | Để |
| --- | --- |
| `systemd.unit=rescue.target` | Vào chế độ tối thiểu, cần mật khẩu root |
| `init=/bin/bash` | Vào thẳng shell root, không cần mật khẩu |

Nếu menu không hiện, giữ Shift (BIOS) hoặc bấm Esc (UEFI) lúc máy vừa bật.

**Sửa lâu dài** thì ở `/etc/default/grub` và `/etc/default/grub.d/*.cfg`, rồi `sudo update-grub`. Tệp trong `grub.d` được đọc sau nên đè lên. Không sửa `/boot/grub/grub.cfg`: nó được sinh ra, và mỗi lần cập nhật kernel lại sinh mới.

**Quên mật khẩu root:** `init=/bin/bash`, rồi

```bash
mount -o remount,rw /
passwd
sync
exec /sbin/init
```

Trong `init=/bin/bash` chưa có gì chạy: ổ gốc chỉ đọc, `systemctl reboot` không dùng được.

Xem lại lần khởi động:

```console
$ cat /proc/cmdline | cut -d' ' -f1
BOOT_IMAGE=/boot/vmlinuz-…
$ systemctl get-default
graphical.target
$ systemd-analyze | head -1
Startup finished in … (kernel) + … (userspace) = …
```

`journalctl -b -1 -p err` cho biết lần trước hỏng vì sao, `dmesg` là lời của kernel, `systemd-analyze blame` là cái gì khởi động lâu.

## 7. Bảng tra nhanh

| Muốn | Gõ |
| --- | --- |
| Đĩa, phân vùng, filesystem | `lsblk -f` |
| Còn trống bao nhiêu, còn inode không | `df -h`, `df -i` |
| Cái gì chiếm chỗ | `sudo du -xsh /* \| sort -h` |
| Tệp đã xoá mà còn chiếm chỗ | `sudo lsof +L1` |
| Phân vùng cả đĩa | `parted -s /dev/vdb mklabel gpt mkpart kho ext4 1MiB 100%` |
| Định dạng | `mkfs.ext4 -L KHO /dev/vdb1` |
| Gắn, gỡ | `mount /dev/vdb1 /srv/kho`, `umount /srv/kho` |
| Ai đang giữ đĩa | `fuser -vm /srv/kho` |
| Thử fstab | `sudo mount -a`, `findmnt --verify` |
| Tạo swap | `fallocate`, `chmod 600`, `mkswap`, `swapon` |
| Nới volume | `lvextend -r -L +5G /dev/kho/anh` |
| Thêm đĩa vào nhóm | `vgextend kho /dev/vdc` |
| Sửa tạm dòng boot | `e` ở menu GRUB, Ctrl-X |
| Sửa lâu dài | `/etc/default/grub`, `sudo update-grub` |
| Chế độ mặc định | `systemctl set-default multi-user.target` |
| Lỗi của lần khởi động trước | `journalctl -b -1 -p err` |

## 8. Tài liệu tham khảo

- [Arch Wiki: File systems](https://wiki.archlinux.org/title/File_systems), [fstab](https://wiki.archlinux.org/title/Fstab), [LVM](https://wiki.archlinux.org/title/LVM), [GRUB](https://wiki.archlinux.org/title/GRUB).
- [GNU GRUB Manual](https://www.gnu.org/software/grub/manual/grub/grub.html).
- [bootup(7)](https://www.freedesktop.org/software/systemd/man/latest/bootup.html): thứ tự các mốc của systemd.
- [Kernel: sysctl/vm](https://docs.kernel.org/admin-guide/sysctl/vm.html), mục swappiness.
- Trong phòng tập: `man 5 fstab`, `man lsblk`, `man lvm`, `man mkswap`.
- Tệp đã xoá vẫn chiếm chỗ trên máy chủ thật: [DevOps module 01](../../../devops/modules/01-linux-terminal/README.md).
