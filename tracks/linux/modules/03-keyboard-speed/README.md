# Gõ nhanh: phím tắt, lịch sử, completion, alias

Người gõ terminal nhanh không gõ phím nhanh hơn bạn. Họ gõ **ít** hơn: gọi lại lệnh cũ, sửa đúng chỗ sai, để Tab điền tên, và đặt tên ngắn cho việc hay làm.

Phím tắt chỉ có ích khi tay tự nhớ. Mở phòng tự do bằng `uv run python -m linuxkit play` và làm theo từng phím một. Ví dụ của mỗi phần bắt đầu ở thư mục nhà, nên hãy gõ `cd` trước khi sang phần mới.

Sau module này bạn làm được:

- Sửa một dòng lệnh dài mà không giữ phím mũi tên.
- Tìm và chạy lại một lệnh từ tuần trước trong vài giây.
- Để Tab gõ hộ tên tệp, tên lệnh, tuỳ chọn.
- Viết alias và function cho việc lặp đi lặp lại.

## 1. Sửa dòng lệnh

Bash dùng thư viện readline để đọc dòng bạn gõ. Các phím dưới đây cũng chạy trong nhiều chương trình khác dùng readline, như `python3` hay `psql`.

```mermaid
flowchart LR
    A["đầu dòng<br/>Ctrl-A"] --- B["lùi một từ<br/>Alt-B"] --- C(("con trỏ")) --- D["tiến một từ<br/>Alt-F"] --- E["cuối dòng<br/>Ctrl-E"]
```

| Phím | Việc |
| --- | --- |
| Ctrl-A, Ctrl-E | Về đầu dòng, cuối dòng |
| Alt-B, Alt-F | Lùi, tiến một từ |
| Ctrl-W | Xoá từ con trỏ về dấu cách trước đó |
| Alt-D | Xoá từ con trỏ tới hết từ |
| Ctrl-U | Xoá về đầu dòng |
| Ctrl-K | Xoá tới cuối dòng |
| Ctrl-Y | Dán lại thứ vừa xoá |
| Ctrl-_ | Hoàn tác |
| Ctrl-L | Dọn màn hình, giữ dòng đang gõ |
| Ctrl-C | Bỏ dòng đang gõ |
| Ctrl-X Ctrl-E | Mở dòng đang gõ trong trình soạn thảo |

Hai định nghĩa "từ" khác nhau: Ctrl-W tính theo **dấu cách**, còn Alt-B, Alt-F, Alt-D dừng ở mọi ký tự không phải chữ hay số. Với `sao-luu/anh-1.png`, Ctrl-W xoá tất cả, còn Alt-B
chỉ lùi về `png`.

**Tập ngay:** gõ `cp webshop/sach.csv webshop/docs/ban-sao.csv` nhưng đừng Enter.

1. Ctrl-A, rồi Alt-F: con trỏ đứng sau `cp`.
2. Ctrl-E, Ctrl-W: tham số cuối biến mất.
3. Ctrl-Y: nó quay lại.
4. Ctrl-U: dòng trống. Ctrl-Y: cả dòng quay lại.

Ctrl-U rồi Ctrl-Y rất tiện khi gõ dở một lệnh dài mà cần chạy lệnh khác trước.

Phím Alt không có tác dụng? Một số terminal giữ Alt để mở menu. Bấm Esc, thả ra, rồi bấm chữ: kết quả như nhau.

## 2. Lịch sử lệnh

Mũi tên lên gọi lệnh trước. Lệnh cách hơn năm bước thì đừng bấm mũi tên nữa, hãy tìm.

**Ctrl-R tìm ngược.** Bấm Ctrl-R, gõ một đoạn bất kỳ của lệnh. Bấm Ctrl-R tiếp để lùi tới lệnh cũ hơn. Rồi:

- Enter chạy luôn.
- Mũi tên phải hoặc Ctrl-E đưa lệnh ra để sửa trước.
- Ctrl-G bỏ tìm.

Hãy gõ đoạn **riêng nhất** của lệnh, như tên tệp hay mã số, thay vì tên lệnh.

**Dấu `!` gọi lại theo quy tắc:**

| Gõ | Được thay bằng |
| --- | --- |
| `!!` | Nguyên lệnh trước |
| `!$` | Tham số cuối của lệnh trước |
| `!*` | Mọi tham số của lệnh trước |
| `!250` | Lệnh số 250 trong `history` |
| `!cp` | Lệnh gần nhất bắt đầu bằng `cp` |
| `^cũ^mới` | Lệnh trước, thay `cũ` bằng `mới` ở chỗ đầu tiên |

```console
$ mkdir -p kho/2026/thang-12
$ cd !$
cd kho/2026/thang-12
$ cd
$ cat /etc/shadow
cat: /etc/shadow: Permission denied
$ sudo !! | head -1
sudo cat /etc/shadow | head -1
root:*:20805:0:99999:7:::
$ echo thang 11
thang 11
$ ^11^12
echo thang 12
thang 12
```

