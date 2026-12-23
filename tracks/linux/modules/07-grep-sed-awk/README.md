# grep, sed, awk và jq

Bốn công cụ này trả lời phần lớn câu hỏi về log và dữ liệu trên một máy lạ, nơi bạn không cài thêm được gì. `grep` chọn dòng, `sed` sửa dòng, `awk` hiểu cột và biết tính, `jq` đọc JSON.

Mở phòng tự do bằng `uv run python -m linuxkit play` và gõ theo các ví dụ. Ví dụ của mỗi phần bắt đầu ở thư mục nhà, nên hãy gõ `cd` trước khi sang phần mới.

Sau module này bạn làm được:

- Viết biểu thức chính quy khớp đúng thứ cần tìm, không khớp nhầm.
- Sửa hàng loạt tệp cấu hình mà có đường lui.
- Tính tổng, trung bình, gom nhóm, nối hai bảng bằng `awk`.
- Rút dữ liệu từ JSON và từ log có định dạng chưa gặp bao giờ.

```mermaid
flowchart TD
    Q{"Cần gì?"} -->|"chọn dòng"| G["grep"]
    Q -->|"sửa chữ trên dòng"| S["sed"]
    Q -->|"cột, điều kiện, phép tính"| A["awk"]
    Q -->|"dữ liệu JSON"| J["jq"]
    G --> P["Nối bằng pipe với<br/>sort, uniq, cut"]
    S --> P
    A --> P
    J --> P
```

## 1. grep: chọn dòng

```console
$ grep ERROR webshop/nhat-ky/app.log
2026-12-01 09:15:02 ERROR khong ket noi duoc database
$ grep -c INFO webshop/nhat-ky/app.log
2
$ grep -n -i error webshop/nhat-ky/app.log
3:2026-12-01 09:15:02 ERROR khong ket noi duoc database
$ grep -rl sách webshop
webshop/README.txt
```

| Tuỳ chọn | Việc |
| --- | --- |
| `-i`, `-v` | Không phân biệt hoa thường; lấy dòng **không** khớp |
| `-c`, `-l`, `-q` | Đếm dòng; chỉ in tên tệp; không in gì, chỉ cho exit code |
| `-n` | Kèm số dòng |
| `-w`, `-x` | Khớp trọn từ; khớp trọn dòng |
| `-o` | Chỉ in phần khớp, mỗi phần một dòng |
| `-r` | Đi vào mọi tầng thư mục |
| `-A 3`, `-B 3`, `-C 3` | Thêm 3 dòng sau, trước, cả hai phía |
| `-F` | Mẫu được hiểu nguyên văn, không phải biểu thức chính quy |
| `-E` | Biểu thức chính quy mở rộng: `+ ? \| ( ) { }` dùng được ngay |

Exit code của `grep` là 0 khi có dòng khớp, 1 khi không có, 2 khi lỗi. Nhờ vậy dùng được trong điều kiện: `grep -q root /etc/passwd && echo có`.

## 2. Biểu thức chính quy

Biểu thức chính quy (regex) là mẫu mô tả chuỗi. Nó **không phải glob**: trong glob `*` là chuỗi bất kỳ, còn trong regex `*` là "lặp lại thứ đứng trước".

| Mẫu | Khớp |
| --- | --- |
| `.` | Một ký tự bất kỳ |
| `\.` | Dấu chấm thật |
| `[abc]`, `[0-9]`, `[^"]` | Một ký tự trong tập; một ký tự **không** thuộc tập |
| `[[:space:]]`, `\s` | Khoảng trắng |
| `^`, `$` | Đầu dòng, cuối dòng |
| `\b` | Ranh giới từ |
| `a*`, `a+`, `a?` | Lặp từ 0, từ 1, 0 hoặc 1 lần (`+` `?` cần `-E`) |
| `a{3}`, `a{2,5}` | Lặp đúng 3, từ 2 tới 5 lần (cần `-E`) |
| `(a\|b)` | a hoặc b (cần `-E`) |

