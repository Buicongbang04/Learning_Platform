# Xử lý văn bản

Trên Linux, log, cấu hình và dữ liệu xuất ra từ hệ thống phần lớn là văn bản theo dòng. Vì vậy một nhóm nhỏ các lệnh, mỗi lệnh làm một việc trên dòng hoặc trên cột, đủ để trả lời rất nhiều câu hỏi mà không cần mở Excel hay viết chương trình.

Mở phòng tự do bằng `uv run python -m linuxkit play` và gõ theo các ví dụ. Ví dụ của mỗi phần bắt đầu ở thư mục nhà, nên hãy gõ `cd` trước khi sang phần mới.

Sau module này bạn làm được:

- Lấy đúng dòng, đúng cột từ một tệp bất kỳ.
- Xếp theo cột, đếm, tìm dòng trùng và dòng duy nhất.
- Làm sạch ký tự lạ, đổi dạng dữ liệu, ghép nhiều tệp.
- Nối hai bảng theo khoá chung, chia tệp lớn rồi ráp lại.

## 1. Lấy dòng: head, tail, wc, nl

Trước khi xử lý, hãy nhìn dữ liệu đã. `wc -l` cho biết dài bao nhiêu, `head` cho biết có dòng tiêu đề không, cột ngăn cách bằng gì:

```console
$ wc -l webshop/sach.csv
6 webshop/sach.csv
$ head -n 3 webshop/sach.csv
ma,ten_sach,gia,so_luong
101,Dế Mèn phiêu lưu ký,45000,12
102,Số đỏ,62000,3
$ tail -n 2 webshop/sach.csv
104,Lão Hạc,30000,7
105,Nhật ký trong tù,55000,3
```

Hai dạng ít người để ý nhưng dùng suốt:

| Viết | Nghĩa |
| --- | --- |
| `head -n 5`, `tail -n 5` | 5 dòng đầu, 5 dòng cuối |
| `tail -n +2` | Từ dòng 2 trở đi, tức bỏ dòng tiêu đề |
| `head -n -1` | Tất cả trừ dòng cuối |
| `head -n 60 t \| tail -n +40` | Dòng 40 tới 60 |
| `tail -f t` | Xem tiếp khi tệp đang được ghi, Ctrl-C để thôi |

```console
$ tail -n +2 webshop/sach.csv | head -n 2
101,Dế Mèn phiêu lưu ký,45000,12
102,Số đỏ,62000,3
$ nl webshop/nhat-ky/app.log
     1	2026-12-01 08:00:12 INFO khoi dong
     2	2026-12-01 08:03:41 WARN het hang sach 103
     3	2026-12-01 09:15:02 ERROR khong ket noi duoc database
     4	2026-12-01 09:15:32 INFO ket noi lai thanh cong
```

`nl` đánh số dòng nhưng bỏ qua dòng trống; `nl -ba` hoặc `cat -n` đánh số mọi dòng.

## 2. Lấy cột: cut

`cut` cắt từng dòng theo dấu ngăn cách (`-d`) và số cột (`-f`), hoặc theo vị trí (`-c`):

```console
$ cut -d, -f1,3 webshop/sach.csv
ma,gia
101,45000
102,62000
103,38000
104,30000
105,55000
$ cut -d' ' -f3- webshop/nhat-ky/app.log
INFO khoi dong
WARN het hang sach 103
ERROR khong ket noi duoc database
INFO ket noi lai thanh cong
$ cut -c1-10 webshop/nhat-ky/app.log
2026-12-01
2026-12-01
2026-12-01
2026-12-01
```

`-f1,3` là cột 1 và 3, `-f2-4` là từ 2 tới 4, `-f3-` là từ 3 tới hết. Bốn giới hạn của `cut`:

- Không có `-d` thì nó tách ở **Tab**. Dòng không có dấu ngăn cách được in nguyên, nên trông như lệnh không chạy. Thêm `-s` để bỏ những dòng đó.
- Nhiều dấu cách liền nhau được tính là nhiều cột rỗng. Nén trước bằng `tr -s ' '`.
- Không đảo được thứ tự cột, không đếm được từ cuối. Muốn cột cuối thì `rev | cut … | rev`, hoặc dùng `awk` ở module 07.
- Trên Debian, `-c` đếm **byte**. Chữ `ệ` dài 3 byte nên có thể bị cắt đôi.

## 3. Xếp và đếm: sort, uniq

`sort` mặc định so cả dòng theo chữ. Hầu hết lúc dùng thật cần chỉ rõ khoá và kiểu so:

