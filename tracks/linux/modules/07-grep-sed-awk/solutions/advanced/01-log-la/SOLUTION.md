# Lời giải: Đọc một log lạ

Cách đọc mọi log dạng `tên=giá trị`:

```bash
awk '{
  for (i = 1; i <= NF; i++) { split($i, a, "="); f[a[1]] = a[2] }
  if (f["tt"] == "XONG" && f["phut"] > 60) print f["xe"]
}' giao.log | sort | uniq -c | sort -nr
```

Vòng lặp biến mỗi dòng thành bảng tra `f`, nên thứ tự trường không còn quan trọng. Nó không hợp với giá trị có dấu cách như tên tài xế; khi đó dùng `grep -o 'tx="[^"]*"'`.

Đơn bị huỷ rồi giao lại:

```bash
awk '{ ...; if (f["tt"] == "HUY") huy[f["don"]] = 1; else if (f["don"] in huy) print f["don"] }' giao.log | sort -u
```

Cách khác cũng đạt: rút từng trường bằng `grep -o` rồi ghép lại bằng `paste`; `sed -n 's/.*phut=\([0-9]*\).*/\1/p'`.

## Chỗ hay sai

- **Tìm giá trị mà không kèm tên trường.** `HUY` còn nằm trong ghi chú.
- **Bỏ qua thứ tự thời gian.** Lấy giao của hai danh sách "đã huỷ" và "đã xong" sẽ gồm cả đơn xong trước rồi mới huỷ.
- **Giá trị sót lại từ dòng trước.** Mảng `f` không tự xoá giữa các dòng. Ở log này dòng nào cũng đủ trường nên không sao; nếu có dòng thiếu trường, thêm `split("", f)` ở đầu.
- **`.*` tham lam.** Nó khớp dài nhất có thể. Dùng `[^"]*` để dừng ở dấu nháy đầu tiên.
