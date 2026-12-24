# Lời giải: Script đầu tiên

Mỗi script bắt đầu như nhau:

```bash
#!/bin/bash
if [ $# -ne 2 ]; then
    echo "Cách dùng: $0 DÀI RỘNG" >&2
    exit 2
fi
```

| Nhiệm vụ | Dòng chính |
| --- | --- |
| Chào | `echo "Chào $1!"` |
| Diện tích | `echo "Diện tích: $(($1 * $2))"` |
| Mặc định | `echo "${1:-${CONG:-8080}}"` |
| Tách tên | `dirname "$1"`, `basename "$1"`, `echo "${1##*.}"` |
| Mọi tham số | `for x in "$@"; do …; done` |

Cách khác cũng đạt: `while [ $# -gt 0 ]; do … shift; done`; `printf` thay cho `echo`; `case` để phân biệt đường dẫn có hay không có dấu `/`.

## Chỗ hay sai

- **Quên dấu nháy quanh `$1` và `$@`.** Chạy thử với tên một chữ thì đúng, gặp dấu cách là vỡ. Luôn thử với tên có dấu cách.
- **In lỗi ra luồng kết quả.** Người gọi `x=$(./dien-tich.sh)` sẽ nhận câu báo lỗi như thể là kết quả.
- **Quên `chmod +x`.** `bash chao.sh` vẫn chạy, `./chao.sh` thì báo "Permission denied".
- **Viết `i = 0`.** Có dấu cách thì Bash hiểu `i` là tên lệnh.
