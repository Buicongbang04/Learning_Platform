# Làm quen với Linux và terminal

Terminal là nơi bạn ra lệnh cho máy bằng chữ. Lúc đầu nó chậm hơn chuột. Khi đã quen, bạn làm được những việc mà chuột không làm nổi: đổi tên một
nghìn tệp, tìm một dòng trong log 2 GB, hay sửa một máy chủ cách bạn nửa vòng trái đất.

Module này giúp bạn mở được phòng tập, gõ những lệnh đầu tiên và đọc hiểu thông báo lỗi. Bạn chưa cần biết gì trước.

Sau module này bạn làm được:

- Phân biệt terminal, shell, kernel và bản phân phối.
- Đọc được một dòng lệnh: đâu là lệnh, đâu là tuỳ chọn, đâu là tham số.
- Nhận ra các lỗi hay gặp nhất và biết phải nhìn vào đâu.
- Tự xem `--help` để dùng một lệnh chưa gặp.

## 1. Linux gồm những lớp nào

Khi bạn gõ `ls`, có bốn thứ cùng tham gia:

```mermaid
flowchart LR
    A["Bạn"] -->|gõ phím| B["Terminal<br/>cửa sổ nhận phím, hiện chữ"]
    B --> C["Shell (Bash)<br/>đọc dòng lệnh, tìm chương trình"]
    C --> D["Chương trình ls"]
    D -->|xin danh sách tệp| E["Kernel Linux<br/>quản lý đĩa, bộ nhớ, tiến trình"]
    E --> D
    D -->|kết quả| B
```

| Lớp | Là gì | Ví dụ |
| --- | --- | --- |
| Terminal | Cửa sổ nhận phím và hiện chữ | GNOME Terminal, Windows Terminal, iTerm2 |
| Shell | Chương trình đọc dòng lệnh và chạy nó | Bash, Zsh, fish |
| Lệnh | Chương trình nhỏ, mỗi cái làm một việc | `ls`, `cp`, `grep` |
| Kernel | Phần lõi nói chuyện với phần cứng | Linux 6.x |

Bạn sẽ gặp ba shell này. Track dùng Bash; phần lớn thứ học được dùng lại ở Zsh.

| | Bash | Zsh | fish |
| --- | --- | --- | --- |
| Hay gặp ở | Mặc định trên Debian, Ubuntu, RHEL và hầu hết máy chủ | Mặc định trên macOS | Tự cài |
| Tệp cấu hình | `~/.bashrc` | `~/.zshrc` | `~/.config/fish/config.fish` |
| Dán lệnh viết cho Bash vào | Chạy được | Phần lớn chạy được, có chỗ khác | Hay hỏng, vì cú pháp riêng |
| Điểm mạnh | Hầu như máy Linux nào cũng có | Completion và giao diện tuỳ biến nhiều | Gợi ý lệnh, tô màu ngay khi cài |

**Bản phân phối** (distribution, gọi tắt là distro) là kernel Linux đóng gói cùng hàng nghìn phần mềm, một công cụ cài đặt và một
lịch phát hành. Hai họ bạn hay gặp nhất:

| | Họ Debian | Họ Red Hat |
| --- | --- | --- |
| Ví dụ | Debian, Ubuntu, Linux Mint | RHEL, Rocky, AlmaLinux, Fedora |
| Cài phần mềm bằng | `apt`, gói `.deb` | `dnf`, gói `.rpm` |
| Hay thấy ở | Máy cá nhân, máy chủ cloud, container | Doanh nghiệp, ngân hàng |

Các lệnh trong track này giống nhau ở cả hai họ, trừ phần cài phần mềm (module 11). Phòng tập dùng **Debian 12**.

macOS không phải Linux: nó có kernel riêng, và các lệnh cùng tên thường có tuỳ chọn hơi khác. Trên Windows, WSL cho bạn một Linux thật chạy
bên trong.

## 2. Mở phòng tập

Phòng tập là một máy Linux nhỏ chạy trong Docker, tách khỏi máy thật và không nối mạng. Bạn xoá nhầm thì chỉ hỏng phòng tập; mở lại là có phòng mới.

Mở terminal của máy bạn ở thư mục gốc của repo, rồi chuẩn bị một lần:

```bash
uv run python -m linuxkit doctor
uv run python -m linuxkit prepare
```

Sau đó mở phòng tự do để gõ theo các ví dụ:

```bash
uv run python -m linuxkit play
```

Bạn sẽ thấy dòng này, gọi là **dấu nhắc** (prompt):

```text
hoc@lab:~$
```

- `hoc` là tên người dùng, `lab` là tên máy.
- `~` là chỗ đang đứng. Dấu này viết tắt cho thư mục nhà của bạn, ở đây là `/home/hoc`.
- `$` nghĩa là người dùng thường. Tài khoản quản trị `root` thấy dấu `#`.