```console
$ grep -oE '[0-9]{2}:[0-9]{2}' webshop/nhat-ky/app.log
08:00
08:03
09:15
09:15
$ grep -E '^[^ ]+ 09:' webshop/nhat-ky/app.log
2026-12-01 09:15:02 ERROR khong ket noi duoc database
2026-12-01 09:15:32 INFO ket noi lai thanh cong
$ grep -vE '(INFO|WARN)' webshop/nhat-ky/app.log
2026-12-01 09:15:02 ERROR khong ket noi duoc database
```

Ba điều hay gây nhầm:

- **`*` và `+` tham lam**, khớp dài nhất có thể. Trên `a="1" b="2"`, mẫu `".*"` khớp từ nháy đầu tới nháy cuối. Viết `"[^"]*"` để dừng ở nháy gần nhất.
- **`a|b$` là `a` hoặc `b$`.** Muốn `$` áp cho cả hai thì viết `(a|b)$`.
- **Luôn bọc mẫu trong nháy đơn**, để shell không đụng tới `$`, `*`, `|`.

## 3. sed: sửa dòng

Lệnh dùng nhiều nhất là thay: `s/mẫu/thay/cờ`.

```console
$ sed 's/het hang/HẾT HÀNG/' webshop/nhat-ky/app.log
2026-12-01 08:00:12 INFO khoi dong
2026-12-01 08:03:41 WARN HẾT HÀNG sach 103
2026-12-01 09:15:02 ERROR khong ket noi duoc database
2026-12-01 09:15:32 INFO ket noi lai thanh cong
$ echo 'a-b-c' | sed 's/-/+/'
a+b-c
$ echo 'a-b-c' | sed 's/-/+/g'
a+b+c
$ echo '05/03/2026' | sed -E 's#([0-9]+)/([0-9]+)/([0-9]+)#\3-\2-\1#'
2026-03-05
```

- Không có `g` thì mỗi dòng chỉ thay chỗ đầu tiên.
- Ký tự ngay sau `s` là dấu ngăn cách. Mẫu có `/` thì đổi sang `,` hoặc `#`.
- `( )` ghi nhớ phần khớp, `\1` gọi lại. `&` là toàn bộ phần khớp.

Đặt **địa chỉ** phía trước để chỉ làm trên một số dòng:

```console
$ sed -n '2,3p' webshop/sach.csv
101,Dế Mèn phiêu lưu ký,45000,12
102,Số đỏ,62000,3
$ sed '1d' webshop/sach.csv
101,Dế Mèn phiêu lưu ký,45000,12
102,Số đỏ,62000,3
103,Tắt đèn,38000,0
104,Lão Hạc,30000,7
105,Nhật ký trong tù,55000,3
$ sed -n '/WARN/,/ERROR/p' webshop/nhat-ky/app.log
2026-12-01 08:03:41 WARN het hang sach 103
2026-12-01 09:15:02 ERROR khong ket noi duoc database
$ sed '/^103/s/,0$/,20/' webshop/sach.csv
ma,ten_sach,gia,so_luong
101,Dế Mèn phiêu lưu ký,45000,12
102,Số đỏ,62000,3
103,Tắt đèn,38000,20
104,Lão Hạc,30000,7
105,Nhật ký trong tù,55000,3
```

| Viết | Việc |
| --- | --- |
| `Nd`, `/mẫu/d` | Xoá dòng N; xoá dòng khớp |
| `/a/,/b/d` | Xoá từ dòng khớp a tới dòng khớp b |
| `-n '…p'` | Chỉ in những dòng được chọn |
| `/mẫu/s/x/y/` | Chỉ thay trên những dòng khớp |
| `$` làm địa chỉ | Dòng cuối: `sed '$d'` |

`-i` sửa thẳng vào tệp. Quy trình an toàn: chạy không có `-i` để nhìn, rồi `sed -i.bak …`, rồi `diff t.bak t`. Trên macOS, `sed -i` bắt buộc có đuôi đi kèm (`-i ''`), nên lệnh chép từ Linux sang sẽ lỗi.

## 4. awk: cột và phép tính

`awk` đọc từng dòng, tách sẵn thành cột, rồi chạy các cặp `điều kiện {việc}`:

