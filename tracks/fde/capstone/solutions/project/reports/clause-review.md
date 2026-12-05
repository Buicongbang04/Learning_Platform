# Bảng rà soát điều khoản rủi ro (M10): ghi chú triển khai

## Đã gặp khi đưa lên cluster (theo thứ tự)

1. Bản đầu `import yaml`: chạy trên laptop, trên cluster api không lên (`không nạp được extension clause_review ...
   ModuleNotFoundError: No module named 'yaml'`). Image quillo chỉ có thư viện của sản phẩm, cluster không ra internet.
   Vendor PyYAML 6.0.3 phần Python thuần vào `extensions/clause_review/_vendor/` (giấy phép MIT kèm theo, nguồn và
   sha256 trong `VENDORED.txt`).
2. ConfigMap không chứa thư mục con: `kubectl create configmap --from-file=<thư mục>` bỏ qua `_vendor/yaml/`.
   `tools/ext_configmap.py` đổi đường dẫn thành khoá phẳng, `extensions.items` của chart dựng lại cây.
3. ConfigMap ~237 KB: dùng `kubectl apply --server-side` (client-side thêm annotation gần bằng nội dung, sát giới hạn
   256 KiB).
4. Thêm extension đổi pod template của api: gặp lại giới hạn quota của lần nâng cấp; installer thay pod tại chỗ.
5. Đổi mã extension mà values không đổi thì pod không khởi động lại: installer so nội dung ConfigMap và `rollout restart`.

## Đề xuất gửi team product

- `ExtensionContext.allowed_prefixes(user)`: extension hiện phải tự đọc `QUILLO_ACL` để lọc `db_query` (bộ đọc thứ hai,
  dễ lệch quy tắc của sản phẩm). Patch nhỏ, tương thích ngược (bài intermediate 02 module 10).
- Values `api.strategy` (hoặc `Recreate` cho 1 replica) trong chart: namespace có quota chặt không chừa chỗ cho pod
  surge.
- Cho phép chart nhận annotation của pod (vd. checksum ConfigMap extension) để đổi mã extension tự rollout.
