# Lời giải: M01 Dọn thư mục dự án

Mỗi việc có nhiều cách đúng. Dưới đây là một cách, cùng chỗ dễ sai.

## 1. Dựng khung

```bash
cd shop
mkdir web anh du-lieu nhat-ky
mv -- *.html *.css *.js web/
mv -- *.jpg *.png anh/
mv *.csv *.sql du-lieu/
mv *.log nhat-ky/
```

Có một ảnh tên bắt đầu bằng `-`, nên thiếu `--` thì `mv` tưởng đó là tuỳ chọn và không chuyển gì cả.

## 2. Đặt lại tên ảnh

```bash
shopt -s globstar
for f in shop/anh/**; do
  [ -f "$f" ] || continue
  d=${f%/*}
  t=${f##*/}
  t=${t,,}
  t=${t// /-}
  mv -n "$f" "$d/${t/%.jpeg/.jpg}"
done
```

Tách thư mục và tên tệp trước. Áp `${f,,}` lên cả đường dẫn thì thư mục `Ban Cu` cũng bị đổi thành `ban-cu`, và `mv` báo không có thư mục đó. Tệp vốn đã đúng tên thì `mv` báo hai tệp là một rồi bỏ qua.

## 3. Gỡ bản trùng

```bash
cd shop/du-lieu
for f in *" ("*").csv"; do cmp -s "$f" "${f% (*}.csv" && rm "$f"; done
```

So nội dung, không tin vào tên hay cỡ tệp: bản khác một chữ số vẫn có cùng số byte.

## 4. Sửa link gãy

```bash
cd shop/web/noi-bat
for l in *; do [ -e "$l" ] || ln -sf "$(find ../../anh -name "$l")" "$l"; done
```

`[ -e ]` đi theo link, nên link gãy cho kết quả sai. Đích của link tương đối tính từ thư mục chứa link; đứng ngay tại đó thì đường dẫn `find` in ra dùng được luôn. Đứng nơi khác thì dùng `ln -sr`, lệnh này tự tính lại.

## 5. Lưu nhật ký cũ

Ví dụ với mốc 2026-09:

```bash
cd shop
mkdir luu
for f in nhat-ky/app-*.log; do t=${f#nhat-ky/app-}; [[ $t < 2026-09 ]] && echo "$f"; done > /tmp/cu
while read -r f; do [ -s "$f" ] || rm "$f"; done < /tmp/cu
ls $(cat /tmp/cu) 2> /dev/null > /tmp/dong-goi
tar -czf luu/nhat-ky-cu.tar.gz $(cat /tmp/dong-goi) && gzip -t luu/nhat-ky-cu.tar.gz && rm $(cat /tmp/dong-goi)
```

`[ -s tệp ]` đúng khi tệp có nội dung. Ghi danh sách ra `/tmp` cho phép đọc lại trước khi xoá. Tên có dấu cách thì đưa danh sách cho `tar -T` thay vì `$(cat …)`.

## 6. Đóng gói bàn giao

```bash
tar -czf ban-giao.tar.gz --exclude=.env --exclude=node_modules --exclude='*.bak' shop
tar -tzf ban-giao.tar.gz | grep -v '/$' | sort > ds.txt
```

`--exclude=.env` không kèm đường dẫn thì khớp ở mọi tầng. Viết `--exclude=shop/.env` sẽ để lọt `shop/web/.env`, tức là để lộ bí mật. Lấy danh sách từ chính gói để biết chắc người nhận mở ra thấy gì.
