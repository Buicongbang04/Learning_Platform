# Lập trình shell

Mọi thứ bạn đã gõ từ module 00 tới giờ đều có thể nằm trong một tệp và chạy lại được. Module này đi từ tệp ba dòng tới script dám để chạy lúc nửa đêm: nhận tham số, xử lý mọi tên tệp, báo lỗi đúng chỗ, và không để lại rác khi hỏng.

Mở phòng tự do bằng `uv run python -m linuxkit play`. Dấu … trong kết quả là phần sẽ khác trên máy bạn.

Sau module này bạn làm được:

- Viết script nhận tham số, tuỳ chọn, và trả mã thoát đúng.
- Lặp qua tệp và dữ liệu mà không vỡ vì dấu cách.
- Tìm lỗi trong script của mình và của người khác.
- Viết script chạy lại bao nhiêu lần cũng an toàn.

## 1. Từ dòng lệnh tới script

```console
$ printf '%s\n' '#!/bin/bash' 'echo "Chào $1, bạn đưa vào $# tham số"' > chao.sh
$ ./chao.sh Lan
bash: ./chao.sh: Permission denied
$ chmod +x chao.sh; ./chao.sh "Lan Anh" 5
Chào Lan Anh, bạn đưa vào 2 tham số
```

- **Dòng `#!/bin/bash`** nói cho kernel biết dùng chương trình nào để chạy tệp. Thiếu nó, `sh` có thể được dùng thay và nhiều thứ trong module này sẽ hỏng.
- **`./`** vì thư mục hiện tại không nằm trong `PATH` (module 02).

| Biến | Là |
| --- | --- |
| `$1`, `$2`, `${10}` | Từng tham số |
| `$#` | Số tham số |
| `"$@"` | Mọi tham số, mỗi cái một phần riêng |
| `$0` | Đường dẫn của script |
| `$?` | Mã thoát của lệnh vừa chạy |
| `$$`, `$!` | PID của script, PID của việc nền gần nhất |

**Mã thoát**: 0 là thành công, 1–255 là lỗi. Theo thông lệ, 2 là gọi sai cách. Lời báo lỗi đi ra luồng lỗi, để ai hứng kết quả của script không nhận nhầm:

```bash
if [ $# -lt 1 ]; then
    echo "Cách dùng: $0 TÊN" >&2
    exit 2
fi
```

**Giá trị viết thẳng (literal).** Trong Bash mọi giá trị viết ra đều là chuỗi, chỉ khác ở cách đọc:

| Viết | Được |
| --- | --- |
| `'$x \n'` | Đúng từng ký tự |
| `"$x \n"` | Thay `$x`; `\n` vẫn là hai ký tự |
| `$'a\tb\n'` | `\t`, `\n` thành tab và xuống dòng thật |
| `42` trong `$(( ))` | Số thập phân |
| `010`, `0x1f` trong `$(( ))` | Hệ 8 (là 8), hệ 16 (là 31) |

Số có 0 ở đầu là cái bẫy khi tính ngày tháng: `$((08 + 1))` báo lỗi. Viết `$((10#08 + 1))`.

```console
$ printf '%s|' '$HOME' $'a\tb'; echo
$HOME|a	b|
$ echo $((010 + 1)) $((0x1f)) $((10#08 + 1))
9 31 9
```

**Biến đổi giá trị** ngay trong `${ }`:

```console
$ f=/srv/anh/bia.tar.gz
$ echo "${f##*/} ${f%/*} ${f##*.} ${f%%.*}"
bia.tar.gz /srv/anh gz /srv/anh/bia
$ echo "${khong_co:-mặc định} ${#f} ${f/anh/hinh} ${f:0:4}"
mặc định 19 /srv/hinh/bia.tar.gz /srv
```

| Viết | Được |
| --- | --- |
| `${x:-y}` | `x`, hoặc `y` nếu `x` trống |
| `${x:?lời báo}` | `x`, hoặc dừng script kèm lời báo |
| `${x#mẫu}`, `${x##mẫu}` | Bỏ ở đầu, đoạn ngắn nhất, dài nhất |
| `${x%mẫu}`, `${x%%mẫu}` | Bỏ ở cuối, ngắn nhất, dài nhất |
| `${x/cũ/mới}`, `${x//cũ/mới}` | Thay lần đầu, thay tất cả |
| `${x:2:3}`, `${x: -3}` | 3 ký tự từ vị trí 2; 3 ký tự cuối |
| `${#x}` | Số ký tự |
| `$((a * b))` | Tính số nguyên |

