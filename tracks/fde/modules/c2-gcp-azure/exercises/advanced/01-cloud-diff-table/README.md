---
title: "Bảng khác biệt IAM và mạng: AWS, GCP, Azure"
level: advanced
services: []
files:
  - path: starter/cloud-diff.md
    note: Bảng và ghi chú bạn viết
run: []
---

## Mục tiêu

Khách thứ ba của bạn dùng Azure, khách thứ tư dùng GCP. Kiến trúc BYOC giữ nguyên, nhưng mỗi khái niệm đổi tên và đổi cách
hoạt động. Bài này viết bảng tra cho đội của bạn: cùng một nhu cầu, mỗi cloud làm thế nào và bẫy ở đâu.

## Đề bài

Viết `starter/cloud-diff.md`: bảng một dòng mỗi nhu cầu, ba cột AWS, GCP, Azure, và một cột "bẫy khi chuyển". Ít nhất các
dòng:

1. Nhà cung cấp vào tài nguyên của khách (role chéo account và ExternalId; impersonate service account; Azure Lighthouse hay
   service principal đa tenant).
2. Trần quyền do khách đặt (permission boundary, SCP; IAM deny policy, Organization Policy; Azure Policy, deny assignment).
3. Danh tính của máy (instance profile; service account của VM; Managed Identity).
4. Máy không ra internet gọi API của cloud (interface và gateway endpoint; Private Google Access, Private Service Connect;
   Private Endpoint, service endpoint).
5. Quản trị máy không mở cổng (SSM Session Manager; IAP TCP forwarding; Azure Bastion).
6. Budget và cảnh báo, tag hay label để dọn.
7. Kiểm toán hành động của nhà cung cấp (CloudTrail; Cloud Audit Logs; Activity Log).

Mỗi ô có tên dịch vụ đúng; mỗi dòng có một bẫy cụ thể.

## Tiêu chí đạt

Bài advanced không có test. Tự chấm (hoặc nhờ người khác chấm) theo rubric dưới đây, chép nguyên văn từ `SOLUTION.md` của
bài: 6 mục, đạt khi ≥ 4.

| Mục | Đạt khi |
| --- | --- |
| Đủ dòng | Đủ 7 nhu cầu, mỗi nhu cầu đủ ba cloud |
| Tên đúng | Tên dịch vụ và khái niệm đúng của từng cloud, không dịch nghĩa mơ hồ |
| Azure có thật | Phần Azure nêu RBAC, Managed Identity và Private Endpoint đúng vai trò của chúng |
| Bẫy cụ thể | Mỗi dòng có một bẫy cụ thể khi mang thói quen từ cloud này sang cloud kia |
| Phạm vi quyền | Nêu đúng cấp gắn quyền của mỗi cloud (account, project, subscription, resource group, tài nguyên) |
| Dùng được | Đội khác đọc bảng là biết hỏi khách câu gì trước khi bắt đầu |

## Gợi ý

### Gợi ý 1

Đừng ép một-đối-một: GCP không có ExternalId vì member là một danh tính cụ thể; Azure gắn quyền theo scope lồng nhau.

### Gợi ý 2

Bẫy hay gặp: Private Google Access không mở đường tới kho gói; Azure Private Endpoint cần Private DNS zone, không thì tên vẫn trỏ IP public.
