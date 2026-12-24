# Chuyển hướng và pipe

Mỗi lệnh Linux làm một việc nhỏ. Sức mạnh nằm ở chỗ nối chúng lại: kết quả của lệnh này thành dữ liệu vào của lệnh kia, không cần tệp tạm, không cần viết chương trình. Module này dạy cách nối.

Mở phòng tự do bằng `uv run python -m linuxkit play` và gõ theo các ví dụ. Ví dụ của mỗi phần bắt đầu ở thư mục nhà, nên hãy gõ `cd` trước khi sang phần mới.

Sau module này bạn làm được:

- Tách kết quả và thông báo lỗi ra hai nơi, hoặc gộp chúng đúng thứ tự.
- Ghép bốn năm lệnh để trả lời một câu hỏi về dữ liệu.
- Biết một pipe hỏng ở đâu, dù nó có vẻ thành công.
- So sánh kết quả của hai lệnh mà không tạo tệp tạm.

## 1. Ba đường nối của mỗi lệnh

Mỗi chương trình khi chạy có sẵn ba đường, đánh số bằng **file descriptor**:

```mermaid
flowchart LR
    K["Bàn phím"] -->|"0 stdin"| P["Lệnh"]
    P -->|"1 stdout: kết quả"| S["Màn hình"]
    P -->|"2 stderr: lỗi, thông báo"| S
```

Stdout và stderr đều hiện ra màn hình nên trông như một. Tách chúng ra mới thấy lý do có hai đường: kết quả đi tiếp cho lệnh sau hoặc vào tệp, còn lỗi thì người phải đọc.

```console
$ ls webshop khong-co
ls: cannot access 'khong-co': No such file or directory
webshop:
README.txt  anh  docs  nhat-ky  sach.csv
$ ls webshop khong-co > ket-qua.txt
ls: cannot access 'khong-co': No such file or directory
$ cat ket-qua.txt
webshop:
README.txt
anh
docs
nhat-ky
sach.csv
```

Ở dòng thứ hai, danh sách vào tệp còn lỗi vẫn hiện ra màn hình.

## 2. Chuyển hướng

| Viết | Tác dụng |
| --- | --- |
| `> tep` | Đường 1 vào tệp, **xoá nội dung cũ** |
| `>> tep` | Đường 1 nối vào cuối tệp |
| `2> tep` | Đường 2 vào tệp |
| `< tep` | Tệp thành đường 0 |
| `2>&1` | Đường 2 đi tới nơi đường 1 đang trỏ tới |
| `&> tep` | Cả hai vào tệp (riêng Bash) |
| `> /dev/null` | Vứt đi |

```console
$ echo một > so.txt
$ echo hai >> so.txt
$ cat so.txt
một
hai
$ wc -l so.txt
2 so.txt
$ wc -l < so.txt
2
```

Dòng cuối không in tên tệp, vì `wc` chỉ nhận dữ liệu qua đường 0 và không biết nó đến từ đâu.

### Shell mở tệp trước khi chạy lệnh

Chính shell thực hiện việc chuyển hướng, và làm **trước** khi lệnh bắt đầu. Hệ quả nổi tiếng nhất:

```console
$ sort so.txt > so.txt
$ cat so.txt
```

Tệp trống. Shell đã xoá nó trước khi `sort` kịp đọc. Dùng `sort -o so.txt so.txt`, hoặc ghi ra tệp khác rồi `mv`. `set -o noclobber` khiến Bash từ chối `>` lên tệp đã có; khi thật sự muốn đè thì viết `>|`.

### Thứ tự của `2>&1`

Shell xử lý các phép chuyển hướng từ trái sang phải. `2>&1` chép **hướng hiện tại** của đường 1, không buộc hai đường vào nhau mãi mãi.

```mermaid
flowchart TB
    subgraph A["lệnh > tep 2>&1 : cả hai vào tệp"]
        A1["1 → tep"] --> A2["2 → nơi 1 đang tới = tep"]
    end
    subgraph B["lệnh 2>&1 > tep : lỗi vẫn ra màn hình"]
        B1["2 → nơi 1 đang tới = màn hình"] --> B2["1 → tep"]
    end
```

```console
$ ls webshop/anh khong-co > ca-hai.txt 2>&1
$ cat ca-hai.txt
ls: cannot access 'khong-co': No such file or directory
webshop/anh:
bia-1.jpg
bia-2.jpg
bia-3.jpg
$ ls webshop/anh khong-co 2>&1 > chi-mot.txt
ls: cannot access 'khong-co': No such file or directory
```

