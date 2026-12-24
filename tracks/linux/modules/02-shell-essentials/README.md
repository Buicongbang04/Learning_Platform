# Shell: biến, dấu nháy, PATH và tự tra cứu

Bạn gõ một dòng, Bash biến đổi dòng đó rồi mới chạy lệnh. Phần lớn lỗi khó hiểu của người mới nằm ở bước biến đổi này: dấu cách tách nhầm tham số, `$` bị thay mất, hay shell chạy
một chương trình khác với chương trình bạn nghĩ.

Mở phòng tự do bằng `uv run python -m linuxkit play` và gõ theo các ví dụ. Ví dụ của mỗi phần bắt đầu ở thư mục nhà, nên hãy gõ `cd` trước khi sang phần mới.

Sau module này bạn làm được:

- Đoán trước Bash sẽ biến một dòng lệnh thành gì, và chọn đúng loại nháy.
- Đưa biến cho chương trình con bằng `export`.
- Giải thích vì sao gõ một tên thì chạy đúng tệp đó, và sửa khi `PATH` hỏng.
- Tra được tuỳ chọn hay tên lệnh chưa biết ngay trên máy.
- Cấu hình shell bằng `.bashrc` mà không tự khoá mình ở ngoài.
- Dùng `sudo` đúng chỗ.

## 1. Biến và việc thay thế

Gán biến viết liền, không có dấu cách quanh dấu `=`. Lấy giá trị bằng `$ten` hoặc `${ten}`.

```console
$ sach="Số đỏ"
$ echo $sach
Số đỏ
$ echo "Cuốn $sach còn 3 bản"
Cuốn Số đỏ còn 3 bản
$ sach = "Tắt đèn"
bash: sach: command not found
```

Dòng cuối lỗi vì Bash thấy ba chữ cách nhau, nên coi `sach` là tên lệnh.

`${ten}` cần thiết khi chữ đi liền sau tên biến, vì Bash lấy tên dài nhất có thể:

```console
$ ma=kho7
$ echo $ma_cu

$ echo ${ma}_cu
kho7_cu
```

Biến chưa đặt được thay bằng chuỗi rỗng, không báo lỗi. Vì vậy dòng đầu in ra dòng trống.

**Thay thế lệnh** `$(lệnh)` đặt kết quả của lệnh vào giữa dòng:

```console
$ echo "Hôm nay có $(ls webshop/anh | wc -l) ảnh"
Hôm nay có 3 ảnh
$ touch "ghi-chu-$(date +%F).txt"
$ rm ghi-chu-*.txt
```

(`| wc -l` đếm số dòng, học ở module 04.) Cách viết cũ là dấu huyền `` `lệnh` ``. Bạn sẽ gặp trong script cũ; khi viết mới hãy dùng `$(...)` vì nó lồng nhau được.

Tính số nguyên bằng `$(( ))`:

```console
$ echo $((45000 * 3))
135000
```

## 2. Dấu nháy quyết định điều gì được thay

Trước khi chạy lệnh, Bash lần lượt: viết brace ra, thay biến và lệnh, **tách kết quả theo dấu cách**, thay glob, rồi bỏ dấu nháy.

```mermaid
flowchart LR
    A["Dòng bạn gõ"] --> B["Brace<br/>{a,b}"]
    B --> C["Biến, lệnh<br/>$x $(...)"]
    C --> D["Tách theo<br/>dấu cách"]
    D --> E["Glob<br/>*.txt"]
    E --> F["Bỏ nháy,<br/>chạy lệnh"]
```

Dấu nháy tắt bớt các bước đó:

| Viết | `$x`, `$(...)` | Tách ở dấu cách, glob | Dùng khi |
| --- | --- | --- | --- |
| `$x` | Thay | Có | Hiếm khi đúng ý bạn |
| `"$x"` | Thay | Không | Gần như luôn luôn |
| `'$x'` | Không | Không | Cần giữ nguyên từng ký tự |
| `\$` | Không, cho một ký tự | | Thoát đúng một ký tự |

