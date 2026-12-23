# Track Linux Phase 3: phòng tập máy ảo + module 11–13 + capstone m03–m04 — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task (mỗi lúc tối đa một subagent). Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Người học làm việc với systemd, `apt`, đĩa, boot, mạng, SSH và tmux trên một máy ảo thật, kể cả cứu máy không khởi động được.

**Architecture:** `linuxkit` có thêm loại phòng `vm`, cùng giao diện với `Room` để vòng chơi, chấm, ôn lại dùng chung. Phòng máy ảo không dùng SSH: người học ngồi ở **console nối
tiếp**, bộ chấm nói chuyện với một tiến trình trong máy qua **cổng virtio-serial**. Cả hai không cần mạng, và vẫn dùng được khi máy hỏng mạng hoặc hỏng boot.

**Tech Stack:** QEMU/KVM, cloud image Debian 12 đã ghim trong `fdekit`, Python chuẩn, systemd.

**Spec:** `docs/superpowers/specs/2026-12-23-linux-track-design.md`

## Global Constraints

- Mọi điều trong Global Constraints của plan Phase 1 và Phase 2 vẫn áp dụng. Nhánh `linux-phase3`, tách từ `linux-phase2`.
- Máy ảo ≤2 GB RAM, mỗi lúc một máy. Không ra mạng. Không bao giờ gắn đĩa thật.
- Thiếu KVM hoặc máy gốc: bài máy ảo SKIP kèm cách khắc phục, bài container vẫn làm được.
- `fdekit.py` chỉ được thêm tham số tuỳ chọn; ưu tiên dùng lại hàm có sẵn (`fetch_image`, `write_seed_iso`, tiến trình canh). Sửa thì chạy lại `tests/test_fdekit.py` và một bài máy ảo FDE.
- Khác tình huống với DevOps 01 (`systemd-worker-unit`, `disk-full-deleted-files`), DevOps 04 và FDE 01–04.

## Đã thử trước khi viết plan (2026-12-23, QEMU 10.0.13, máy này)

- Console nối tiếp qua socket: đăng nhập, gõ lệnh, xem và sửa menu GRUB đều được. Cỡ màn hình mặc định 24×80, phải tự đặt bằng `stty`.
- Tiến trình chấm trong máy (`WantedBy=sysinit.target`, `DefaultDependencies=no`) trả lời được cả khi máy không có card mạng và khi đang ở **chế độ cấp cứu**.
- `fstab` trỏ tới đĩa không có thật: máy dừng ở chế độ cấp cứu sau khoảng 90 giây chờ. Bài cần rút ngắn bằng `x-systemd.device-timeout=5s` trong dòng hỏng.
- GRUB: bấm `e`, thêm `init=/bin/bash`, Ctrl-X, `mount -o remount,rw /`, `chpasswd`, `exec /sbin/init` đặt lại được mật khẩu root. Image đặt menu chờ 0 giây trong
  `/etc/default/grub.d/15_timeout.cfg`, phải đổi thành 5 giây.
- Khởi động lại mất khoảng 6 giây. Riêng lần đầu không có mạng, cloud-init chờ khoảng 2 phút: phải tắt nó trong máy gốc.
- Image có sẵn Vim, `tcpdump`, `traceroute`, `ss`. Thiếu tmux và LVM: cài lúc dựng máy gốc, khi còn mạng.

## Review Focus

1. Đóng cửa sổ, Ctrl-C, `kill -9` giữa bài: không còn tiến trình QEMU, không còn ổ đĩa tạm.
2. Người học khởi động lại hoặc tắt máy ảo trong lúc làm bài: phòng tập nối lại được, hoặc báo rõ cách `redo`.
3. Terminal nhỏ, đổi cỡ giữa chừng, thoát Vim hoặc tmux trong console: màn hình không vỡ.
4. Máy hỏng tới mức tiến trình chấm không lên: `check` báo rõ máy chưa khởi động xong, không treo.
5. Hai phòng máy ảo cùng lúc, hoặc máy thật thiếu RAM: báo trước khi mở.

---

### Task 18: Phòng tập máy ảo

