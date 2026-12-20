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
- Phần live chưa kiểm trên LocalStack lúc dựng (mạng Docker của máy builder hỏng); phần offline đã kiểm. Việc provider cần
  đúng hai quyền `List*` ở trên lấy từ cách provider đọc và xoá role, chưa đo trên account thật.