```console
$ awk '{print $3, $2}' webshop/nhat-ky/app.log
INFO 08:00:12
WARN 08:03:41
ERROR 09:15:02
INFO 09:15:32
$ awk -F, 'NR > 1 && $4 < 5 {print $2, "còn", $4}' webshop/sach.csv
Số đỏ còn 3
Tắt đèn còn 0
Nhật ký trong tù còn 3
$ awk -F, 'NR > 1 {t += $3 * $4} END {print t}' webshop/sach.csv
1101000
```

| Tên | Nghĩa |
| --- | --- |
| `$0`, `$1`, `$NF` | Cả dòng, cột 1, cột cuối |
| `NR`, `NF` | Số thứ tự dòng, số cột của dòng |
| `-F,` | Dấu ngăn cách khi đọc |
| `-v OFS=,` | Dấu ngăn cách khi in bằng dấu phẩy trong `print` |
| `-v n=5` | Đưa giá trị từ shell vào biến `n` |
| `BEGIN {…}`, `END {…}` | Chạy trước dòng đầu, sau dòng cuối |

Không có `{…}` thì `awk` in cả dòng. Không có điều kiện thì làm với mọi dòng. Biến chưa gán có giá trị 0 hoặc chuỗi rỗng, nên `t += $3` không cần khởi tạo.

`printf` cho bạn định dạng số:

```console
$ awk -F, 'NR > 1 {t += $3; n++} END {printf "%.1f\n", t / n}' webshop/sach.csv
46000.0
```

`$2 == "NA"` so bằng, `$2 ~ /^29C/` so với regex, `!~` là không khớp. Cả hai vế trông như số thì `awk` so theo số, nếu không thì so theo chữ. Đó là lý do nên loại dòng tiêu đề bằng `NR > 1`.

Cần rẽ nhánh bên trong ngoặc nhọn thì dùng `if`:

```console
$ awk -F, 'NR > 1 {if ($4 == 0) print $2, "hết"; else print $2, $4}' webshop/sach.csv
Dế Mèn phiêu lưu ký 12
Số đỏ 3
Tắt đèn hết
Lão Hạc 7
Nhật ký trong tù 3
```

Trên Debian và Ubuntu, `awk` là `mawk`: nhanh, nhưng bản trong phòng tập có vài khác biệt, và không cái nào báo lỗi:

- Regex không hiểu `{3}`, `\s`, `\b`. Viết `[[:space:]]` thay cho `\s`.
- `length` đếm byte, nên chữ có dấu dài hơn bạn nghĩ.
- `printf "%d"` dừng ở 2147483647. Tổng tiền lớn thì dùng `printf "%.0f"`.

Cần những thứ đó thì cài `gawk`.

## 5. awk: mảng và hai tệp

Mảng của `awk` nhận chuỗi làm khoá. Đó là toàn bộ bí quyết của gom nhóm:

```console
$ awk '{d[$3]++} END {for (k in d) print k, d[k]}' webshop/nhat-ky/app.log | sort
ERROR 1
INFO 2
WARN 1
$ printf '%s\n' b a b c a | awk '!thay[$0]++'
b
a
c
```

`for (k in d)` đi qua các khoá theo thứ tự **không xác định**, nên nối thêm `sort`. `!thay[$0]++` đúng ở lần đầu gặp mỗi dòng: bỏ trùng mà giữ thứ tự.

Đọc hai tệp, tệp đầu làm bảng tra:

```console
$ printf '%s\n' 101,30 104,5 > giam.csv
$ awk -F, 'NR == FNR {g[$1] = $2; next} $1 in g {print $2, g[$1] "%"}' giam.csv webshop/sach.csv
Dế Mèn phiêu lưu ký 30%
Lão Hạc 5%
```

```mermaid
flowchart LR
    A["Tệp 1: giam.csv<br/>NR == FNR đúng"] -->|"ghi vào mảng g, next"| G[("g[101]=30<br/>g[104]=5")]
    B["Tệp 2: sach.csv<br/>NR == FNR sai"] --> C{"$1 có trong g?"}
    G --> C
    C -->|có| D["in tên và mức giảm"]
```

`NR` đếm dòng qua mọi tệp, `FNR` đếm lại từ đầu ở mỗi tệp, nên chúng chỉ bằng nhau khi đang đọc tệp đầu.