**Files:** Modify `linuxkit.py`, `CONTENT_SPEC.md`, `tests/test_linuxkit.py`. Create `setup/linux/vm/` (tiến trình chấm, script dựng máy gốc), `tests/test_linuxkit_vm.py`.

**Interfaces — Produces:** `missions.yaml` nhận `room: vm` và `disks: [2, 2]` (GB) ở mức bộ bài. `VmRoom` có đủ `run`, `put`, `read`, `exists`, `shell_argv`, `request`, `reply`, `close` như `Room`, thêm `booted() -> bool`.
`prepare --vm` dựng máy gốc một lần. `review` mặc định chỉ lấy bài container, `--vm` lấy thêm.

- [ ] Test trước cho từng mục Review Focus, cộng: cùng bài mẫu chạy được ở cả hai loại phòng; không có card mạng ra ngoài; đĩa phụ hiện đúng cỡ; sáu lệnh phòng tập chạy trong console và trong tmux;
  `fstab` hỏng rồi cứu; `check` khi máy đang khởi động lại.
- [ ] Bộ bài mẫu `11/basic/01`, commit, kiểm duyệt.

### Task 19–21: Nội dung module

Các bước như "Task 4–9" của plan Phase 1, kể cả kiểm duyệt cuối mỗi task.

**Task 19: `11-services-packages`**

| Bộ | Nhiệm vụ xoay quanh |
| --- | --- |
| basic/01-xem-va-dieu-khien | `systemctl status/start/stop/enable`, dịch vụ nào hỏng, `list-units --failed` |
| basic/02-journalctl | Lọc theo dịch vụ, thời gian, mức, lần boot |
| basic/03-apt | Kho gói nằm sẵn trong máy: tìm, cài, gỡ, `purge`, gói nào chứa tệp này, giữ phiên bản |
| intermediate/01-viet-unit | Đưa một chương trình thành dịch vụ: user riêng, tự lên lại, biến môi trường; timer thay cho cron |
| advanced/01-dich-vu-chet | Dịch vụ không lên vì nhiều lý do, seed chọn lý do |

Snap và bảng đối chiếu `dnf` là lý thuyết.

**Task 20: `12-disks-boot`**

| Bộ | Nhiệm vụ xoay quanh |
| --- | --- |
| basic/01-doc-dia | `lsblk`, `df`, `du`, inode, đĩa đầy vì đâu |
| basic/02-them-dia | Phân vùng, `mkfs`, `mount`, `fstab` theo UUID, sống qua khởi động lại |
| basic/03-swap | Tệp swap, phân vùng swap, bật lâu dài |
| intermediate/01-lvm | PV, VG, LV; nới một volume đang dùng |
| advanced/01-cuu-may | `fstab` hỏng vào chế độ cấp cứu; quên mật khẩu root; cấu hình GRUB sai |

**Task 21: `13-networking-remote`** (nhiều máy giả lập bằng network namespace trong một máy ảo)

| Bộ | Nhiệm vụ xoay quanh |
| --- | --- |
| basic/01-dia-chi-duong-di | `ip addr`, `ip route`, subnet, ARP, `ping` |
| basic/02-ten-va-cong | `/etc/hosts`, `resolv.conf`, `getent`, `dig`, `ss` |
| basic/03-ssh | Khoá, `authorized_keys`, `~/.ssh/config`, `scp`, `rsync` |
| intermediate/01-tmux | Phiên, cửa sổ, khung, tách ra và nối lại |
| intermediate/02-tuong-lua | nftables: mở đúng cổng, không tự khoá mình |
| advanced/01-mang-hong | Mạng hỏng ở một tầng ngẫu nhiên; `tcpdump`, `traceroute` |

### Task 22: Capstone m03, m04 và chốt phase

- m03 "User, quyền, dịch vụ" (`after: 11-services-packages`), m04 "Đĩa, mạng, SSH" (`after: 13-networking-remote`), nội dung theo bảng ở mục 7 của spec.
- [ ] Các bước như Task 10 của Phase 1: khai báo, viết, kiểm nhiều seed, bộ kiểm track khác, app, review cả nhánh, followups.