## 2. Điều kiện

`if` chạy một lệnh và nhìn mã thoát của nó. `[ … ]` cũng là một lệnh, nên cần dấu cách ở hai bên.

```console
$ if grep -q root /etc/passwd; then echo "có root"; else echo "không"; fi
có root
$ x="hai chữ"; if [ "$x" = "hai chữ" ] && [ -d /etc ]; then echo đúng; fi
đúng
$ [[ 9 > 70 ]] && echo "so theo chữ"; [ 9 -gt 70 ] || echo "so theo số"
so theo chữ
so theo số
```

| Hỏi | `[ ]` và `[[ ]]` |
| --- | --- |
| Tệp, thư mục, symlink, có tồn tại | `-f`, `-d`, `-L`, `-e` |
| Đọc, ghi, chạy được; có nội dung | `-r`, `-w`, `-x`, `-s` |
| Chuỗi trống, không trống | `-z "$x"`, `-n "$x"` |
| Chữ bằng, khác | `=`, `!=` |
| Số bằng, khác, lớn, bé | `-eq`, `-ne`, `-gt`, `-ge`, `-lt`, `-le` |
| Phủ định | `! ` |

`[[ ]]` chỉ có trong Bash. Nó không tách biến ở dấu cách, và có thêm `==` với mẫu, `=~` với regex, `&&` và `||` bên trong:

```bash
[[ $f == *.log ]]
[[ $n =~ ^[0-9]+$ ]]
```

`case` gọn hơn một chuỗi `if` khi so một giá trị với nhiều mẫu:

```bash
case "$1" in
    start | bat) bat_len ;;
    *.txt)       mo_tep "$1" ;;
    *)           echo "Không hiểu: $1" >&2; exit 2 ;;
esac
```

`lệnh1 && lệnh2 || lệnh3` không phải là `if … else`: `lệnh2` hỏng thì `lệnh3` cũng chạy.

## 3. Vòng lặp

```console
$ mkdir so; touch "so/ban hang.txt" so/kho.txt; for f in so/*.txt; do echo "[$f]"; done
[so/ban hang.txt]
[so/kho.txt]
$ printf 'áo,3\nquần,5\n' | while IFS=, read -r ten n; do echo "$ten: $n"; done
áo: 3
quần: 5
$ for ((i = 1; i <= 3; i++)); do echo -n "$i "; done; echo
1 2 3 
$ i=3; until [ "$i" -eq 0 ]; do echo -n "$i "; i=$((i - 1)); done; echo
3 2 1 
```

```mermaid
flowchart TD
    A{"Lặp qua cái gì?"} -->|"tệp"| B["for f in *.txt"]
    A -->|"tham số"| C["for x in &quot;$@&quot;"]
    A -->|"từng dòng"| D["while IFS= read -r dong"]
    A -->|"số lần"| E["for ((i = 1; i <= n; i++))"]
    A -->|"tới khi được"| F["until lệnh; do sleep 1; done"]
```

- `*.txt` không khớp gì thì vòng lặp chạy một lần với chính chuỗi `*.txt`. Thêm `[ -e "$f" ] || continue`, hoặc `shopt -s nullglob`.
- **Không lặp qua `$(ls)`** hay `$(find …)`: tên có dấu cách bị cắt đôi. Với `find`: `find … -print0 | while IFS= read -r -d '' f`.
- `read -r` giữ nguyên dấu `\`. `IFS=` giữ dấu cách ở đầu dòng.
- Dòng cuối thiếu dấu xuống dòng: `while read -r x || [ -n "$x" ]`.
- `lệnh | while …` chạy vòng lặp trong shell con, biến gán bên trong mất khi xong. Muốn giữ: `while …; done < <(lệnh)`.
- `break` thoát vòng lặp, `continue` sang lượt kế.

Với hàng nghìn dòng, `awk` nhanh hơn vòng lặp của shell rất nhiều. Vòng lặp hợp khi mỗi dòng cần gọi một lệnh khác.

## 4. Hàm, mảng, tuỳ chọn, dọn dẹp

**Hàm** có tham số riêng (`$1`, `$#`), trả mã thoát bằng `return`, trả dữ liệu bằng cách in ra. Biến trong hàm là biến chung, trừ khi có `local`.

