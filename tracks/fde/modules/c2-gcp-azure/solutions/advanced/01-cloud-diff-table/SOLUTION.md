# Lời giải: bảng khác biệt AWS, GCP, Azure

## Hướng làm

Một bảng bảy dòng. Vài ô mẫu: vào tài nguyên của khách là `sts:AssumeRole` có ExternalId (AWS), `serviceAccountTokenCreator`
trên một service account (GCP), Azure Lighthouse ủy quyền subscription hay resource group cho tenant nhà cung cấp, hoặc service
principal đa tenant được khách cấp role (Azure). Trần quyền: boundary và SCP (AWS); IAM deny policy và Organization Policy
(GCP); Azure Policy và deny assignment (Azure). Máy không ra internet: endpoint (AWS); Private Google Access cho Google API,
Private Service Connect cho dịch vụ khác (GCP); Private Endpoint kèm Private DNS zone (Azure). Bẫy: GCP project-level
`serviceAccountTokenCreator`; Azure RBAC gắn ở subscription lan xuống mọi resource group; Managed Identity tự gán bị xoá cùng
VM, gán bởi người dùng thì không.

## Rubric

6 mục, đạt khi ≥ 4.

| Mục | Đạt khi |
| --- | --- |
| Đủ dòng | Đủ 7 nhu cầu, mỗi nhu cầu đủ ba cloud |
| Tên đúng | Tên dịch vụ và khái niệm đúng của từng cloud, không dịch nghĩa mơ hồ |
| Azure có thật | Phần Azure nêu RBAC, Managed Identity và Private Endpoint đúng vai trò của chúng |
| Bẫy cụ thể | Mỗi dòng có một bẫy cụ thể khi mang thói quen từ cloud này sang cloud kia |
| Phạm vi quyền | Nêu đúng cấp gắn quyền của mỗi cloud (account, project, subscription, resource group, tài nguyên) |
| Dùng được | Đội khác đọc bảng là biết hỏi khách câu gì trước khi bắt đầu |
