# Lời giải: cặp role vendor và customer

Lời giải: `roles/main.tf`, `roles/trust_policy.json`, `roles/vendor_assume.json`.

- Trust bên khách trỏ đúng ARN role triển khai, không phải `:root`: nhân viên khác của nhà cung cấp có quyền AssumeRole
  rộng cũng không vào được.
- Policy bên nhà cung cấp chỉ một ARN. Thêm khách thứ hai là thêm một ARN (hay một role triển khai riêng mỗi khách, tách
  hẳn quyền).
- Boundary trong bài do chính cấu hình tạo để chạy được trên account lab. Ở khách thật, boundary do khách tạo và đưa ARN;
  nhà cung cấp chỉ tham chiếu.
- Role mới có thể chưa assume được ngay vì IAM nhất quán sau vài giây; test live thử lại tối đa 10 lần.

Phần offline đã kiểm (21/12/2026). **Phần live chưa kiểm trên cloud thật.**