Vứt lỗi bằng `2> /dev/null` rất tiện và cũng rất dễ che mất nguyên nhân thật. Hãy chạy một lần không có nó trước.

## 3. Pipe

`a | b` nối đường 1 của `a` vào đường 0 của `b`. Hai lệnh chạy **cùng lúc**, dữ liệu chảy qua mà không ghi ra đĩa.

```console
$ ls webshop/anh | wc -l
3
$ cut -d' ' -f3 webshop/nhat-ky/app.log
INFO
WARN
ERROR
INFO
$ cut -d' ' -f3 webshop/nhat-ky/app.log | sort | uniq -c | sort -rn
      2 INFO
      1 WARN
      1 ERROR
```

(`cut -d' ' -f3` lấy cột thứ ba, học ở module 06.) Hãy dựng pipe từng khúc: chạy lệnh đầu, xem kết quả, rồi mới thêm `|` và lệnh kế.

Bộ bốn `sort | uniq -c | sort -rn | head` trả lời mọi câu hỏi "cái gì nhiều nhất":

| Khúc | Việc |
| --- | --- |
| `sort` | Đưa các dòng giống nhau nằm cạnh nhau |
| `uniq -c` | Gộp dòng trùng **liền kề**, kèm số lần |
| `sort -rn` | Xếp theo số, lớn trước |
| `head -5` | Lấy năm dòng đầu |

Vài mảnh ghép hay dùng: `sort -u` xếp và bỏ trùng, `sort -n` so theo số, `head -n 3` ba dòng đầu, `tail -n 3` ba dòng cuối, `wc -l` đếm dòng.

Pipe chỉ mang đường 1. Muốn đưa cả lỗi vào thì viết `lệnh 2>&1 | ...`, hoặc `lệnh |& ...` trong Bash.

Lệnh nào nhận tên tệp mà không đọc stdin (`rm`, `cp`, `mkdir`, `echo`) thì không dùng được sau pipe theo cách này. Module 05 dạy `xargs` để nối chúng.

## 4. Pipe thành công hay thất bại

Exit code của cả pipe là của **lệnh cuối cùng**. Lệnh đầu hỏng vẫn có thể cho kết quả "thành công":

```console
$ cat khong-co.txt | sort
cat: khong-co.txt: No such file or directory
$ echo $?
0
$ cat khong-co.txt | sort; echo ${PIPESTATUS[@]}
cat: khong-co.txt: No such file or directory
1 0
```

- `PIPESTATUS` là mảng giữ exit code từng lệnh. Lệnh kế tiếp ghi đè nó, nên phải đọc ngay.
- `set -o pipefail` khiến pipe thất bại khi có bất kỳ lệnh nào thất bại. Nên bật trong script.

```console
$ set -o pipefail
$ cat khong-co.txt | sort; echo $?
cat: khong-co.txt: No such file or directory
1
$ set +o pipefail
```

Có một trường hợp `pipefail` báo động nhầm: `lệnh | head -1`. `head` đóng đường vào sau dòng đầu; nếu lệnh phía trước còn dữ liệu để ghi thì nó bị tín hiệu SIGPIPE ngắt và để lại mã 141. Đó là chuyện bình thường, không phải lỗi dữ liệu.

## 5. tee, here-doc, here-string

**`tee`** chép dữ liệu vào tệp rồi cho đi tiếp:

```console
$ ls webshop/anh | tee ds.txt | wc -l
3
$ cat ds.txt
bia-1.jpg
bia-2.jpg
bia-3.jpg
```

Dùng nó để vừa xem vừa lưu, để soi giữa một pipe dài, và để ghi tệp của root (`... | sudo tee tep`). `tee -a` nối vào cuối.

**Here-doc** đưa nhiều dòng vào đường 0. Chữ kết thúc do bạn chọn:

```console
$ ten=Lan
$ cat << HET
> Chào $ten,
> đơn của bạn giá \$5.
> HET
Chào Lan,
đơn của bạn giá $5.
$ cat << 'HET'
> Chào $ten
> HET
Chào $ten
```

(Dấu `>` ở đầu dòng là Bash báo đang chờ gõ tiếp, bạn không gõ nó.) Có nháy quanh chữ mở đầu thì mọi thứ giữ nguyên; không nháy thì biến và `$(...)` được thay. Chữ kết thúc phải đứng một mình, không có dấu cách ở trước hay ở sau. `<<-` cho phép thụt
đầu dòng bằng ký tự Tab.

