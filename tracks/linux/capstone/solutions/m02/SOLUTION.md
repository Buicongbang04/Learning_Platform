# Lời giải: M02 Điều tra log và sửa cấu hình

Ví dụ dưới dùng ngày 2027-05-03, 14 giờ. Trong phòng tập, các giá trị khác đi.

## 1. Kẻ cào giá

```bash
grep '^2027-05-03T14:' shop/log/truy-cap.log | awk '$4 ~ "^/sach/" {print $2}' | sort | uniq -c | sort -nr | head -3
```

Ba bẫy: địa chỉ gọi nhiều nhất cả ngày không phải địa chỉ của khung giờ đó; cùng giờ nhưng khác ngày; và trang tìm kiếm có chữ `/sach/` trong phần sau dấu hỏi.

## 2. Những cuốn đã xem

```bash
awk '$2 == "203.0.113.9" && $5 == 200 && $4 ~ "^/sach/" {print $4}' shop/log/truy-cap.log | sed 's,^/sach/,,; s/?.*//' | sort -nu > sach.txt
```

Trang 404 là cuốn không tồn tại, nên không tính. `sort -u` không có `-n` xếp 100 trước 12.

## 3. Đơn bị từ chối theo giờ

```bash
awk '$3 == "POST" && $4 == "/dat-hang" && $5 == 503 {print substr($1, 1, 10), substr($1, 12, 2)}' shop/log/truy-cap.log | sort | uniq -c | awk '{print $2, $3, $1}' > theo-gio.txt
```

`grep 503` trúng cả `/sach/503` và những trang khác bị 503. So đúng từng cột thì không nhầm.

## 4. Tách theo ngày

```bash
cd shop/log && mkdir ngay
awk '{print > ("ngay/" substr($1, 1, 10) ".log")}' truy-cap.log
wc -l truy-cap.log ngay/*
```

Dòng tìm kiếm có thể chứa một ngày khác, nên `grep "2027-05-03"` không có `^` sẽ lấy thừa dòng.

## 5. Tệp giới hạn

Trong Vim: `/^\[sach\]` để vào đúng mục, `/^bat`, `f=`, `w`, `C`, gõ `co`; `/^moi_phut`, sửa số; `o` rồi gõ dòng `ngoai_le`. Hoặc bằng `sed`:

```bash
sed -i -e '/^\[sach\]/,/^\[/{s/^bat = .*/bat = co/; s/^moi_phut = .*/moi_phut = 45\nngoai_le = 10.7.0.0\/16/}' shop/cau-hinh/gioi-han.conf
```

Có mục tên `sach-noi`, nên mẫu phải có cả dấu `]`. Trên máy thật, chép bản cũ trước rồi `diff` sau khi sửa.

## 6. Danh sách chặn

```bash
awk '{print substr($1, 1, 16), $2}' shop/log/truy-cap.log | sort | uniq -c > /tmp/phut
awk '$1 > 30 && $1 > d[$3] {d[$3] = $1} END {for (k in d) print "chan", k, d[k]}' /tmp/phut \
  | grep -vwFf shop/cau-hinh/cho-phep.txt | sort -k3,3nr > chan.txt
```

Đếm cả ngày sẽ chặn nhầm khách dùng đều đặn suốt ngày. Khoá đếm phải gồm cả ngày, nếu không hai ngày khác nhau bị cộng chung vào một phút.

Cách khác cũng đạt: một chương trình `awk` đọc cả hai tệp với `NR == FNR`; `sort -nr` rồi `awk '!thay[$3]++'` để giữ phút cao nhất của mỗi địa chỉ.