```console
$ gap_doi() { local n=$1; echo $((n * 2)); }
$ n=giữ; echo "$(gap_doi 21) $n"
42 giữ
```

**Mảng** giữ danh sách mà không vỡ vì dấu cách:

```console
$ ds=("ban hang.log" a.log); ds+=(c.log); echo "${#ds[@]} phần tử, đầu tiên: ${ds[0]}"
3 phần tử, đầu tiên: ban hang.log
$ printf '[%s]\n' "${ds[@]}"
[ban hang.log]
[a.log]
[c.log]
$ declare -A gia=([ao]=90 [quan]=120); gia[mu]=45; echo "${gia[quan]}"; echo "${!gia[@]}" | wc -w
120
3
```

**Tuỳ chọn** kiểu `-v -n 3` thì dùng `getopts`. Trong chuỗi `vn:`, dấu hai chấm sau `n` nghĩa là `n` cần giá trị:

```bash
while getopts 'vn:' o; do
    case $o in
        v) chi_tiet=1 ;;
        n) so=$OPTARG ;;
        *) echo "Cách dùng: $0 [-v] [-n SỐ] TỆP" >&2; exit 2 ;;
    esac
done
shift $((OPTIND - 1))
```

**Dọn dẹp** bằng `trap`. Lệnh trong đó chạy khi script kết thúc, kể cả vì lỗi, `exit`, Ctrl-C hay `kill`:

```bash
tam=$(mktemp -d)
trap 'rm -rf "$tam"' EXIT
```

`trap` đặt ngay sau khi tạo thứ cần dọn. Không gì chặn được `kill -9`.

## 5. Gỡ lỗi

| Công cụ | Cho biết |
| --- | --- |
| `bash -n tệp` | Lỗi cú pháp, không chạy gì |
| `bash -x tệp` | Từng lệnh trước khi chạy, với giá trị thật |
| `set -x`, `set +x` | Như trên, cho một đoạn |
| `shellcheck tệp` | Những chỗ sẽ hỏng khi gặp dữ liệu lạ |

```console
$ printf '%s\n' '#!/bin/bash' 'gia=$1' 'thue=$((gia / 10))' 'echo $((gia + thua))' > tinh.sh
$ bash tinh.sh 500
500
$ bash -x tinh.sh 500
+ gia=500
+ thue=50
+ echo 500
500
$ bash -u tinh.sh 500
tinh.sh: line 4: thua: unbound variable
```

Dòng bắt đầu bằng `+` là lệnh thật mà Bash chạy. Ở đây `thua` không tồn tại, và trong `$(( ))` nó lặng lẽ thành 0. `-u` biến nó thành lỗi.

```console
$ printf '%s\n' '#!/bin/bash' 'rm $1' > xoa.sh; shellcheck -f gcc xoa.sh
xoa.sh:2:4: note: Double quote to prevent globbing and word splitting. [SC2086]
```

Ba công tắc đặt ở đầu script:

| Viết | Tác dụng |
| --- | --- |
| `set -e` | Dừng ở lệnh lỗi đầu tiên |
| `set -u` | Biến chưa đặt là lỗi |
| `set -o pipefail` | Pipe hỏng nếu bất kỳ khúc nào hỏng |

Thường viết chung: `set -euo pipefail`. Chúng có ích nhưng không thay được suy nghĩ:

- `-e` bỏ qua lệnh nằm trong `if`, `while`, trước `&&`, `||`.
- `grep` không tìm thấy gì cũng trả mã 1, và làm script dừng. Lệnh nào được phép hỏng thì viết `|| true`.
- `local x=$(lệnh)` luôn thành công, che mất lỗi của `lệnh`. Tách thành hai dòng.

## 6. Script đáng tin

