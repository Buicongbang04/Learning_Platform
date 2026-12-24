# Lời giải: Lưu trữ bản ghi cũ

Chia theo tháng:

```bash
cd ban-ghi
for f in 20*.log; do mkdir -p "${f:0:7}" && mv "$f" "${f:0:7}/"; done
```

Nén các tháng cũ, ví dụ mốc là 2026-09:

```bash
for d in ban-ghi/*/; do
  m=$(basename "$d")
  if [[ $m < 2026-09 ]]; then
    tar -czf "luu/$m.tar.gz" -C ban-ghi "$m" && rm -r "$d"
  fi
done
```

Viết gọn hơn, đứng ngay trong `ban-ghi`:

```bash
for m in *; do [[ $m < 2026-09 ]] && tar -czf ../luu/$m.tar.gz $m && rm -r $m; done
```

Tìm gói hỏng:

```bash
cd goi
for g in *.tar.gz; do gzip -t "$g" 2> /dev/null || echo "$g"; done > ../hong.txt
```

Chỉ xoá thứ đã có bản lưu giống hệt:

```bash
mkdir /tmp/xem && tar -xzf luu.tar.gz -C /tmp/xem
for f in goc/*; do cmp -s "$f" "/tmp/xem/$f" && rm "$f"; done
```

Tìm trong các gói:

```bash
cd luu
for g in *.tar.gz; do mkdir -p "/tmp/xem/$g" && tar -xzf "$g" -C "/tmp/xem/$g"; done
cd /tmp/xem && grep -rlw DH1234 *
```

Giữ 5 bản mới nhất:

```bash
cd kho
ls -t | tail -n +6 | xargs -d '\n' rm
```

Cách khác cũng đạt: `tar --remove-files` thay cho `&& rm`; `tar -tzf` thay cho `gzip -t`; so `md5sum` thay cho `cmp`; `find -printf '%T@ %p\n' | sort -rn` thay cho `ls -t`.

## Chỗ hay sai

- **`tar ...; rm ...` thay cho `tar ... && rm ...`.** Tar hỏng thì bản gốc vẫn bị xoá.
- **`gzip -t *.tar.gz` một lần cho mọi gói.** Gặp gói bị cắt cụt đầu tiên, `gzip` dừng hẳn và không kiểm các gói sau. Phải gọi riêng từng gói.
- **Xoá theo danh sách tên trong gói.** Tệp cùng tên có thể đã được sửa sau khi lưu. Phải so nội dung.
- **`grep` không có `-w`.** `DH12347` cũng chứa `DH1234`.
- **`tail -n +5` khi muốn giữ 5.** `+5` nghĩa là in từ dòng thứ 5, tức chỉ giữ 4.