Bash in lại lệnh đã thay trước khi chạy. Chưa chắc thì thêm `:p` để chỉ in: `!cp:p`.

**Alt-.** chèn tham số cuối của lệnh trước vào ngay chỗ con trỏ, bấm tiếp để lùi về lệnh cũ hơn. Nó giống `!$` nhưng bạn nhìn thấy trước khi Enter, nên an toàn hơn với `rm`.

Vì `!` có nghĩa đặc biệt kể cả trong nháy kép, câu như `echo "Xong!!"` cho kết quả lạ. Dùng nháy đơn.

### Lịch sử được lưu thế nào

Shell giữ lịch sử trong bộ nhớ và ghi vào `~/.bash_history` khi đóng. Hai cửa sổ cùng mở nên không thấy lệnh của nhau.

| Biến | Tác dụng |
| --- | --- |
| `HISTSIZE`, `HISTFILESIZE` | Số lệnh giữ trong bộ nhớ, trong tệp |
| `HISTCONTROL=ignoreboth` | Bỏ lệnh trùng liền kề và lệnh **bắt đầu bằng dấu cách** |
| `HISTTIMEFORMAT='%F %T '` | `history` in kèm ngày giờ |
| `shopt -s histappend` | Luôn nối vào tệp khi đóng shell (Debian đã bật) |

Debian đặt sẵn `ignoreboth`. Vì vậy thêm một dấu cách phía trước là lệnh không vào lịch sử, hữu ích khi buộc phải gõ mật khẩu hay khoá. Lỡ gõ rồi thì `history -d SỐ`.

## 3. Completion

| Bấm Tab ở đâu | Được gì |
| --- | --- |
| Đầu dòng | Tên lệnh, alias, function |
| Tham số | Tên tệp và thư mục |
| Sau `cd` | Chỉ thư mục |
| Sau `$` | Tên biến |
| Sau `--` của lệnh quen | Tuỳ chọn, nhờ gói `bash-completion` |

- **Một khả năng**: Tab điền hết và thêm dấu cách (hoặc dấu `/` nếu là thư mục).
- **Nhiều khả năng**: Tab điền tới chỗ còn chắc chắn. Bấm thêm hai lần để xem danh sách, gõ thêm một hai chữ, Tab tiếp.
- **Bấm hai lần vẫn không có gì**: gần như chắc chắn không có tên nào như vậy, bạn đã gõ sai từ trước đó. Ngoại lệ: tên có dấu `$` khi bạn đang mở nháy kép.

Tab còn thêm `\` trước dấu cách và ký tự đặc biệt, nên tên khó gõ tới đâu cũng đi qua được.

**Tập ngay:** gõ `cat webshop/docs/g` rồi Tab. Bash điền `giao\ hang.md`. Gõ `ls --group` rồi Tab để nhận `--group-directories-first`.

`compgen -c` liệt kê các lệnh theo phần đầu, dùng được cả trong script:

```console
$ compgen -c tac | sort -u
tac
```

## 4. Alias

Alias thay chữ đầu của dòng lệnh bằng một chuỗi khác. Tham số bạn gõ thêm nối vào cuối.

```console
$ alias demtep='ls -A | wc -l'
$ cd webshop
$ demtep
5
$ alias demtep
alias demtep='ls -A | wc -l'
$ unalias demtep
```

- Alias gõ tay mất khi đóng shell. Muốn giữ thì ghi vào `~/.bashrc`.
- Alias **không nhận tham số ở giữa**. Cần vậy thì viết function.
- Bỏ qua alias cho một lần chạy: `\ls` hoặc `command ls`.
- Script không dùng alias. Đó là chủ ý: script phải chạy giống nhau trên mọi máy.

Đừng đặt alias đè lên lệnh nguy hiểm theo hướng dễ dãi, ví dụ `rm` thành `rm -f`. Chiều ngược lại (`rm` thành `rm -i`) cũng có mặt trái: bạn quen được hỏi, rồi một ngày gõ `rm` trên máy không có alias đó. Đặt **tên
mới** cho lệnh an toàn thì không bị cả hai.

## 5. Function

Function là một lệnh nhỏ do bạn viết, chạy ngay trong shell hiện tại.

```console
$ mkcd() { mkdir -p "$1" && cd "$1"; }
$ mkcd thu/nghiem
$ pwd
/home/hoc/thu/nghiem
$ type mkcd
mkcd is a function
mkcd () 
{ 
    mkdir -p "$1" && cd "$1"
}
```

| Ký hiệu | Là gì |
| --- | --- |
| `$1`, `$2` | Tham số thứ nhất, thứ hai |
| `$#` | Số tham số |
| `"$@"` | Mọi tham số, giữ ranh giới từng cái |
| `"$*"` | Mọi tham số ghép thành một chuỗi |
| `${1:-mặc định}` | Tham số thứ nhất, hoặc giá trị mặc định khi trống |

