# Tìm và đóng gói tệp

Glob đủ dùng khi bạn biết tệp nằm ở đâu. Khi chỉ biết "một tệp lớn hơn 100 MB, sửa trong tuần này, ở đâu đó dưới `/var`" thì cần `find`. Module này dạy cách tìm, làm một việc trên mọi tệp tìm được, đổi tên hàng loạt, rồi gom và nén chúng lại.

Mở phòng tự do bằng `uv run python -m linuxkit play` và gõ theo các ví dụ. Ví dụ của mỗi phần bắt đầu ở thư mục nhà, nên hãy gõ `cd` trước khi sang phần mới.

Sau module này bạn làm được:

- Tìm tệp theo tên, loại, cỡ, thời gian, ở mọi tầng.
- Đưa kết quả tìm được cho lệnh khác mà không hỏng vì tên có dấu cách.
- Đổi tên hàng trăm tệp bằng một dòng và xem trước khi chạy.
- Đóng gói, xem, kiểm và mở gói nén ở đúng chỗ.

## 1. find: đi khắp cây và hỏi từng tệp

`find` nhận nơi bắt đầu, rồi các điều kiện. Nó đi qua mọi thứ dưới nơi đó, kể cả tệp ẩn, và in những gì thoả điều kiện:

```console
$ find webshop -name '*.md'
webshop/docs/doi-tra.md
webshop/docs/giao hang.md
$ find webshop -type d
webshop
webshop/docs
webshop/nhat-ky
webshop/anh
$ find webshop -iname 'BIA*' -name '*[12].jpg'
webshop/anh/bia-2.jpg
webshop/anh/bia-1.jpg
```

Các điều kiện viết liền nhau nghĩa là **và**. Thứ tự in ra là thứ tự trong thư mục, không phải thứ tự chữ cái; cần thì nối thêm `| sort`.

```mermaid
flowchart LR
    S["find webshop"] --> A{"-type f ?"}
    A -->|không| N["bỏ qua"]
    A -->|có| B{"-name '*.jpg' ?"}
    B -->|không| N
    B -->|có| P["làm hành động:<br/>-print, -delete, -exec"]
```

**Luôn bọc mẫu trong nháy.** Không có nháy thì shell thay `*.md` bằng tên tệp ở chỗ đang đứng trước khi `find` kịp thấy nó.

| Điều kiện | Khớp |
| --- | --- |
| `-name 'M'`, `-iname 'M'` | Tên tệp khớp mẫu; `-iname` không phân biệt hoa thường |
| `-path 'M'` | Cả đường dẫn khớp mẫu |
| `-type f`, `d`, `l` | Tệp thường, thư mục, soft link |
| `-size +10M`, `-size -4k` | Lớn hơn 10 MB, nhỏ hơn 4 KB (xem lưu ý dưới) |
| `-mtime -7`, `-mmin -30` | Sửa trong 7 ngày, trong 30 phút vừa qua |
| `-newer t` | Mới hơn tệp `t` |
| `-empty` | Tệp hoặc thư mục rỗng |
| `-maxdepth 1` | Không đi sâu hơn một tầng; đặt đầu tiên |

Dấu `+` là nhiều hơn, `-` là ít hơn, không dấu là đúng bằng. Với `-size`, `find` làm tròn cỡ **lên** đơn vị rồi mới so, nên `-size -1M` chỉ khớp tệp rỗng. Muốn chính xác thì dùng đơn vị nhỏ: `-size -1048576c` tính theo byte.

## 2. Ghép điều kiện

`!` là không, `-o` là hoặc. Hễ có `-o` thì dùng ngoặc, và phải viết `\(` `\)` để shell không hiểu nhầm:

```console
$ find webshop -type f ! -name '*.jpg' | sort
webshop/README.txt
webshop/docs/doi-tra.md
webshop/docs/giao hang.md
webshop/nhat-ky/app.log
webshop/sach.csv
$ find webshop \( -name '*.csv' -o -name '*.log' \) -size -1000c
webshop/nhat-ky/app.log
webshop/sach.csv
```

Thiếu ngoặc, `A -o B -size …` được hiểu là `A, hoặc (B và -size …)`, vì phép **và** được ghép trước.

