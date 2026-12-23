# Lời giải: M05 Sao lưu và khám máy bằng script

## 1. Sao lưu

```bash
#!/bin/bash
set -euo pipefail
nguon=${1%/}
dich=$2
if [ ! -d "$nguon" ]; then
    echo "Không có thư mục: $nguon" >&2
    exit 1
fi
mkdir -p "$dich"
ten=$(basename "$nguon")
tep=$dich/$ten-$(date +%Y%m%d-%H%M%S).tar.gz
trap 'rm -f "$tep.tam"' EXIT
tar -czf "$tep.tam" -C "$(dirname "$nguon")" -- "$ten"
mv "$tep.tam" "$tep"
echo "$tep"
```

`-C` để trong gói chỉ có `web/…`, không có cả đường dẫn `srv/web/…`. Ghi ra tên tạm rồi đổi tên: gặp tệp không đọc được, `tar` trả mã lỗi, `set -e` dừng script và `trap` dọn bản dở.

## 2. Dọn bản cũ

```bash
#!/bin/bash
if ! [[ $3 =~ ^[1-9][0-9]*$ ]]; then
    echo "Cách dùng: $0 THƯ-MỤC TÊN SỐ (từ 1 trở lên)" >&2
    exit 2
fi
cd "$1" || exit 1
ds=("$2"-[0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9]-[0-9][0-9][0-9][0-9][0-9][0-9].tar.gz)
[ -e "${ds[0]}" ] || exit 0
for ((i = 0; i < ${#ds[@]} - $3; i++)); do
    rm -- "${ds[i]}" && echo "${ds[i]}"
done
```

Mẫu ghi đủ từng chữ số nên `web-cu-…` và `web-moi.tar.gz` không khớp. Không dùng giờ sửa của tệp: chép kho sang máy khác là mọi bản cùng một giờ.

## 3. Kiểm bản đã lưu

```bash
#!/bin/bash
ma=0
for f in "$1"/*.tar.gz; do
    [ -e "$f" ] || exit 1
    if ds=$(tar -tvzf "$f" 2> /dev/null) && grep -q '^-' <<< "$ds"; then
        echo "tốt $(basename "$f")"
    else
        echo "hỏng $(basename "$f")"
        ma=1
    fi
done
exit "$ma"
```

`tar -t` đọc tới cuối nên bắt được bản cụt và bản sai mã kiểm. Một gói chỉ có thư mục trống vẫn đọc được trọn vẹn, vì vậy phải tìm thêm dòng bắt đầu bằng `-`.

## 4. Khám máy

```bash
#!/bin/bash
ma=0
while IFS= read -r dong || [ -n "$dong" ]; do
    case $dong in '' | '#'*) continue ;; esac
    gia_tri=${dong#*=}
    truoc=${gia_tri%:*}
    so=${gia_tri##*:}
    ket=LỖI
    case $dong in
        dia=*)
            dung=$(df --output=pcent -- "$truoc" 2> /dev/null | tail -1 | tr -dc 0-9)
            [ -n "$dung" ] && [ "$dung" -le "$so" ] && ket=TỐT ;;
        tien-trinh=*)
            ps -eo comm= | grep -qxF -- "$gia_tri" && ket=TỐT ;;
        tep=*)
            [ -n "$(find "$truoc" -maxdepth 0 -mmin "-$so" 2> /dev/null)" ] && ket=TỐT ;;
    esac
    echo "$ket $dong"
    [ "$ket" = TỐT ] || ma=1
done < /etc/kham.conf
exit "$ma"
```

Hai bẫy: `pgrep -f ban-sach` khớp cả `ban-sach-phu`, và `ps aux | grep ban-sach` khớp cả chính lệnh `grep`. Đường dẫn có thể chứa dấu hai chấm nên cắt từ bên phải: `%:*` và `##*:`.

## 5. Script đêm

```bash
#!/bin/bash
exec 9> /tmp/dem.khoa
flock -n 9 || { echo "Đang có một bản khác chạy" >&2; exit 75; }

set -e
trap 'rm -f /tmp/dem.tam' EXIT
echo "bắt đầu $(date +%T)" > /tmp/dem.tam
chup-du-lieu --tat-ca
sao-luu-dem /srv "/kho dem"
gui-ban-sao "/kho dem"
```

Thứ tự quyết định: lấy khoá **trước**, đặt `trap` **sau**. Đảo lại thì bản thứ hai thoát ra với mã 75 và xoá luôn tệp tạm của bản đang chạy.

Cách khác cũng đạt: `awk`, `sort` và `head -n -SỐ` thay cho mảng ở việc 2; `&&` nối ba lệnh ở việc 5.
