# Lời giải: AccessDenied khi tạo role trong account của khách

Lời giải: `role/role.tf`, `role/app-policy.json`.

## Nguyên nhân (không có trong đề)

`deployer-policy.json` chỉ cho `iam:CreateRole` trên `arn:aws:iam::222222222222:role/vnd-*` **và** khi role mới mang đúng
permissions boundary `arn:aws:iam::222222222222:policy/vnd-boundary`. Role cũ tên `acme-quillo-app`, không boundary: sai cả
hai.

Lỗi thứ hai, im lặng: `boundary.json` chỉ cho đọc tham số SSM dưới `/vnd/*`. Policy cũ đọc `/quillo/acme/*`; sau khi role tạo
được, quillo vẫn không đọc được cấu hình của nó. Phải chuyển tham số sang `/vnd/quillo/acme/` (và báo IT của khách vì họ có
thể đang tạo tham số theo đường cũ).

## Sửa

- `role.tf`: tên `vnd-${var.prefix}-quillo-app` (khớp `role/vnd-*` và vẫn mang tiền tố của lần chạy), `permissions_boundary =
  var.boundary_arn`.
- `app-policy.json`: statement SSM trỏ cả `parameter/vnd/quillo/acme` (cho `GetParametersByPath`) và
  `parameter/vnd/quillo/acme/*` (cho `GetParameter`).
- `deployer-policy.json` của khách có thêm `iam:ListAttachedRolePolicies` và `iam:ListInstanceProfilesForRole`: provider AWS
  gọi hai lệnh này khi đọc và xoá role; thiếu thì `destroy` lỗi dù `apply` chạy.

## Ở hiện trường

- Trả lời ticket bằng đối chiếu từng dòng: điều kiện nào của khách, cấu hình nào đã đổi, quyền thật còn lại là gì. Ban an
  ninh tin bảng ca must-allow/must-deny hơn câu "đã sửa".
- Permission boundary và SCP là cách khách giữ quyền kiểm soát trong BYOC; module 18 bài advanced 01 và module README mục 2.
- Đã kiểm trên `localstack-devops` ngày 21/12/2026 (4,6 s). Chạy apply, apply lại, destroy với `TF_LOG=DEBUG` rồi đọc
  `rpc.method` của provider 6.12.0: `CreateRole`, `PutRolePolicy`, `GetRole`, `GetRolePolicy`, `ListRolePolicies`,
  `ListAttachedRolePolicies` (khi đọc lại role), thêm `DeleteRolePolicy`, `DeleteRole`, `ListInstanceProfilesForRole` khi
  destroy. `deployer-policy.json` cho phép đủ chín lệnh này trên `role/vnd-*`; `TagRole` không được gọi vì role không có
  tag. LocalStack không thực thi IAM, nên việc AWS thật áp `iam:PermissionsBoundary` lên `PutRolePolicy` (theo tài liệu
  IAM) vẫn chưa đo trên account thật.
