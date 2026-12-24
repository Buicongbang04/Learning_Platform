# Thiết kế: track Linux

Ngày: 2026-12-23. Nguồn: [roadmap.sh/linux](https://roadmap.sh/linux) (bản PDF ở `roadmap/linux.pdf`).
Trạng thái: người học đã duyệt ngày 2026-12-23. Plan Phase 1: `docs/superpowers/plans/2026-12-23-linux-phase1.md`.

## 1. Mục đích và lý do

Người học muốn **thành thạo việc điều khiển terminal và các câu lệnh**. Đích là phản xạ: gặp một việc thì gõ được
lệnh đúng ngay, ít phải tra, tay không rời bàn phím. Đây không phải khoá quản trị hệ thống.

Các track khác chấm bằng tệp người học viết trong khung soạn của app. Cách đó không luyện được gõ lệnh, phím tắt, Vim
hay tmux. Vì vậy track này có một **phòng tập trong terminal thật** (`linuxkit`), và mọi bài thực hành diễn ra ở đó.

**Học xong, người học làm được:**

- Di chuyển, tìm, sửa, gom, đổi tên hàng loạt tệp mà không cần trình quản lý tệp.
- Trả lời câu hỏi về một log lạ bằng một dòng lệnh ghép từ `grep`, `awk`, `sort`, `uniq`.
- Sửa tệp bằng Vim, giữ nhiều phiên làm việc bằng tmux, làm việc trên máy khác qua SSH.
- Vào một máy Linux lạ và tìm ra vì sao dịch vụ chết, đĩa đầy hay mạng hỏng.
- Tự tra được lệnh chưa biết bằng `man`, `--help`, `apropos`.

Người học đọc tiếng Việt, giữ thuật ngữ tiếng Anh.

## 2. Mục tiêu, ngoài phạm vi, điều cấm

**Mục tiêu**

- Track `linux`, `status: "active"`, `order: 7` (số còn trống), đúng `CONTENT_SPEC.md`.
- Phủ mọi mục trong PDF roadmap (bảng đối chiếu ở mục 6).
- Thêm phần roadmap thiếu mà người gõ terminal hằng ngày cần (★ ở mục 5): phím tắt, tmux, `find`/`xargs`, `sed`, `jq`.
- Luyện nhiều lượt ngắn và ôn lại chỗ hay sai, thay vì ít bài dài.
- Chạy trọn trên máy bình thường, không tốn tiền. Sau khi tải image một lần thì chạy không cần mạng.

**Ngoài phạm vi**

- Nhúng terminal vào app (người học chọn terminal thật; sau này có thể làm thêm trên nền `linuxkit`).
- Quản trị chuyên sâu: SELinux/AppArmor, RAID, NFS, kernel module, tuning kernel, dựng mail/DNS server.
- Zsh, Fish: chỉ có bảng so sánh. Shell chính là Bash.
- Snap, họ RHEL (`dnf`, `rpm`): lý thuyết và bảng đối chiếu với `apt`, không có bài bắt buộc.
- Docker chuyên sâu: đã có ở DevOps module 06.

**Điều cấm (làm vậy là hỏng dù chạy được)**

- Chấm bằng cách so chuỗi lệnh người học gõ. Chấm **trạng thái và kết quả**; cách gõ nào đúng cũng đạt. Bài dạy riêng một công cụ
  (Vim, Nano, tmux) thì giới hạn bằng phòng tập, xem mục 4.3.
- Nhiệm vụ chỉ có một đáp án cố định để học vẹt. Dữ liệu sinh theo seed, lần chơi lại khác lần trước.
- Phòng tập đọc hay ghi thư mục nhà, `~/.bashrc`, `~/.ssh`, dịch vụ hay đĩa của máy thật.
- Bài cần `sudo` trên máy thật, cloud, hay mạng lúc làm bài.
- Coi chậm là trượt. Thời gian chỉ để người học tự so với mình.
- Chép lại bài của DevOps 01, 02, 04 và FDE 01–04, tức là cùng tình huống và cùng sản phẩm phải nộp. Trùng chủ đề (quyền, signal,
  systemd, đĩa đầy) thì được, vì roadmap yêu cầu, nhưng phải khác tình huống.
- Phá vỡ track khác hoặc app.

## 3. Các hướng đã cân nhắc

| Hướng | Được | Mất |
| --- | --- | --- |
| A. Viết lệnh vào tệp `.sh`, bấm Run tests như track cũ | Ít việc nhất, đồng bộ | Không luyện được phản xạ, phím tắt, Vim, tmux |
| **B. Phòng tập trong terminal thật** (người học chọn) | Gõ trong đúng môi trường sẽ dùng khi đi làm | Phải viết `linuxkit`; luyện ở cửa sổ cạnh app |
| C. Nhúng terminal vào app | Trải nghiệm như B, ngay trên trình duyệt | Sửa app, thêm thư viện, mở shell qua web nên phải làm kỹ bảo mật |

## 4. Phòng tập `linuxkit`

### 4.1 Người học thấy gì

```text
$ uv run python -m linuxkit play 06/basic/01
Bộ bài: Cắt cột và đếm (6 nhiệm vụ). Lệnh trong phòng tập: task, check, hint, redo, skip, quit

[1/6] muon-sach.csv có cột 3 là tên sách. Ghi vào top.txt tên 3 cuốn được mượn nhiều nhất, nhiều nhất đứng trước.
hoc@lab:~$ cut -d, -f3 muon-sach.csv | sort | uniq -c | sort -rn | head -3 | sed 's/^ *[0-9]* //' > top.txt
hoc@lab:~$ check
✔ Đạt sau 48 giây, không dùng gợi ý.

[2/6] ...
```

| Lệnh trên máy thật | Việc |
| --- | --- |
| `linuxkit doctor` | Kiểm Docker, KVM, RAM, đĩa; nói thiếu gì và cách cài |
| `linuxkit prepare` | Dựng image và máy ảo một lần (cần mạng) |
| `linuxkit play <bài>` | Mở phòng tập; bỏ dở thì lần sau vào lại nhiệm vụ đang làm, cảnh dựng mới |
| `linuxkit review` | Ôn khoảng 10 nhiệm vụ tới hạn từ các bài đã làm |
| `linuxkit stats` | Bài đã đạt, nhiệm vụ hay sai, thời gian của chính mình qua các lần |
| `linuxkit leftovers`, `clean` | Liệt kê, dọn phòng tập còn sót |

Trong phòng tập: `task` in lại đề, `check` chấm, `hint` mở dần gợi ý rồi tới lời giải, `redo` dựng lại nhiệm vụ hiện tại,
`skip` sang nhiệm vụ sau, `quit` thoát và lưu. Tên lệnh không được trùng lệnh Linux (vì vậy dùng
`redo`, không dùng `reset`: `reset` là lệnh thật để cứu terminal bị vỡ chữ).

### 4.2 Hai loại phòng tập

| | Container | Máy ảo |
| --- | --- | --- |
| Dùng cho | Module 00–10, 14 và phần lớn nhiệm vụ | Module 11–13, 15, 16, capstone: systemd, đĩa, boot, mạng, cgroups |
| Dựng bằng | Docker, image Debian 12 tự dựng | QEMU/KVM qua `fdekit`, cloud image Debian 12 đã ghim checksum |
| Mở mất | Thử với Debian 13: khoảng 0,3 giây | Vài chục giây |
| Thiếu công cụ | Báo cách cài Docker | Bài máy ảo SKIP, bài container vẫn làm được |

- Hai loại cùng Debian 12 để lệnh cho kết quả giống nhau. Image có đủ trang `man`, Vim, Nano, tmux, `jq`, `strace`, `lsof`;
  gói ghim phiên bản. Thêm một kho `apt` nhỏ nằm sẵn trong image để tập cài gói không cần mạng.
- Container: `--network none`, không mount gì ngoài thư mục trao đổi của phiên, giới hạn RAM và số tiến trình. Thư mục nhà là tmpfs có
  trần dung lượng; Docker trên ổ ext4 không giới hạn được phần còn lại, nên phần đó chỉ được dọn khi thoát.
  Người học là user thường tên `hoc`. Module cần `sudo` thì bật `sudo` bên trong container, không dùng `--privileged`.
- Máy ảo: không ra mạng. Bài đĩa dùng đĩa ảo phụ, không bao giờ gắn đĩa thật.
- Thoát phòng tập, đóng cửa sổ, Ctrl-C hay `linuxkit` bị kill đều phải dọn container và máy ảo của phiên đó.

### 4.3 Nhiệm vụ và cách chấm

Mỗi bài trong app là một **bộ bài** gồm 5–8 nhiệm vụ. Trong `exercises/<level>/<slug>/` có `missions.yaml` cùng script dựng
cảnh và script chấm; lời giải nằm trong `solutions/`.

- **Dựng cảnh** nhận seed, tạo tệp, tiến trình hay lỗi. Cùng seed thì cùng cảnh.
- **Chấm** chạy phía ngoài shell của người học, đọc tệp, quyền, tiến trình, dịch vụ. `check` gửi kèm thư mục đang đứng, biến môi
  trường và alias của shell, để chấm được cả `cd`, `export`, `alias`.
- Chấm trượt phải nói **sai ở đâu** ("top.txt có 3 dòng nhưng dòng 2 và 3 bị đảo"), không nói cách sửa.
- **Vim, Nano, tmux**: phòng tập của bộ bài chỉ để lại công cụ đang dạy (bỏ editor khác, `sed -i`, Python, Perl), để không đi đường
  vòng. Người cố tình vẫn lách được qua redirect; chấp nhận.
- **Phím tắt của Bash**: máy không biết chắc người học bấm phím nào, nên chỉ chấm kết quả. Nhiệm vụ được dựng sao cho gõ lại từ đầu
  thì rất lâu (dòng lệnh dài, sai một chỗ). Số phím của Vim (`vim -W`) và Bash in ra để so với lời giải, chỉ để tham khảo.
- **Gợi ý** 2–3 mức. Mở tới lời giải thì nhiệm vụ vẫn đi tiếp được nhưng tính là chưa đạt và sẽ quay lại trong `review`.

**Ôn lại:**

- Đạt không cần gợi ý thì hẹn lần sau ở 1, 3, 7, rồi 21 ngày. Đạt nhờ gợi ý thì giữ nguyên khoảng cách cũ. Sai hay xem lời giải thì về
  1 ngày. Qua mốc 21 ngày thì thôi hẹn.
- Mỗi lượt khoảng 10 nhiệm vụ, seed mới. Nhiều hơn thì ưu tiên nhiệm vụ hay sai, rồi tới nhiệm vụ quá hạn lâu nhất; phần dư để lượt sau,
  không cộng dồn thành nợ.
- Mặc định chỉ lấy nhiệm vụ container cho nhanh; `--vm` mới lấy thêm nhiệm vụ máy ảo.
- Ôn trượt không làm mất trạng thái đã đạt của bộ bài trong app.

### 4.4 Nối với app

- Kết quả lưu ở `.linux-lab/results.json` (không commit).
- Trang bài trong app có đề, gợi ý và lệnh `play` kèm nút chép. Làm xong thì bấm **Run tests**: test đọc kết quả, đạt khi mọi nhiệm vụ
  của bộ bài đã từng đạt; chưa đạt thì in nhiệm vụ còn thiếu và lệnh để làm tiếp. Không phải sửa app.
- Người học tự sửa được tệp kết quả. Chấp nhận, vì đây là tự học.
- `SOLUTION=1` (dành cho người viết bài): gõ lời giải mẫu vào phòng tập mới qua pty, đòi mọi nhiệm vụ đạt; đồng thời đòi mọi nhiệm vụ
  **chưa** đạt khi chưa làm gì. Chạy với ít nhất 3 seed. App không bao giờ chạy đường này nên
  không bị giới hạn 300 giây; mỗi nhiệm vụ máy ảo dùng một máy mới, chấp nhận chạy lâu.
- Milestone capstone: app chỉ có nút đánh dấu tay. `linuxkit play m01` chấm trong terminal, đạt rồi người học tự đánh dấu trong app.
- Người học bỏ bài máy ảo vì máy không có KVM thì test SKIP kèm lý do.

## 5. Danh sách module

| # | id | Nội dung | Phòng tập |
| --- | --- | --- | --- |
| 00 | `00-introduction` | Terminal, shell, kernel, distro là gì; mở phòng tập; cách luyện và ôn | Container |
| 01 | `01-files-navigation` | Cây thư mục, `cd`/`ls`, tạo, chép, đổi tên, xoá; glob, brace; soft link, hard link | Container |
| 02 | `02-shell-essentials` | `PATH`, `type`, biến môi trường, quoting, expansion, `man`/`help`/`apropos`, `sudo`, `.bashrc` | Container |
| 03 | `03-keyboard-speed` ★ | Phím tắt sửa dòng lệnh, lịch sử (Ctrl-R, `!!`, `!$`), completion, alias, function | Container |
| 04 | `04-redirects-pipes` | stdin/stdout/stderr, `>`, `>>`, `2>&1`, pipe, `tee`, here-doc, process substitution | Container |
| 05 | `05-find-archive` ★ | `find`, `xargs`, đổi tên hàng loạt, `tar`, `gzip`, `xz`, `zip` | Container |
| 06 | `06-text-processing` | `cut paste sort tr head tail join split nl wc expand unexpand uniq` | Container |
| 07 | `07-grep-sed-awk` | Regex, `grep`, `sed`, `awk`, thêm `jq` ★ | Container |
| 08 | `08-editors` | Vim (trọng tâm: motion, operator, text object, tìm thay, macro), Nano | Container |
| 09 | `09-permissions-users` | `chmod`, `chown`, umask, setuid/setgid/sticky, user, group, `sudoers` | Container |
| 10 | `10-processes` | Liệt kê, tìm, signal, kill, `nice`, fork, fg/bg, `nohup` | Container |
| 11 | `11-services-packages` | systemd: viết, bật, xem dịch vụ, `journalctl`; `apt`, kho gói; Snap (lý thuyết) | Máy ảo |
| 12 | `12-disks-boot` | Inode, filesystem, mount, `fstab`, thêm đĩa, LVM, swap; quá trình boot, GRUB, cứu máy không lên | Máy ảo |
| 13 | `13-networking-remote` | TCP/IP, subnet, ARP, DHCP, route, DNS, netfilter; `ss`, `ping`, `traceroute`, `tcpdump`; SSH, `scp`, `rsync`; tmux ★ | Máy ảo |
| 14 | `14-shell-programming` | Biến, literal, điều kiện, vòng lặp, hàm, debug (`bash -x`, `shellcheck`) | Container |
| 15 | `15-server-review-troubleshooting` | Uptime và load, auth log, dịch vụ, RAM, đĩa; quy trình tìm lỗi | Máy ảo |
| 16 | `16-containers-inside` | ulimit, cgroup, namespace; tự tay dựng một "container" bằng lệnh; Docker làm gì hộ bạn | Máy ảo |

- Mỗi module: 5–8 phần lý thuyết ngắn, mỗi phần kết bằng vài lệnh để gõ thử trong phòng tập; ≥2 sơ đồ mermaid; một **bảng tra nhanh** cuối
  bài; `interview.md` ≥12 câu.
- Mỗi module 4–6 bộ bài: 2–3 Basic, 1–2 Intermediate, 1 Advanced. Cả track khoảng 85 bộ bài, 500 nhiệm vụ.
- Bộ Advanced cũng tự chấm. Đề chỉ nêu kết quả cần có, không nhắc tên lệnh.
- Phần trùng DevOps 01, 02, 04: track này dạy từ gốc và luyện tay; phần vận hành production thì trỏ link sang DevOps.

## 6. Đối chiếu roadmap

| Nhóm trong PDF | Module |
| --- | --- |
| Navigation Basics (Basic Commands, Moving, Creating & Deleting, Directory Hierarchy) | 01 |
| Editing Files (Vim, Nano) | 08 |
| Shell and Other Basics (Command Path, Environment Variables, Command Help, Redirects, Super User) | 02, 04 |
| Working with Files (Permissions, Archiving, Copying and Renaming, Soft/Hard Links) | 01, 05, 09 |
| Text Processing (stdout/stdin/stderr, pipe, tee và các lệnh text) | 04, 06, 07 |
| Server Review (Uptime and Load, Authentication Logs, Services Running, Available Memory / Disk) | 15 |
| Process Management | 10 |
| User Management | 09 |
| Service Management (systemd) | 11 |
| Package Management (Repositories, Snap, Finding & Installing, Listing, Install/Remove/Upgrade) | 11 |
| Disks and Filesystems (Inodes, Filesystems, Mounts, Adding Disks, Swap, LVM) | 12 |
| Booting Linux (Logs, Boot Loaders) | 12 |
| Networking (TCP/IP, Subnetting, Ethernet & arp/rarp, DHCP, IP Routing, DNS, Netfilter, SSH, File Transfer) | 13 |
| Shell Programming (Literals, Variables, Loops, Conditionals, Debugging) | 14 |
| Troubleshooting (ICMP, ping, traceroute, netstat, Packet Analysis) | 13, 15 |
| Containerization (ulimits, cgroups, Container Runtime, Docker) | 16 |

## 7. Capstone: tiếp quản máy chủ

Người học tiếp quản hệ thống web shop nhỏ do "người cũ" để lại và làm mọi việc bằng terminal, không gợi ý. Đề nêu kết quả, không nêu lệnh.
Mỗi milestone bắt đầu từ một máy dựng sẵn ở trạng thái đúng của các bước trước, không nối tiếp máy người học đã sửa. Nhờ vậy lỡ
tay làm hỏng thì chỉ cần chơi lại milestone đó.

| M | Sau module | Nội dung |
| --- | --- | --- |
| m01 | 05 | Dọn thư mục dự án lộn xộn: tìm, đổi tên hàng loạt, nén, lưu trữ (container) |
| m02 | 08 | Điều tra access log và sửa cấu hình bằng Vim (container) |
| m03 | 11 | Tạo user, đặt quyền, đưa ứng dụng thành dịch vụ systemd |
| m04 | 13 | Thêm đĩa, chuyển dữ liệu, mở đúng cổng, vào bằng SSH key |
| m05 | 14 | Viết script backup và kiểm tra sức khoẻ máy |
| m06 | 16 | **Bài thi cuối**: máy hỏng ngẫu nhiên theo seed, tìm và sửa 5 sự cố; thi lại ra sự cố khác |

## 8. Ràng buộc kỹ thuật

- `linuxkit.py` ở gốc repo, test ở `tests/test_linuxkit.py`; validator `tests/test_linux_track.py` theo mẫu `tests/test_fde_track.py`.
- Không sửa `testkit.py`, `mlopskit.py`, `llmkit.py`, `setup/docker-compose.yml`.
- **`fdekit.py` được thêm tham số tuỳ chọn**, vì `vm()` hiện không gắn được đĩa phụ và console chỉ ghi ra tệp, trong khi module 12 cần
  cả hai (thao tác GRUB qua console). Mặc định giữ nguyên hành vi cũ. Sửa xong chạy lại test của `fdekit` và một bài máy ảo FDE.
- **Rủi ro kỹ thuật lớn nhất: bài làm hỏng boot hoặc mạng.** `fdekit` điều khiển máy qua SSH, nên khi máy không lên hay mất mạng thì
  không chấm được. Người học và bộ chấm cần đường console riêng, cùng user có mật khẩu đăng nhập console, thứ `fdekit` chưa cho đặt.
  Đầu Phase 3 thử việc này trước. Không làm được thì phần cứu máy trong module 12 chuyển thành lý thuyết cộng bài sửa `fstab` và cấu
  hình GRUB trên máy vẫn chạy, và báo người học trước khi viết tiếp.
- Máy ảo ≤2 GB RAM, mỗi lúc một máy. Lệnh nặng khi xây chạy bằng `nice -n 15`.
- Một lượt test của app bị cắt ở 300 giây. Phía người học, test chỉ đọc kết quả nên nhanh.
- Python 3.12, `uv`, không thêm dependency nếu thư viện chuẩn làm được. Code không có comment inline.
- Chỉ dùng log và dữ liệu tự sinh; không cần tải dữ liệu thật.
- Chỉ dùng Opus để dựng và review; mỗi lúc tối đa một subagent.

## 9. Cách giao

Worktree `../DataScience-linux`. Mỗi phase một nhánh và một PR do người học merge. Sau mỗi task trong plan thì báo và chờ người học cho đi tiếp.

1. **Phase 1**: `linuxkit` với phòng tập container, `play`, `check`, `review`, `stats`; module 00–05; m01. Học được ngay sau phase này.
2. **Phase 2**: module 06–10; m02.
3. **Phase 3**: thử đường console, rồi phòng tập máy ảo; module 11–13; m03, m04.
4. **Phase 4**: module 14–16; m05, m06.

Đầu Phase 1 làm **một bộ bài mẫu của module 01** trước, để người học chơi thử và chỉnh cảm giác trước khi viết hàng loạt.

## 10. Để builder quyết

Cách `check` trao đổi với tiến trình ngoài; định dạng chi tiết của `missions.yaml`; tên và nội dung từng nhiệm vụ; phiên bản gói; cách giả
lập mạng nhiều máy trong một máy ảo (network namespace); màu sắc và bố cục in ra terminal.