Bỏ qua cả một thư mục có hai cách. Cách dễ nhớ là lọc theo đường dẫn; cách nhanh hơn là `-prune`, vì `find` không đi vào đó:

```console
$ find webshop -type f ! -path 'webshop/anh/*' | wc -l
5
$ find webshop -path webshop/anh -prune -o -type f -print | wc -l
5
```

Tìm trên cả máy sẽ gặp nhiều thư mục bạn không được đọc. Thêm `2> /dev/null` để bớt ồn, sau khi đã nhìn lỗi một lần.

## 3. Làm việc trên kết quả

Có ba cách đưa kết quả cho lệnh khác.

**Hành động của `find`.** `{}` là chỗ của tên tệp:

```console
$ find webshop -name '*.md' -exec wc -l {} \;
1 webshop/docs/doi-tra.md
1 webshop/docs/giao hang.md
$ find webshop -name '*.md' -exec wc -l {} +
 1 webshop/docs/doi-tra.md
 1 webshop/docs/giao hang.md
 2 total
```

`\;` chạy lệnh cho **từng tệp**, `+` gom nhiều tệp vào **một lần** chạy nên nhanh hơn và cho dòng tổng. `-delete` xoá những gì khớp. Đặt nó ở **cuối**: `find . -delete -name '*.tmp'` xoá mọi thứ trước khi xét tên.

**`xargs`** đổi dữ liệu từ stdin thành tham số:

```console
$ printf '%s\n' a b c d e | xargs -n 2 echo nhóm:
nhóm: a b
nhóm: c d
nhóm: e
$ find webshop -name '*.jpg' | xargs ls -s
4 webshop/anh/bia-1.jpg  4 webshop/anh/bia-2.jpg  4 webshop/anh/bia-3.jpg
$ find webshop -name '*.md' | xargs wc -l
 1 webshop/docs/doi-tra.md
wc: webshop/docs/giao: No such file or directory
wc: hang.md: No such file or directory
 1 total
```

Lệnh cuối hỏng, vì `xargs` tách ở cả dấu cách nên `giao hang.md` bị xé làm hai. Tên tệp trên Linux được phép chứa mọi ký tự trừ `/` và ký tự rỗng. Vậy hãy dùng ký tự rỗng làm ranh giới:

```console
$ find webshop -name '*.md' -print0 | xargs -0 wc -l
 1 webshop/docs/doi-tra.md
 1 webshop/docs/giao hang.md
 2 total
```

```mermaid
flowchart TB
    subgraph X["-print | xargs"]
        X1["giao hang.md"] --> X2["giao"] & X3["hang.md"]
    end
    subgraph Y["-print0 | xargs -0"]
        Y1["giao hang.md␀"] --> Y2["giao hang.md"]
    end
```

| Tuỳ chọn của `xargs` | Việc |
| --- | --- |
| `-0` | Tách ở ký tự rỗng, đi cặp với `-print0` |
| `-d '\n'` | Chỉ tách ở cuối dòng |
| `-n 5` | Nhiều nhất 5 tham số mỗi lần chạy |
| `-I{}` | Đặt tham số vào chỗ `{}`, mỗi lần một tham số |
| `-r` | Không có dữ liệu thì không chạy |
| `-P 4` | Chạy 4 tiến trình song song |

**Vòng lặp**, khi mỗi tệp cần vài bước: xem phần sau.

Trước mọi hành động xoá, hãy chạy riêng phần tìm và đọc danh sách. Thói quen này tránh được phần lớn các lần xoá nhầm.

## 4. Đổi tên hàng loạt

`mv *.jpeg *.jpg` không chạy như bạn nghĩ, vì `mv` không hiểu mẫu. Cần một vòng lặp, mỗi vòng tính ra tên mới:

```console
$ cd webshop/anh
$ for f in *.jpg; do echo mv "$f" "${f%.jpg}.jpeg"; done
mv bia-1.jpg bia-1.jpeg
mv bia-2.jpg bia-2.jpeg
mv bia-3.jpg bia-3.jpeg
```

`echo` cho bạn xem trước. Thấy đúng thì bấm mũi tên lên, bỏ `echo`, chạy thật.

Bash cắt và thay chữ ngay trong `${…}`:

