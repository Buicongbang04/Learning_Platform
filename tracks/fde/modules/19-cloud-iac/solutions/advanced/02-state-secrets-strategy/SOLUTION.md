# Lời giải: chiến lược state và secret cho 20 khách BYOC

## Hướng làm

- **State:** mỗi khách một bucket state **trong account của khách** (khách thấy và giữ được), mã hoá SSE-KMS bằng khoá của
  khách, versioning bật, `use_lockfile = true`; role CI của nhà cung cấp chỉ đọc ghi tiền tố state của khách đó. Phương án
  rẻ hơn: bucket chung ở account nhà cung cấp nhưng tiền tố theo khách, khoá KMS theo khách, IAM theo tiền tố; vùng nổ lớn
  hơn, cần nói rõ với khách.
- **Secret:** mật khẩu database do dịch vụ quản lý (`manage_master_user_password`) hay sinh trong account khách, giữ ở Secrets
  Manager của khách; ứng dụng đọc lúc chạy qua role. Không tfvars chứa secret; biến nhạy cảm `sensitive = true`; quét secret
  trong CI (`fdecloud.secret_problems` hay công cụ tương đương).
- **Apply:** pipeline mỗi khách, role CI assume vào account khách bằng ExternalId, plan đính kèm vào merge request, người thứ
  hai duyệt, apply tự động sau duyệt; chặn apply từ máy cá nhân bằng boundary và giám sát CloudTrail.
- **Sự cố:** lộ state thì xoay mọi secret có trong state và kiểm truy cập; mất state thì khôi phục từ version cũ hay `import`;
  khoá kẹt thì kiểm không ai đang apply rồi `force-unlock` có ghi lại.
- **Lộ trình:** chuyển state từng khách (`tofu init -migrate-state`), khách nhỏ trước, giữ bucket cũ chỉ đọc 30 ngày.

## Rubric (6 mục, đạt khi ≥ 4)

| Mục | Đạt khi |
| --- | --- |
| Vùng nổ | State của một khách lộ không làm lộ state khách khác (tách bucket, tiền tố IAM hay khoá KMS riêng) |
| Secret ngoài state | Secret sinh và giữ trong account khách; nêu rõ secret nào buộc phải còn trong state và cách giảm thiểu |
| Khoá và khôi phục | Có khoá state, versioning, và quy trình khôi phục đã diễn tập |
| Quy trình apply | Apply chỉ qua CI với quyền theo khách và plan được duyệt |
| Sự cố | Có kế hoạch cho lộ state, mất state, khoá kẹt |
| Lộ trình | Chuyển từng khách, có cách quay lui, không dừng dịch vụ |
