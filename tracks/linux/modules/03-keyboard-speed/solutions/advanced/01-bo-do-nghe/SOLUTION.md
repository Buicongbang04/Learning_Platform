# Lời giải: Bộ đồ nghề cho một ngày làm việc

```bash
bk() { local f; for f in "$@"; do cp -a "$f" "$f.bak"; done; }

ghi() { echo "$(date +%F) $*" >> ~/nhat-ky.txt; }

duan() {
  mkdir -p "$1"/{src,docs} && cd "$1" && echo "# $1" > README.md
}

cdl() { cd "${1:-$HOME}" && ls -A; }

PS1='\w> '
```

Cách khác cũng đạt: `cp "$f"{,.bak}`; `printf` thay cho `echo`; `cd "$@" || return` rồi `ls -la`.

## Chỗ hay sai

- **`$@` không có nháy.** Tên có dấu cách bị tách. Luôn viết `"$@"`.
- **`"$1/{src,docs}"`.** Ngoặc nhọn trong nháy không được viết ra, nên bạn có một thư mục tên `{src,docs}`.
- **`cd "$1"` khi không có tham số.** `cd ""` trong Bash 5.2 đứng yên và báo thành công, nên phải tự đặt mặc định `${1:-$HOME}`.
- **`cd "$1"; ls`.** `cd` hỏng nhưng `ls` vẫn chạy, và bạn tưởng đang nhìn thư mục mới. Dùng `&&`.
- **Đặt `PS1` ở đầu `~/.bashrc`.** Đoạn mặc định của Debian phía dưới sẽ đè lên.