```console
$ tail -n +2 webshop/sach.csv | sort -t, -k3,3n
104,Lão Hạc,30000,7
103,Tắt đèn,38000,0
101,Dế Mèn phiêu lưu ký,45000,12
105,Nhật ký trong tù,55000,3
102,Số đỏ,62000,3
$ printf '%s\n' 10 9 100 | sort
10
100
9
$ printf '%s\n' 10 9 100 | sort -n
9
10
100
$ printf '%s\n' 1.5G 900K 20M | sort -h
900K
20M
1.5G
```

| Tuỳ chọn | Việc |
| --- | --- |
| `-t,` | Cột ngăn cách bằng dấu phẩy (mặc định là khoảng trắng) |
| `-k2,2` | Chỉ so cột 2. Viết `-k2` là so từ cột 2 tới **hết dòng** |
| `-n`, `-h` | So theo số; so theo dung lượng có đơn vị |
| `-r` | Đảo ngược |
| `-u` | Bỏ dòng trùng |
| `-s` | Giữ thứ tự cũ cho những dòng bằng nhau |
| `-o t` | Ghi ra tệp, được trùng với tệp đang đọc |

Nhiều khoá thì khoá viết trước quan trọng hơn, và mỗi khoá mang kiểu so riêng: `sort -t, -k1,1 -k3,3nr` xếp theo cột 1, trong cùng cột 1 thì cột 3 lớn đứng trước.

`uniq` gộp các dòng giống nhau **nằm cạnh nhau**, nên gần như luôn đi sau `sort`:

```console
$ printf '%s\n' an chi an ha an chi > ten.txt
$ sort ten.txt | uniq -c | sort -nr
      3 an
      2 chi
      1 ha
$ sort ten.txt | uniq -d
an
chi
$ sort ten.txt | uniq -u
ha
```

```mermaid
flowchart LR
    A["an chi an ha an chi"] -->|sort| B["an an an chi chi ha"]
    B -->|"uniq"| C["an chi ha<br/>mỗi dòng một lần"]
    B -->|"uniq -c"| D["3 an, 2 chi, 1 ha"]
    B -->|"uniq -d"| E["an chi<br/>dòng có lặp"]
    B -->|"uniq -u"| F["ha<br/>dòng không lặp"]
```

## 4. Đổi ký tự và ghép: tr, paste, expand

`tr` đổi, xoá hoặc nén **từng ký tự**. Nó chỉ đọc stdin:

```console
$ echo 'ma-01a' | tr 'a-z' 'A-Z'
MA-01A
$ echo 'a   b  c' | tr -s ' ' ','
a,b,c
$ printf 'mot\r\nhai\r\n' | tr -d '\r' | cat -A
mot$
hai$
$ echo 'Gio, may. Gio!' | tr -cs 'a-zA-Z' '\n'
Gio
may
Gio
```

- `tr A B`: ký tự thứ n của tập A thành ký tự thứ n của tập B. Không phải thay cả từ.
- `-d` xoá, `-s` nén các ký tự liền nhau, `-c` lấy phần bù (mọi ký tự **không** thuộc tập).
- `tr` làm việc theo byte. Đừng dùng nó với chữ có dấu; dùng `sed` ở module 07.

`cat -A` làm hiện ký tự ẩn: `$` là cuối dòng, `^M` là `\r` của Windows, `^I` là Tab. Khi hai dòng trông giống nhau mà lệnh nói khác nhau, hãy nhìn bằng nó.

`paste` ghép các tệp theo chiều ngang, `-s` thì gộp các dòng của một tệp:

```console
$ printf '%s\n' but vo > hang; printf '%s\n' 5 12 > gia
$ paste -d, hang gia
but,5
vo,12
$ paste -sd+ gia
5+12
```

`expand -t 4` đổi Tab thành dấu cách, `unexpand` làm ngược lại.

## 5. Nối bảng và chia tệp: join, split

`join` nối hai tệp theo một cột chung, giống JOIN trong SQL. Cả hai tệp phải được **sắp xếp theo cột đó**:

```console
$ printf '%s\n' K2,Lan K1,An K3,Chi > khach
$ printf '%s\n' K3,50 K1,20 K9,70 > diem
$ join -t, <(sort khach) <(sort diem)
K1,An,20
K3,Chi,50
$ join -t, -v 1 <(sort khach) <(sort diem)
K2,Lan
$ join -t, -a 1 -e 0 -o 0,1.2,2.2 <(sort khach) <(sort diem)
K1,An,20
K2,Lan,0
K3,Chi,50
```