`lệnh1 && lệnh2` chỉ chạy lệnh 2 khi lệnh 1 thành công. `mkdir … && cd …` nhờ vậy không đưa bạn đi lạc khi `mkdir` hỏng. `return` kết thúc function; exit code của function là của lệnh chạy cuối cùng.

Hai vòng lặp hay dùng:

```console
$ bk() { for f in "$@"; do cp "$f" "$f.bak"; done; }
$ cd ~/webshop
$ bk sach.csv "docs/giao hang.md"
$ ls . docs
.:
README.txt  anh  docs  nhat-ky  sach.csv  sach.csv.bak

docs:
 doi-tra.md  'giao hang.md'  'giao hang.md.bak'
$ for ((i = 1; i <= 3; i++)); do echo "lần $i"; done
lần 1
lần 2
lần 3
```

Một dòng thì cần `;` trước `}`. Viết nhiều dòng trong `~/.bashrc` thì dễ đọc hơn. Lập trình shell học kỹ ở module 14.

### Chọn alias, function hay script

```mermaid
flowchart TD
    A["Việc hay lặp lại"] --> B{"Chỉ là lệnh dài<br/>kèm tuỳ chọn?"}
    B -->|đúng| C["Alias"]
    B -->|không| D{"Cần đổi chỗ đứng hoặc<br/>biến của shell này?"}
    D -->|có| E["Function"]
    D -->|không| F{"Người khác hoặc<br/>cron cũng dùng?"}
    F -->|không| E
    F -->|có| G["Script trong ~/bin"]
```

## 6. Dấu nhắc

Dấu nhắc nằm trong biến `PS1`. Một dấu nhắc tốt trả lời được: tôi là ai, ở máy nào, đang đứng đâu. Trên máy chủ, tên máy là thứ cứu bạn khỏi chạy lệnh nhầm chỗ.

| Mã | In ra |
| --- | --- |
| `\u`, `\h` | Người dùng, tên máy |
| `\w`, `\W` | Đường dẫn đầy đủ, chỉ tên thư mục cuối |
| `\$` | `#` nếu là root, ngược lại `$` |
| `\t` | Giờ |

`PS1='\u@\h:\w\$ '` là dạng cơ bản. Nhớ nháy đơn để `\w` được tính lại ở mỗi lần hiện. Mã màu phải nằm trong `\[` và `\]`, nếu không Bash đếm sai độ dài và dòng dài sẽ vỡ.

## 7. Bảng tra nhanh

| Muốn | Bấm hoặc gõ |
| --- | --- |
| Đầu dòng, cuối dòng | Ctrl-A, Ctrl-E |
| Nhảy theo từ | Alt-B, Alt-F |
| Xoá từ, xoá về đầu, xoá tới cuối | Ctrl-W, Ctrl-U, Ctrl-K |
| Dán thứ vừa xoá, hoàn tác | Ctrl-Y, Ctrl-_ |
| Sửa dòng trong trình soạn thảo | Ctrl-X Ctrl-E |
| Tìm lệnh cũ | Ctrl-R |
| Chạy lại lệnh trước với sudo | `sudo !!` |
| Tham số cuối của lệnh trước | Alt-. hoặc `!$` |
| Sửa một chữ rồi chạy lại | `^cũ^mới` |
| Không ghi vào lịch sử | Dấu cách ở đầu dòng |
| Xoá một dòng lịch sử | `history -d SỐ` |
| Bỏ qua alias | `\lệnh` |
| Xem tên này là gì | `type ten` |
| Bỏ alias, bỏ function | `unalias ten`, `unset -f ten` |

Đừng học hết một lúc. Tuần đầu chỉ dùng Ctrl-A, Ctrl-E, Ctrl-W, Ctrl-R và Tab. Khi tay đã quen, thêm mỗi tuần hai phím.

## 8. Tài liệu tham khảo

- [Bash Reference Manual: Command Line Editing](https://www.gnu.org/software/bash/manual/html_node/Command-Line-Editing.html),
  [History Interaction](https://www.gnu.org/software/bash/manual/html_node/Using-History-Interactively.html),
  [Shell Functions](https://www.gnu.org/software/bash/manual/html_node/Shell-Functions.html),
  [Controlling the Prompt](https://www.gnu.org/software/bash/manual/html_node/Controlling-the-Prompt.html).
- [bash-completion](https://github.com/scop/bash-completion).
- Trong phòng tập: `bind -P | less` liệt kê mọi phím tắt, `man bash` mục HISTORY EXPANSION và PROMPTING.