Ghi ra tệp: `cat > cau-hinh.conf << 'HET'`.

**Here-string** đưa một chuỗi vào đường 0:

```console
$ wc -w <<< "ba chữ thôi"
3
```

## 6. Process substitution và luồng riêng

Có lệnh cần hai **tên tệp**, như `diff` và `comm`. `<(lệnh)` cho bạn một "tệp" có nội dung là kết quả của lệnh:

```console
$ printf '%s\n' cam táo lê > a
$ printf '%s\n' lê cam nho > b
$ diff <(sort a) <(sort b)
3c3
< táo
---
> nho
$ comm -12 <(sort a) <(sort b)
cam
lê
$ echo <(true)
/dev/fd/63
```

Dòng cuối cho thấy điều thật sự xảy ra: Bash thay `<(...)` bằng một đường dẫn đọc được.

`comm` so hai danh sách **đã sắp xếp** và in ba cột: chỉ ở bên trái, chỉ ở bên phải, ở cả hai. Các số trong tuỳ chọn là cột bị **giấu**:

| Muốn | Viết |
| --- | --- |
| Chung cả hai | `comm -12` |
| Chỉ ở bên trái | `comm -23` |
| Chỉ ở bên phải | `comm -13` |

`>(lệnh)` là chiều ngược lại: ghi vào nó là đưa dữ liệu cho lệnh. Nhờ đó mỗi đường đi qua một bộ lọc riêng:

```bash
chuong-trinh 2> >(sort -u > loi.txt) | sort > ket-qua.txt
```

Bash không chờ lệnh trong `>(...)`. Dấu nhắc có thể hiện lại khi `loi.txt` còn trống; xem lại sau một nhịp là có. Trong script, nếu cần kết quả ngay thì dùng pipe hoặc tệp tạm.

### Biến mất trong vòng lặp

```console
$ n=0
$ cat a | while read -r x; do n=$((n+1)); done; echo $n
0
$ while read -r x; do n=$((n+1)); done < a; echo $n
3
```

Mỗi lệnh trong pipe chạy ở một tiến trình con, nên vòng `while` sau dấu `|` chỉ đổi bản sao của `n`. Đưa dữ liệu vào từ phía sau bằng `done < tep` hoặc `done < <(lệnh)` thì vòng lặp chạy ngay trong shell này.

## 7. Bảng tra nhanh

| Muốn | Gõ |
| --- | --- |
| Ghi đè, nối thêm | `lệnh > t`, `lệnh >> t` |
| Lỗi ra tệp riêng | `lệnh > kq 2> loi` |
| Tất cả vào một tệp | `lệnh > t 2>&1` |
| Chỉ cho lỗi đi vào pipe | `lệnh 2>&1 > /dev/null \| ...` |
| Vứt lỗi | `lệnh 2> /dev/null` |
| Vừa xem vừa lưu | `lệnh \| tee t` |
| Cái gì nhiều nhất | `... \| sort \| uniq -c \| sort -rn \| head` |
| Đếm giá trị khác nhau | `... \| sort -u \| wc -l` |
| Dòng thứ N | `... \| head -n N \| tail -n 1` |
| Mã của từng lệnh trong pipe | `echo ${PIPESTATUS[@]}` |
| Pipe hỏng là báo hỏng | `set -o pipefail` |
| Ghi nhiều dòng vào tệp | `cat > t << 'HET'` |
| So kết quả hai lệnh | `diff <(a) <(b)` |
| Có ở a, không có ở b | `comm -23 <(sort a) <(sort b)` |
| Lặp qua từng dòng | `while read -r x; do ...; done < t` |

## 8. Tài liệu tham khảo

- [Bash Reference Manual: Redirections](https://www.gnu.org/software/bash/manual/html_node/Redirections.html),
  [Pipelines](https://www.gnu.org/software/bash/manual/html_node/Pipelines.html),
  [Process Substitution](https://www.gnu.org/software/bash/manual/html_node/Process-Substitution.html).
- [BashFAQ 024](https://mywiki.wooledge.org/BashFAQ/024): vì sao biến mất sau vòng lặp trong pipe.
- [BashPitfalls](https://mywiki.wooledge.org/BashPitfalls).
- Trong phòng tập: `man bash` mục REDIRECTION, `man tee`, `man comm`, `man 7 pipe`.
