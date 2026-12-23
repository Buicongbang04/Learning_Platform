# Lộ trình Linux

Lộ trình này giúp bạn **thành thạo terminal và các câu lệnh Linux**: gặp một việc thì gõ được lệnh ngay, ít phải tra, tay
không rời bàn phím. Nội dung bám theo [roadmap.sh/linux](https://roadmap.sh/linux), thêm những phần người gõ terminal
hằng ngày cần mà roadmap thiếu: phím tắt, `find` và `xargs`, `jq`, tmux.

Bạn không cần biết gì trước về Linux. Máy cần có Docker, từ 4 GB RAM và 5 GB đĩa trống. Mọi bài chạy trên máy bạn, không
cần cloud.

Ở module 11–13, 15, 16 và các buổi capstone M03, M04, M06, phòng tập là một **máy ảo** nhỏ để bạn làm việc với dịch vụ, đĩa và boot. Phần này cần thêm máy chạy Linux có KVM và QEMU
(`uv run python -m linuxkit doctor` cho biết đã đủ chưa), dựng một lần bằng `uv run python -m linuxkit prepare --vm` (cần khoảng 2,5 GB RAM và 4 GB đĩa còn trống). Mỗi lần mở phòng cần khoảng 1,5 GB RAM và 1,5 GB đĩa còn trống. Máy không có KVM thì các phần khác, kể cả module 14 và M05, vẫn học bình thường.

## Học thế nào

Phần lớn việc học diễn ra trong **phòng tập**: một máy Linux nhỏ chạy trong Docker, tách hẳn khỏi máy thật. Bạn xoá nhầm
hay làm hỏng thứ gì thì chỉ hỏng phòng tập.

```mermaid
flowchart LR
    A[Đọc một phần lý thuyết] --> B[Gõ thử trong phòng tự do]
    B --> C[Làm bộ bài: 5–8 nhiệm vụ]
    C --> D[Bấm Chạy test trong app]
    D --> A
    C -. sau 1, 3, 7, 21 ngày .-> E[linuxkit review]
    E -. còn vướng .-> C
```

Chuẩn bị một lần (cần mạng, mất vài phút):

```bash
uv run python -m linuxkit doctor
uv run python -m linuxkit prepare
```

| Lệnh, gõ ở thư mục gốc của repo | Việc |
| --- | --- |
| `uv run python -m linuxkit play` | Phòng tự do để gõ thử theo lý thuyết |
| `uv run python -m linuxkit play 01/basic/01` | Làm một bộ bài; bỏ dở thì lần sau làm tiếp |
| `uv run python -m linuxkit review` | Ôn tối đa 10 nhiệm vụ tới hạn |
| `uv run python -m linuxkit stats` | Xem đã đạt gì, hay vướng ở đâu, nhanh lên bao nhiêu |

Trong phòng tập có sáu lệnh riêng: `task` xem lại đề, `check` chấm, `hint` mở gợi ý, `redo` làm lại với dữ liệu mới,
`skip` bỏ qua, `quit` lưu và thoát.

Vài điều nên biết:

- `check` nhìn **kết quả** bạn để lại, không nhìn câu lệnh. Có nhiều cách đúng, cách nào cũng được.
- Dữ liệu đổi mỗi lần chơi, nên học thuộc đáp án không có ích.
- Mở tới lời giải thì nhiệm vụ đó chưa tính là đạt. Bạn sẽ gặp lại nó khi ôn.
- Thời gian hiện ra để bạn so với chính mình. Chậm không bị trượt.
- Mỗi ngày một lượt `review` ngắn có ích hơn một buổi dài cuối tuần.

## Các module

Track có 17 module, học theo thứ tự:

| # | Module | Bạn làm được gì |
| --- | --- | --- |
| 00 | [`00-introduction`](modules/00-introduction/README.md) Làm quen với Linux và terminal | Mở phòng tập, gõ lệnh đầu tiên, đọc lỗi, tự tra `--help` |
| 01 | [`01-files-navigation`](modules/01-files-navigation/README.md) Tệp và thư mục | Đi lại, tạo, chép, đổi tên, xoá hàng loạt; glob, brace; soft link và hard link |
| 02 | [`02-shell-essentials`](modules/02-shell-essentials/README.md) Shell: biến, dấu nháy, PATH | Biến, `export`, dấu nháy, `PATH`, tự tra bằng `man`, `.bashrc`, `sudo` |
| 03 | [`03-keyboard-speed`](modules/03-keyboard-speed/README.md) Gõ nhanh: phím tắt, lịch sử, completion | Phím tắt sửa dòng lệnh, lịch sử, Tab, alias và function |
| 04 | [`04-redirects-pipes`](modules/04-redirects-pipes/README.md) Chuyển hướng và pipe | Tách và gộp kết quả với lỗi, ghép lệnh bằng pipe, `tee`, here-doc |
| 05 | [`05-find-archive`](modules/05-find-archive/README.md) Tìm và đóng gói tệp | Tìm tệp theo mọi tiêu chí, xử lý hàng loạt, đổi tên, đóng gói và nén |
| 06 | [`06-text-processing`](modules/06-text-processing/README.md) Xử lý văn bản | Lấy cột, xếp, đếm, làm sạch, nối bảng và chia tệp |
| 07 | [`07-grep-sed-awk`](modules/07-grep-sed-awk/README.md) grep, sed, awk và jq | Lọc, sửa, tính trên log và dữ liệu; đọc JSON |
| 08 | [`08-editors`](modules/08-editors/README.md) Trình soạn thảo: Vim và Nano | Sửa tệp nhanh bằng Vim, đủ dùng bằng Nano |
| 09 | [`09-permissions-users`](modules/09-permissions-users/README.md) Quyền và người dùng | Cấp đúng quyền cho đúng người, quản lý tài khoản, viết luật sudo |
| 10 | [`10-processes`](modules/10-processes/README.md) Tiến trình | Tìm và điều khiển tiến trình, chạy nền, lần ra thủ phạm làm máy chậm |
| 11 | [`11-services-packages`](modules/11-services-packages/README.md) Dịch vụ và gói phần mềm | Điều khiển và viết dịch vụ systemd, đọc journal, cài và ghim gói |
| 12 | [`12-disks-boot`](modules/12-disks-boot/README.md) Đĩa và quá trình khởi động | Thêm ổ đĩa, nới dung lượng, cứu máy không khởi động |
| 13 | [`13-networking-remote`](modules/13-networking-remote/README.md) Mạng và làm việc từ xa | Vào máy khác bằng khoá, giữ việc chạy trong tmux, mở đúng cổng, tìm chỗ mạng hỏng |
| 14 | [`14-shell-programming`](modules/14-shell-programming/README.md) Lập trình shell | Viết script nhận mọi tên tệp, báo lỗi đúng, chạy lại an toàn, và tìm lỗi trong script |
| 15 | [`15-server-review-troubleshooting`](modules/15-server-review-troubleshooting/README.md) Khám máy chủ và tìm lỗi | Khám máy lạ, đọc log đăng nhập, tìm vì sao máy chậm, chữa sự cố tận gốc |
| 16 | [`16-containers-inside`](modules/16-containers-inside/README.md) Container nhìn từ bên trong | Tự dựng container bằng lệnh, đặt trần tài nguyên, chữa container hỏng |

## Capstone

[Tiếp quản máy chủ của người cũ](capstone/README.md): sáu buổi làm việc trên hệ thống của một cửa hàng sách, không có gợi ý. Mỗi buổi làm sau một mốc của track (module 05, 08, 11, 13, 14, 16), buổi cuối là bài thi trên một máy hỏng ngẫu nhiên: `uv run python -m linuxkit play m01`.

## Sau track này

Track [DevOps](../devops/README.md) dùng lại các kỹ năng này để vận hành dịch vụ thật: module
[Linux & terminal](../devops/modules/01-linux-terminal/README.md) nói về hiệu năng và bảo mật,
module [Scripting](../devops/modules/02-scripting/README.md) nói về script an toàn cho production.