Dấu nhắc hiện ra tức là shell đang chờ lệnh. Gõ `quit` để thoát phòng tập.

Trong các ví dụ của track, dòng bắt đầu bằng `$` là lệnh để bạn gõ (đừng gõ dấu `$`), các dòng dưới là kết quả. Ví dụ của mỗi phần bắt đầu ở thư mục nhà, nên
hãy gõ `cd` trước khi sang phần mới.

## 3. Một dòng lệnh gồm những gì

```console
$ ls -l webshop
total 8
…
```

Shell tách dòng này theo dấu cách thành ba phần:

| Phần | Ở đây | Ý nghĩa |
| --- | --- | --- |
| Lệnh | `ls` | Chạy chương trình nào |
| Tuỳ chọn | `-l` | Chạy theo cách nào; bắt đầu bằng `-` hoặc `--` |
| Tham số | `webshop` | Làm trên cái gì |

- Tuỳ chọn ngắn có một dấu `-` và gộp được: `ls -l -a` giống `ls -la`.
- Tuỳ chọn dài có hai dấu `--` và viết đủ chữ: `ls --all`.
- Một số tuỳ chọn cần giá trị: `head -n 5 tep` lấy 5 dòng đầu.
- Dấu cách quan trọng: `cd..` khác `cd ..`. Chữ hoa và chữ thường cũng khác nhau: `LS` không phải `ls`.

Vài lệnh đủ để bắt đầu:

| Lệnh | Việc |
| --- | --- |
| `pwd` | In chỗ đang đứng |
| `ls` | Liệt kê tệp |
| `cd thu-muc` | Đi vào thư mục; `cd` không tham số đưa về nhà |
| `cat tep` | In nội dung tệp |
| `less tep` | Đọc tệp dài từng trang; `/chu` để tìm, `q` để thoát |
| `echo chu` | In lại chữ |
| `clear` hoặc Ctrl-L | Dọn màn hình |

```console
$ pwd
/home/hoc
$ ls
webshop
$ cd webshop
$ cat README.txt
Webshop bán sách cũ.
Thư mục này để gõ thử lệnh, làm hỏng cũng không sao.
$ echo Xin chào
Xin chào
$ echo Xin chào > chao.txt
$ cat chao.txt
Xin chào
```

Dấu `>` đưa kết quả vào tệp thay vì ra màn hình. Nó **ghi đè** nếu tệp đã có. Module 04 học kỹ phần này; bây giờ bạn chỉ cần nó để ghi câu trả lời.

## 4. Đọc lỗi

Lệnh chạy xong mà không in gì thường là đã thành công. Khi có lỗi, dòng báo lỗi gần như luôn có dạng `ai báo: ở đâu: vì sao`. Hãy đọc từ trái sang phải.

```console
$ cat khong-co.txt
cat: khong-co.txt: No such file or directory
$ cat webshop
cat: webshop: Is a directory
$ cat /etc/shadow
cat: /etc/shadow: Permission denied
$ sl
bash: sl: command not found
$ ls --mau
ls: unrecognized option '--mau'
Try 'ls --help' for more information.
$ cd..
bash: cd..: command not found
```

| Lỗi | Nghĩa | Nhìn vào đâu |
| --- | --- | --- |
| `command not found` | Shell không có lệnh tên này | Chính tả, dấu cách; hoặc phần mềm chưa cài |
| `No such file or directory` | Không có đường dẫn đúng như bạn gõ | `ls` xem tên thật, chữ hoa hay thường, đang đứng ở đâu |
| `Is a directory` | Lệnh cần tệp nhưng bạn đưa thư mục | Vào trong thư mục tìm tệp |
| `Permission denied` | Có tệp đó nhưng bạn không được phép | Quyền của tệp (module 09) |
| `unrecognized option`, `invalid option` | Lệnh có thật, tuỳ chọn thì không | `lệnh --help` |

Mỗi lệnh kết thúc còn để lại một con số gọi là **exit code**: 0 là thành công, khác 0 là có lỗi. Xem số của lệnh vừa chạy bằng `echo $?`:

```console
$ ls webshop
README.txt  anh  chao.txt  docs  nhat-ky  sach.csv
$ echo $?
0
$ ls khong-co
ls: cannot access 'khong-co': No such file or directory
$ echo $?
2
```

Vài tình huống làm người mới hoảng:

- **Dấu nhắc biến thành `>`.** Bạn mở dấu nháy mà chưa đóng, nên shell chờ gõ tiếp. Bấm Ctrl-C để bỏ dòng đó.
- **Lệnh chạy mãi không dừng.** Ctrl-C để ngắt.
- **Màn hình đầy chữ và gõ không ra lệnh.** Bạn đang ở trong một chương trình như `less` hay `man`. Bấm `q`.
- **Lỡ mở Vim.** Bấm Esc, gõ `:q!` rồi Enter.