```mermaid
flowchart LR
    K["khach<br/>K1 K2 K3"] --> J{"join"}
    D["diem<br/>K1 K3 K9"] --> J
    J -->|"không tuỳ chọn"| A["K1 K3<br/>có ở cả hai"]
    J -->|"-v 1"| B["K2<br/>chỉ ở tệp 1"]
    J -->|"-a 1"| C["K1 K2 K3<br/>mọi dòng của tệp 1"]
```

`-e` điền vào chỗ thiếu, và chỉ có tác dụng khi có `-o` nói rõ cần những cột nào: `0` là khoá, `1.2` là cột 2 của tệp 1.

`split` cắt tệp lớn thành mảnh. `cat` theo thứ tự tên ráp lại đúng như cũ:

```console
$ seq 1 1000 > so.txt
$ split -l 400 -d so.txt manh-
$ wc -l manh-*
 400 manh-00
 400 manh-01
 200 manh-02
1000 total
$ cat manh-* | cmp - so.txt && echo giống hệt
giống hệt
```

`-l` chia theo dòng, `-b 100M` theo dung lượng, `-d` đặt đuôi bằng số thay cho `aa`, `ab`.

## 6. Cách dựng một câu trả lời

Câu hỏi "ba khách mua nhiều nhất" thành lệnh theo từng khúc. Sau mỗi khúc, chạy và nhìn:

| Khúc | Tự hỏi |
| --- | --- |
| `head so.csv` | Dấu ngăn cách là gì, có tiêu đề không? |
| `tail -n +2 so.csv` | Đã bỏ tiêu đề chưa? |
| `… \| cut -d, -f3` | Đúng cột khách chưa? |
| `… \| sort \| uniq -c` | Số có hợp lý không? |
| `… \| sort -nr \| head -5` | Người thứ 3 và thứ 4 có bằng nhau không? |

Hai điều hay làm sai kết quả mà không báo lỗi:

- **CSV có dấu phẩy nằm trong nháy kép**, như `"Hà Nội, Việt Nam"`. `cut` không hiểu nháy nên đếm lệch cột. Gặp loại này thì dùng công cụ đọc CSV thật.
- **Locale.** `sort` xếp theo ngôn ngữ đang đặt, nên cùng một tệp có thể ra thứ tự khác nhau trên hai máy. `join` và `comm` cần hai bên xếp cùng một kiểu. Trong script, đặt `LC_ALL=C` cho cả nhóm lệnh.

## 7. Bảng tra nhanh

| Muốn | Gõ |
| --- | --- |
| Bỏ dòng tiêu đề | `tail -n +2 t` |
| Dòng 40 tới 60 | `head -n 60 t \| tail -n +40` |
| Theo dõi log | `tail -f t` |
| Cột 1 và 3 của CSV | `cut -d, -f1,3 t` |
| Cột cuối | `rev t \| cut -d, -f1 \| rev` |
| Xếp theo cột 2, số lớn trước | `sort -t, -k2,2nr t` |
| Xếp theo dung lượng | `du -sh * \| sort -h` |
| Cái gì nhiều nhất | `... \| sort \| uniq -c \| sort -nr \| head` |
| Dòng bị lặp, dòng không lặp | `sort t \| uniq -d`, `sort t \| uniq -u` |
| Bỏ `\r` của Windows | `tr -d '\r' < t > moi` |
| Nhiều dấu cách thành một | `tr -s ' ' < t` |
| Ghép hai cột | `paste -d, a b` |
| Các dòng thành một dòng | `paste -sd, t` |
| Tab thành 4 dấu cách | `expand -t 4 t` |
| Nối hai bảng | `join -t, <(sort a) <(sort b)` |
| Có ở a, thiếu ở b | `join -t, -v 1 <(sort a) <(sort b)` |
| Chia tệp, ráp lại | `split -b 100M -d t manh-`, `cat manh-* > t` |
| Nhìn ký tự ẩn | `cat -A t` |

## 8. Tài liệu tham khảo

- [GNU Coreutils](https://www.gnu.org/software/coreutils/manual/coreutils.html), các chương "Output of parts of files", "Operating on sorted files", "Operating on fields".
- [The Art of Command Line](https://github.com/jlevy/the-art-of-command-line), mục "Processing files and data".
- Trong phòng tập: `man sort`, `man join`, `man tr`.