```console
$ gia=5
$ echo "Giá $gia"
Giá 5
$ echo 'Giá $gia'
Giá $gia
$ echo "Giá \$5"
Giá $5
```

Quên nháy quanh biến là lỗi phổ biến nhất khi dùng shell:

```console
$ tep="webshop/docs/giao hang.md"
$ cat $tep
cat: webshop/docs/giao: No such file or directory
cat: hang.md: No such file or directory
$ cat "$tep"
Giao hàng 2 đến 4 ngày.
```

Không có nháy, `cat` nhận hai tham số. **Hãy tập thói quen luôn viết `"$ten"`.**

Muốn xem lệnh thật sự nhận những tham số nào, cho `printf` in mỗi tham số trong một cặp ngoặc:

```console
$ printf '[%s]\n' $tep
[webshop/docs/giao]
[hang.md]
$ printf '[%s]\n' "$tep"
[webshop/docs/giao hang.md]
```

## 3. Biến môi trường

Biến thường chỉ shell hiện tại biết. **Biến môi trường** được chép cho mọi chương trình con mà shell chạy. `export` biến loại này thành loại kia.

```console
$ mon=pho
$ bash -c 'echo "con thấy: [$mon]"'
con thấy: []
$ export mon
$ bash -c 'echo "con thấy: [$mon]"'
con thấy: [pho]
```

Chương trình con nhận **bản sao**. Nó đổi biến của mình thì cha không hay biết. Vì thế một script không thể đổi thư mục hay biến của shell đã gọi nó, trừ khi bạn chạy bằng `source`.

Đặt biến cho đúng một lần chạy: viết phép gán ngay trước lệnh.

```console
$ LC_ALL=C ls webshop/khong-co
ls: cannot access 'webshop/khong-co': No such file or directory
$ mon=bun bash -c 'echo $mon'
bun
$ echo $mon
pho
```

| Biến | Ý nghĩa |
| --- | --- |
| `HOME`, `USER`, `PWD` | Thư mục nhà, tên người dùng, chỗ đang đứng |
| `PATH` | Các thư mục để tìm lệnh |
| `EDITOR` | Trình soạn thảo mà các lệnh khác mở hộ bạn |
| `LANG`, `LC_ALL` | Ngôn ngữ, cách sắp xếp và định dạng |

`env` in mọi biến môi trường, `printenv TEN` in một biến. Đừng đưa mật khẩu lên dòng lệnh: nó nằm lại trong lịch sử, và người khác trên máy có thể thấy qua danh sách tiến trình.

## 4. PATH: shell tìm lệnh ở đâu

Khi bạn gõ một tên, Bash hỏi theo thứ tự:

```mermaid
flowchart TD
    A["Bạn gõ: ten"] --> B{"Có dấu / trong tên?"}
    B -->|có| Z["Chạy thẳng tệp đó"]
    B -->|không| C{"Alias?"}
    C -->|không| D{"Function?"}
    D -->|không| E{"Builtin?"}
    E -->|không| F["Dò PATH từ trái sang phải,<br/>lấy tệp đầu tiên"]
    F -->|không thấy| G["command not found"]
```