Log dạng `tên=giá trị` với thứ tự trường thay đổi thì biến mỗi dòng thành một bảng tra:

```console
$ echo 'xe=29C phut=70 tt=XONG' | awk '{for (i = 1; i <= NF; i++) {split($i, a, "="); f[a[1]] = a[2]}; print f["tt"], f["phut"]}'
XONG 70
```

## 6. jq: đọc JSON

`grep` và `sed` không hiểu JSON: chỉ cần tệp được định dạng khác đi là lệnh hỏng. `jq` thì hiểu.

```console
$ echo '[{"ten":"Lan","diem":7},{"ten":"An","diem":9}]' > d.json
$ jq . d.json | head -4
[
  {
    "ten": "Lan",
    "diem": 7
$ jq -r '.[].ten' d.json
Lan
An
$ jq -c '.[] | select(.diem > 8)' d.json
{"ten":"An","diem":9}
$ jq '[.[].diem] | add / length' d.json
8
$ jq -r '.[] | [.ten, .diem] | @csv' d.json
"Lan",7
"An",9
```

| Viết | Việc |
| --- | --- |
| `.a.b`, `.a[0]` | Đi vào trường, vào phần tử |
| `.[]` | Tách mảng thành từng phần tử |
| `\|` | Đưa kết quả sang bước sau, bên trong chương trình jq |
| `select(đk)` | Giữ phần tử đúng điều kiện |
| `map(f)` | Áp f cho mọi phần tử, trả về mảng |
| `add`, `length`, `keys` | Cộng, đếm, danh sách khoá |
| `"\(.a) x"` | Ghép giá trị vào chuỗi |
| `.a = 5` | In bản đã sửa |
| `-r`, `-c`, `-s` | Chuỗi thô; mỗi kết quả một dòng; gom mọi đối tượng thành một mảng |

`jq` không sửa tại chỗ. Ghi ra tệp khác rồi `mv`: `jq '.a = 5' t > /tmp/t && mv /tmp/t t`.

## 7. Bảng tra nhanh

| Muốn | Gõ |
| --- | --- |
| Dòng có chữ, kèm số dòng | `grep -n chữ t` |
| Bỏ chú thích và dòng trống | `grep -vE '^\s*(#\|$)' t` |
| Rút mọi địa chỉ IP | `grep -oE '([0-9]{1,3}\.){3}[0-9]{1,3}' t` |
| Tệp nào chứa chữ này | `grep -rl chữ thu-muc` |
| Lỗi kèm 5 dòng sau | `grep -A5 ERROR t` |
| Thay mọi chỗ, giữ bản cũ | `sed -i.bak 's/cũ/mới/g' t` |
| In dòng 40 tới 60 | `sed -n '40,60p' t` |
| Xoá một khối | `sed '/đầu/,/cuối/d' t` |
| Cột cuối | `awk '{print $NF}' t` |
| Lọc theo số | `awk -F, '$4 > 100' t` |
| Tổng một cột | `awk '{t += $2} END {printf "%.0f\n", t}' t` |
| Gom nhóm và cộng | `awk '{t[$1] += $2} END {for (k in t) print k, t[k]}' t` |
| Bỏ trùng, giữ thứ tự | `awk '!a[$0]++' t` |
| Xem JSON cho dễ đọc | `jq . t` |
| Lấy một trường | `jq -r '.[].ten' t` |
| Lọc JSON | `jq '.[] \| select(.a > 5)' t` |

## 8. Tài liệu tham khảo

- [GNU grep](https://www.gnu.org/software/grep/manual/grep.html), [GNU sed](https://www.gnu.org/software/sed/manual/sed.html), [GNU awk](https://www.gnu.org/software/gawk/manual/gawk.html).
- [jq Manual](https://jqlang.github.io/jq/manual/) và [jq playground](https://play.jqlang.org/).
- [regex101](https://regex101.com/): giải thích từng phần của một regex. Chú ý nó dùng cú pháp PCRE, gần với `grep -P` hơn `grep -E`.
- Trong phòng tập: `man grep`, `man sed`, `man mawk`, `man 7 regex`, `man jq`.
