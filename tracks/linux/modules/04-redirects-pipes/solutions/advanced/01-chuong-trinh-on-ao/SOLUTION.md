# Lời giải: Thuần hoá một chương trình ồn ào

```bash
may-in > du-lieu.txt 2> >(grep '^LỖI' > loi.txt)
may-in 2>&1 > /dev/null | sort | uniq -c | sort -rn | head -1 > top-loi.txt
may-in 2>&1 | tee day-du.txt | grep -c '^LỖI' > so-loi.txt
```

`chay.sh`:

```bash
may-in 2>&1 | tee nhat-ky.txt
exit ${PIPESTATUS[0]}
```

`im.sh`:

```bash
ra=$("$@" 2>&1)
ma=$?
if [ $ma -ne 0 ]; then echo "$ra"; fi
exit $ma
```

Cách khác cũng đạt: `set -o pipefail` thay cho `PIPESTATUS`; dùng `mktemp` kèm `trap` để dọn tệp tạm; ghi stderr ra `/tmp` rồi `grep`.

## Chỗ hay sai

- **`grep LỖI` không có `^`.** Dòng cảnh báo cũng nhắc tới chữ LỖI.
- **`> /dev/null 2>&1 | sort`.** Cả hai đường đều vào `/dev/null`, pipe trống trơn. Phải nối đường 2 vào pipe trước.
- **`exit $?` ở cuối `im.sh`.** Lúc đó `$?` là mã của `if`, không phải của lệnh. Lưu vào biến ngay sau khi chạy.
- **`$@` không có nháy.** Tham số `hai chữ` bị tách làm hai.