```console
$ echo $PATH
/usr/local/bin:/usr/bin:/bin:/usr/local/games:/usr/games
$ type -a echo
echo is a shell builtin
echo is /usr/bin/echo
echo is /bin/echo
$ type ls
ls is aliased to `ls --color=auto'
```

`type -a` liệt kê mọi ứng viên theo thứ tự ưu tiên. `echo` vừa là builtin vừa có tệp; Bash dùng builtin.

Ba hệ quả hay gặp:

- **Chỗ đang đứng không nằm trong PATH.** Chạy script ở đây phải viết `./script`. Nếu thư mục hiện hành nằm trong PATH, ai đó đặt một tệp tên `ls` trong thư mục chung là bạn chạy nhầm nó.
- **Thư mục đứng trước thắng.** Muốn ưu tiên bản của mình thì đặt ở đầu: `PATH=~/bin:$PATH`. Chỉ muốn thêm thì đặt ở cuối.
- **Quên `$PATH` cũ thì mất hết lệnh.** Sửa bằng cách gán lại, vì phép gán không cần chương trình nào.

```console
$ cu=$PATH
$ PATH=/khong/co
$ ls
bash: ls: command not found
$ PATH=$cu
$ ls
webshop
```

Để một script thành lệnh của riêng bạn: đặt vào `~/bin`, cho phép chạy bằng `chmod +x`, và thêm `~/bin` vào `PATH`.

## 5. Tự tra cứu

| Bạn có | Dùng |
| --- | --- |
| Tên lệnh, cần nhắc nhanh | `lệnh --help` |
| Tên lệnh, cần đọc kỹ | `man lệnh` |
| Tên builtin (`cd`, `export`, `read`) | `help lệnh` |
| Chỉ biết việc cần làm | `apropos từ-khoá` |
| Muốn biết tên này là gì | `type`, `whatis` |

```console
$ apropos "reverse"
col (1)              - filter reverse line feeds from input
rev (1)              - reverse lines characterwise
tac (1)              - concatenate and print files in reverse
$ whatis passwd
passwd (1)           - change user password
passwd (5)           - the password file
$ help pwd
pwd: pwd [-LP]
    Print the name of the current working directory.
    
    Options:
      -L	print the value of $PWD if it names the current working
    		directory
      -P	print the physical directory, without any symbolic links
    
    By default, `pwd' behaves as if `-L' were specified.
    
    Exit Status:
    Returns 0 unless an invalid option is given or the current directory
    cannot be read.