```mermaid
flowchart LR
    A["Kiểm đầu vào<br/>sai thì dừng ngay"] --> B["Lấy khoá<br/>flock"]
    B --> C["Làm trên<br/>tệp tạm"]
    C --> D{"Tốt không?"}
    D -->|có| E["mv vào chỗ"]
    D -->|không| F["Giữ bản cũ,<br/>báo lỗi, mã ≠ 0"]
    E & F --> G["trap dọn<br/>tệp tạm"]
```

**Chạy lại an toàn (idempotent).** `mkdir -p`, `ln -sfn`, "chưa có thì mới thêm". Script hỏng giữa chừng rồi chạy lại phải về đúng chỗ, không nhân đôi thứ gì.

**Thay tệp trong một nháy.** Ghi ra tệp tạm **cùng thư mục**, xong mới `mv`. Người đọc luôn thấy một bản trọn vẹn.

**Chỉ một bản chạy.** `flock` nhờ kernel giữ khoá, mọi tiến trình đang giữ tệp chết thì khoá tự nhả. Lệnh con cũng thừa hưởng khoá; việc nền cần sống lâu hơn script thì đóng nó lại bằng `9>&-`:

```bash
exec 9> /run/lock/viec.khoa
flock -n 9 || { echo "Đang có bản khác chạy" >&2; exit 75; }
```

**Chạy song song có giới hạn.** `xargs -P 4 -n 1 lệnh < ds.txt`, hoặc `&` cùng `wait -n`. `wait` không tham số chờ mọi việc nền xong.

**Dữ liệu lạ không được thành lệnh.** Không `eval`, không `source` tệp mà người khác sửa được. Dùng `--` trước tên tệp: `rm -- "$f"` chịu được tên bắt đầu bằng dấu trừ.

**Chạy từ cron hay systemd thì khác.** `PATH` ngắn, thư mục hiện tại khác, không có terminal. Dùng đường dẫn đầy đủ, và thử trước bằng `env -i /bin/bash script.sh`.

**Khi nào thôi dùng shell.** Cần cấu trúc dữ liệu lồng nhau, tính toán số thực, gọi API nhiều bước, hoặc script vượt vài trăm dòng: chuyển sang Python. Shell giỏi nhất ở việc nối các lệnh lại.

## 7. Bảng tra nhanh

| Muốn | Viết |
| --- | --- |
| Khung mở đầu | `#!/bin/bash`, `set -euo pipefail` |
| Thiếu tham số thì dừng (mã 1) | `x=${1:?thiếu tên}` |
| Giá trị mặc định | `${1:-8080}` |
| Tên tệp, thư mục, đuôi | `${f##*/}`, `${f%/*}`, `${f##*.}` |
| Có tệp không, có phải số không | `[ -f "$f" ]`, `[[ $n =~ ^[0-9]+$ ]]` |
| Lặp qua tệp | `for f in *.txt; do …; done` |
| Đọc từng dòng | `while IFS= read -r d; do …; done < tệp` |
| Mảng | `ds=()`, `ds+=("$x")`, `"${ds[@]}"`, `${#ds[@]}` |
| Mảng tra theo tên | `declare -A gia`, `${gia[$ma]}` |
| Dọn khi kết thúc | `trap 'rm -rf "$tam"' EXIT` |
| Báo lỗi và dừng | `echo "…" >&2; exit 1` |
| Lệnh được phép hỏng | `lệnh \|\| true` |
| Tìm lỗi | `bash -n`, `bash -x`, `shellcheck` |
| Chỉ một bản chạy | `flock -n tệp lệnh` |
| Bốn việc một lúc | `xargs -P 4 -n 1 lệnh < ds.txt` |

## 8. Tài liệu tham khảo

- [Bash Guide của Greg Wooledge](https://mywiki.wooledge.org/BashGuide), nhất là [BashPitfalls](https://mywiki.wooledge.org/BashPitfalls).
- [GNU Bash Manual](https://www.gnu.org/software/bash/manual/bash.html).
- [ShellCheck wiki](https://www.shellcheck.net/wiki/): mỗi mã SC một trang giải thích.
- [Google Shell Style Guide](https://google.github.io/styleguide/shellguide.html).
- Trong phòng tập: `help [[`, `help getopts`, `help trap`, `man bash`, `man flock`.
- Bước tiếp theo, script cho production có log, test và đóng gói: [DevOps module 02](../../../devops/modules/02-scripting/README.md).