## 5. Tự hỏi máy

Không ai nhớ hết tuỳ chọn. Người giỏi là người tra nhanh.

- `lệnh --help` in cách dùng ngắn gọn.
- `man lệnh` mở tài liệu đầy đủ, đọc như trong `less`.
- `type lệnh` cho biết shell sẽ chạy cái gì khi bạn gõ tên đó.

```console
$ type ls
ls is aliased to `ls --color=auto'
$ type cat
cat is hashed (/usr/bin/cat)
$ type cd
cd is a shell builtin
```

`cat` là một tệp chương trình trên đĩa. `cd` là **builtin**, nằm sẵn trong Bash. `ls` ở đây là một alias: Bash tự thêm tuỳ chọn tô màu.

Hỏi về chính cái máy:

| Câu hỏi | Lệnh |
| --- | --- |
| Bản phân phối nào, bản mấy | `cat /etc/os-release` |
| Kernel bản nào, kiến trúc gì | `uname -r`, `uname -m` |
| Tên máy | `hostname` |
| Tôi là ai, thuộc nhóm nào | `whoami`, `id` |

```console
$ cat /etc/os-release
…
$ id
uid=1000(hoc) gid=1000(hoc) groups=1000(hoc)
```

Trong container, kernel là của máy thật còn bản phân phối là của container. Vì vậy `uname -r` ở phòng tập ra kernel của máy bạn. Nếu bạn dùng
macOS hay Windows thì đó là kernel của máy ảo Linux mà Docker chạy ngầm.

## 6. Cách luyện để nhớ lâu

```mermaid
flowchart LR
    A["Đọc một phần<br/>10 phút"] --> B["Gõ lại ví dụ<br/>phòng tự do"]
    B --> C["Làm bộ bài"]
    C -->|check trượt| D["Đọc câu báo, thử lại"]
    D --> C
    C -->|đạt| E["Ôn sau 1, 3, 7, 21 ngày"]
```

- **Gõ tay, đừng chép dán.** Mục tiêu là ngón tay nhớ lệnh.
- **Thử trước khi `hint`.** Gợi ý mở dần từ nhẹ tới lời giải. Mở lời giải thì nhiệm vụ chưa tính là đạt và sẽ quay lại khi ôn.
- **Ôn đều.** Mỗi ngày chạy `uv run python -m linuxkit review`. Mỗi lượt tối đa 10 nhiệm vụ.
- **Đừng để ý đồng hồ quá sớm.** Chậm không bị trượt. Đúng trước, nhanh tự tới sau.
- **Dùng thật.** Mỗi ngày chọn một việc bạn vẫn làm bằng chuột và làm nó trong terminal.

Lệnh riêng của phòng tập:

| Lệnh | Việc |
| --- | --- |
| `task` | Xem lại đề |
| `check` | Chấm nhiệm vụ đang làm |
| `hint` | Mở gợi ý tiếp theo |
| `redo` | Làm lại từ đầu với dữ liệu mới |
| `skip` | Bỏ qua, sang nhiệm vụ sau |
| `quit` | Lưu và thoát |

## 7. Bảng tra nhanh

| Muốn | Gõ |
| --- | --- |
| Đang ở đâu, có gì quanh đây | `pwd`, `ls` |
| Vào thư mục, về nhà | `cd ten`, `cd` |
| Đọc tệp ngắn, tệp dài | `cat tep`, `less tep` |
| Ghi một dòng vào tệp | `echo chu > tep` |
| Xem cách dùng một lệnh | `lệnh --help`, `man lệnh` |
| Lệnh này là gì, ở đâu | `type lệnh` |
| Lệnh vừa rồi có thành công không | `echo $?` |
| Ngắt lệnh đang chạy | Ctrl-C |
| Thoát `less`, `man` | `q` |
| Gọi lại lệnh trước | Mũi tên lên |
| Điền nốt tên | Tab |
| Dọn màn hình | Ctrl-L |

## 8. Tài liệu tham khảo

- [The Linux Command Line](https://linuxcommand.org/tlcl.php), William Shotts: sách miễn phí, hợp để đọc song song với track này.
- [GNU Coreutils Manual](https://www.gnu.org/software/coreutils/manual/coreutils.html).
- [Debian Reference](https://www.debian.org/doc/manuals/debian-reference/), chương 1.
- [os-release(5)](https://www.freedesktop.org/software/systemd/man/latest/os-release.html).
- [roadmap.sh/linux](https://roadmap.sh/linux).