```

`man` mở trong `less`. Bốn phím đủ dùng: `/chu` tìm xuống, `n` tới chỗ khớp kế tiếp, `g` về đầu, `q` thoát. Muốn tìm mô tả của tuỳ chọn `-r`, gõ `/^ *-r`: dấu `^` là đầu dòng, nên
bạn tới thẳng chỗ định nghĩa thay vì mọi chỗ nhắc tới.

Trang man chia theo chương. Cùng một tên có thể ở nhiều chương: `man 1 passwd` là lệnh đổi mật khẩu, `man 5 passwd` là định dạng tệp `/etc/passwd`.

| Chương | Nội dung |
| --- | --- |
| 1 | Lệnh người dùng |
| 5 | Định dạng tệp cấu hình |
| 7 | Chủ đề chung (`man 7 glob`) |
| 8 | Lệnh quản trị |

Đọc dòng cú pháp: `[...]` là tuỳ chọn, `...` là lặp lại được, chữ gạch chân hoặc viết hoa là chỗ bạn điền giá trị, `|` là chọn một.

## 6. Tệp khởi động: .bashrc và .profile

Những gì bạn gõ (biến, alias, PATH) mất khi đóng shell. Muốn giữ thì ghi vào tệp khởi động.

| Cách mở shell | Bash đọc |
| --- | --- |
| Đăng nhập (SSH, console, `bash -l`) | `/etc/profile`, rồi **tệp đầu tiên có mặt** trong `~/.bash_profile`, `~/.bash_login`, `~/.profile` |
| Shell tương tác khác (mở tab mới, gõ `bash`) | `~/.bashrc` |
| Chạy script | Không đọc tệp nào ở trên |

Trên Debian, `~/.profile` có sẵn dòng gọi `~/.bashrc`, nên đặt alias và biến trong `~/.bashrc` là đủ cho cả hai trường hợp.

```console
$ echo "export EDITOR=nano" >> ~/.bashrc
$ echo "[$EDITOR]"
[]
$ source ~/.bashrc
$ echo "[$EDITOR]"
[nano]
```

`>>` thêm vào cuối tệp. Một dấu `>` sẽ xoá cả tệp. Terminal đang mở không tự đọc lại; `source` (hoặc dấu chấm `.`) chạy các dòng của tệp **ngay trong shell này**. Gõ `bash ~/.bashrc` thì vô ích,
vì nó chạy trong một tiến trình con.

Khi ghi một dòng có `$PATH`, dùng nháy đơn để dòng đó vào tệp nguyên chữ, và chỉ được thay khi shell mới đọc:

```bash
echo 'export PATH="$PATH:$HOME/bin"' >> ~/.bashrc
```

**Sửa tệp khởi động cho an toàn:** giữ shell đang dùng, kiểm cú pháp bằng `bash -n ~/.bashrc`, rồi mở shell thứ hai để thử. Nếu lỡ hỏng thì `bash --norc` mở được shell sạch.

## 7. sudo

`root` là tài khoản được làm mọi thứ. `sudo lệnh` chạy **một** lệnh với quyền root, có ghi nhật ký, và chỉ dành cho người có tên trong cấu hình. `sudo -u ten lệnh` chạy với tên người khác.

```console
$ whoami
hoc
$ sudo whoami
root
$ ls -l /etc/shadow
-rw-r----- 1 root shadow 499 Dec 23 05:06 /etc/shadow
$ sudo head -1 /etc/shadow
root:*:20805:0:99999:7:::
```

Cái bẫy kinh điển:

```console
$ sudo echo "xin chao" > /etc/thu.txt
bash: /etc/thu.txt: Permission denied
$ echo "xin chao" | sudo tee /etc/thu.txt
xin chao
```

Ở dòng đầu, **shell của bạn** mở `/etc/thu.txt` trước khi `sudo` chạy, và bạn không có quyền. Ở dòng sau, `tee` chạy bằng root và chính nó mở tệp. Thêm vào cuối thì dùng `tee -a`.

Trước khi thêm `sudo`, hãy hỏi vì sao mình bị từ chối:

- Tệp của hệ thống: `sudo` là đúng.
- Tệp trong thư mục nhà của bạn: có lẽ lần trước bạn đã lỡ dùng `sudo` ở đó, nên tệp thuộc về root. Trả lại chủ bằng `sudo chown -R ten:nhom thu-muc`, đừng dùng `sudo` tiếp.
- Script tải trên mạng đòi `sudo`: đọc nó trước.

Quyền của tệp học kỹ ở module 09.

### Bảng tra nhanh

| Muốn | Gõ |
| --- | --- |
| Đặt biến, dùng biến | `x="a b"`, `"$x"` |
| Biến đi liền chữ | `"${x}_cu"` |
| Kết quả của lệnh | `"$(lệnh)"` |
| Giữ nguyên từng ký tự | `'...'` |
| Cho chương trình con thấy | `export X=...` |
| Chỉ cho một lần chạy | `X=... lệnh` |
| Tên này chạy cái gì | `type -a ten` |
| Thêm thư mục vào PATH | `PATH="$PATH:$HOME/bin"` |
| Xem PATH từng dòng | `echo "$PATH" \| tr ':' '\n'` |
| Tìm lệnh theo việc | `apropos từ-khoá` |
| Tài liệu của builtin | `help ten` |
| Nạp lại cấu hình | `source ~/.bashrc` |
| Kiểm cú pháp tệp Bash | `bash -n tep` |
| Ghi thêm vào tệp của root | `echo dòng \| sudo tee -a tep` |
| Chạy với tên người khác | `sudo -u ten lệnh` |

## 8. Tài liệu tham khảo

- [Bash Reference Manual: Shell Expansions](https://www.gnu.org/software/bash/manual/html_node/Shell-Expansions.html) và
  [Bash Startup Files](https://www.gnu.org/software/bash/manual/html_node/Bash-Startup-Files.html).
- [BashGuide](https://mywiki.wooledge.org/BashGuide) và [Quotes](https://mywiki.wooledge.org/Quotes), Greg's Wiki.
- [sudo(8)](https://www.sudo.ws/docs/man/sudo.man/).
- Trong phòng tập: `man bash` mục EXPANSION, `man man`, `man 7 environ`.
