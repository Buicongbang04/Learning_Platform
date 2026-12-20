# Ticket SEC-4471 (hư cấu): yêu cầu của Ban An ninh thông tin, Công ty acme

Gửi đội triển khai của nhà cung cấp,

Lần apply hôm qua của các anh chị dừng với lỗi:

    Error: creating IAM Role (acme-quillo-app): operation error IAM: CreateRole,
    api error AccessDenied: User: arn:aws:sts::222222222222:assumed-role/vnd-deployer/fde-ci
    is not authorized to perform: iam:CreateRole on resource: arn:aws:iam::222222222222:role/acme-quillo-app

Đây là chính sách của chúng tôi, không phải sự cố. Đính kèm:

- `deployer-policy.json`: quyền của role triển khai `vnd-deployer` mà các anh chị dùng;
- `boundary.json`: nội dung của permission boundary `arn:aws:iam::222222222222:policy/vnd-boundary` mà Ban An ninh quản lý.

Mọi tài nguyên của nhà cung cấp trong account này đều nằm trong phạm vi tên và đường dẫn của nhà cung cấp. Chúng tôi sẽ
không nới chính sách. Nhờ các anh chị sửa cấu hình cho phù hợp và xác nhận ứng dụng vẫn chạy.