| Viết | Với `f="Anh bia 01.JPG"` | Kết quả |
| --- | --- | --- |
| `${f%.JPG}` | Bỏ phần khớp ở **cuối** | `Anh bia 01` |
| `${f#Anh }` | Bỏ phần khớp ở **đầu** | `bia 01.JPG` |
| `${f/ /-}` | Thay chỗ khớp đầu tiên | `Anh-bia 01.JPG` |
| `${f// /-}` | Thay mọi chỗ khớp | `Anh-bia-01.JPG` |
| `${f,,}`, `${f^^}` | Viết thường, viết hoa | `anh bia 01.jpg`, `ANH BIA 01.JPG` |
| `${f:0:3}` | 3 ký tự từ vị trí 0 | `Anh` |
| `${f##*/}`, `${f%/*}` | Với đường dẫn: chỉ tên tệp, chỉ thư mục | |

Mẹo nhớ: trên bàn phím, `#` nằm bên trái `$` nên cắt bên trái; `%` nằm bên phải nên cắt bên phải.

Thêm số 0 để `ls` xếp đúng thứ tự:

```console
$ printf '%03d\n' 7
007
$ n=12; echo "chuong-$(printf '%03d' "$n").txt"
chuong-012.txt
```

Có tệp cần bỏ qua thì đặt điều kiện trước `&&`; vế sau chỉ chạy khi điều kiện đúng:

```console
$ for f in *; do [ -f "$f" ] && echo "$f là tệp"; done
bia-1.jpg là tệp
bia-2.jpg là tệp
bia-3.jpg là tệp
$ m=2026-08; [[ $m < 2026-09 ]] && echo "$m là tháng cũ"
2026-08 là tháng cũ
```

`[ -f x ]` đúng khi `x` là tệp, `[ -d x ]` khi là thư mục, `[ -e x ]` khi có thứ gì mang tên đó. Trong `[[ … ]]`, `<` so hai chuỗi theo thứ tự từ điển. Module 14 học kỹ phần này.

Ba điều cần nhớ khi đổi tên thật:

- Luôn viết `"$f"` có nháy.
- `mv` đè lên tệp trùng tên mà không hỏi. Dùng `mv -n` để từ chối đè, `mv -i` để được hỏi.
- Muốn đi qua mọi tầng thì `shopt -s globstar` rồi lặp trên `**/*.htm`, hoặc dùng `find … -exec bash -c '…' _ {} \;`.

## 5. Đóng gói và nén

Đây là hai việc khác nhau. **`tar`** gom nhiều tệp thành một, giữ tên, quyền, giờ sửa và soft link. **`gzip`**, **`xz`**, **`zstd`** làm một tệp nhỏ lại. `tar` gọi chương trình nén giúp bạn:

```console
$ tar -czf shop.tar.gz webshop
$ tar -tzf shop.tar.gz | head -4
webshop/
webshop/docs/
webshop/docs/doi-tra.md
webshop/docs/giao hang.md
$ mkdir mo && tar -xf shop.tar.gz -C mo
$ ls mo
webshop
```

| Chữ | Nghĩa |
| --- | --- |
| `c`, `t`, `x` | Tạo, liệt kê, mở. Mỗi lần dùng một chữ |
| `f TÊN` | Tên gói, đứng ngay sau `f` |
| `z`, `J`, `--zstd` | Nén gzip, xz, zstd. Khi mở, `tar` tự nhận ra kiểu nén |
| `v` | In tên từng tệp |
| `-C THƯ-MỤC` | Đổi chỗ đứng trước khi làm |
| `--exclude='M'` | Bỏ qua; đặt trước tên thứ cần đóng |

Hai quy tắc giúp người nhận gói không khổ:

- **Đứng ở thư mục cha rồi đóng gói bằng đường dẫn tương đối.** Gói mở ra gọn trong một thư mục.
- **Xem bằng `t` trước khi mở bằng `x`.** Gói lạ có thể rải tệp khắp chỗ bạn đứng, hoặc đè lên tệp trùng tên.

Chọn cách nén:

| Kiểu | Khi nào |
| --- | --- |
| `gzip` (`.gz`) | Mặc định. Nhanh, máy nào cũng mở được |
| `xz` (`.xz`) | Cần nhỏ nhất, chấp nhận nén chậm: bản phát hành, lưu lâu |
| `zstd` (`.zst`) | Nhanh hơn gzip mà nhỏ hơn hoặc bằng; cần cài thêm trên máy cũ |
| `zip` | Gửi cho người dùng Windows; vừa gom vừa nén, nhớ `-r`. Chạy lại thì nó thêm vào gói cũ |

`gzip tep` thay `tep` bằng `tep.gz`; thêm `-k` để giữ bản gốc. `zcat`, `zless`, `zgrep` đọc thẳng tệp `.gz`. Ảnh JPEG, video, tệp `.docx` đã nén sẵn nên nén lần nữa gần như không nhỏ đi.

## 6. Xoá sau khi lưu, theo đúng thứ tự

Dọn dữ liệu cũ luôn gồm ba bước: lưu, **kiểm**, rồi mới xoá. Nối chúng bằng `&&` để bước sau chỉ chạy khi bước trước thành công:

```console
$ tar -czf anh.tar.gz -C webshop anh && gzip -t anh.tar.gz && echo gói tốt
gói tốt
$ head -c 100 anh.tar.gz > cut.tar.gz
$ gzip -t cut.tar.gz; echo "mã $?"

gzip: cut.tar.gz: unexpected end of file
mã 1
```

`gzip -t` đọc hết gói và so mã kiểm tra (CRC), nên phát hiện được gói bị cắt cụt hay sai bit. Nó không biết gói có đủ những tệp bạn cần hay không; việc đó phải xem bằng `tar -t`, hoặc so từng tệp:

```console
$ tar -df anh.tar.gz -C webshop && echo giống hệt
giống hệt
$ echo thêm >> webshop/anh/bia-1.jpg
$ tar -df anh.tar.gz -C webshop
…
anh/bia-1.jpg: Size differs
```

`cmp -s a b` so hai tệp mà không in gì, exit code 0 khi giống hệt.

## 7. Bảng tra nhanh

| Muốn | Gõ |
| --- | --- |
| Tìm theo tên ở mọi tầng | `find . -iname '*.csv'` |
| Tệp lớn hơn 100 MB | `find / -xdev -type f -size +100M 2> /dev/null` |
| Tệp sửa trong 30 phút qua | `find . -type f -mmin -30` |
| Bỏ qua một thư mục | `find . -path ./node_modules -prune -o -type f -print` |
| Xoá những gì tìm được | `find . -type f -name '*.tmp' -delete` |
| Chạy lệnh trên mọi kết quả | `find . -name '*.log' -exec gzip {} +` |
| Đưa sang lệnh khác, an toàn | `find . -print0 \| xargs -0 lệnh` |
| Mỗi lần 5 tham số | `xargs -n 5 lệnh < ds` |
| Tệp nào chứa chữ này | `grep -rl 'chữ' .` |
| Xem trước việc đổi tên | `for f in *.a; do echo mv "$f" "${f%.a}.b"; done` |
| Thêm số 0 | `printf '%03d' 7` |
| Đóng gói | `tar -czf goi.tar.gz thu-muc` |
| Xem gói, mở gói vào chỗ khác | `tar -tf goi.tar.gz`, `tar -xf goi.tar.gz -C dich` |
| Lấy một tệp từ gói | `tar -xf goi.tar.gz duong/dan/tep` |
| Kiểm gói còn tốt | `gzip -t goi.tar.gz` |
| Đọc tệp nén | `zcat t.gz`, `zgrep chữ t.gz` |

## 8. Tài liệu tham khảo

- [GNU Findutils](https://www.gnu.org/software/findutils/manual/html_mono/find.html), nhất là phần "Deleting Files" và "Safe File Name Handling".
- [GNU tar manual](https://www.gnu.org/software/tar/manual/tar.html).
- [Bash Reference Manual: Shell Parameter Expansion](https://www.gnu.org/software/bash/manual/html_node/Shell-Parameter-Expansion.html).
- [UsingFind](https://mywiki.wooledge.org/UsingFind) và [BashFAQ 030](https://mywiki.wooledge.org/BashFAQ/030) (đổi tên hàng loạt) của Greg's Wiki.
- Trong phòng tập: `man find`, `man xargs`, `man tar`, `man gzip`.
