# Lời giải: khách dùng Azure

## Hướng làm

Truy cập: Azure Lighthouse ủy quyền một resource group cho một nhóm trong tenant nhà cung cấp, role built-in hẹp (ví dụ Virtual
Machine Contributor và một custom role đọc log), có eligible authorization qua PIM để quyền chỉ bật khi cần. Danh tính VM: user-
assigned Managed Identity, `Storage Blob Data Reader` trên container bundle, `Key Vault Secrets User` trên vault. Mạng: VNet
riêng, VM không public IP, Private Endpoint cho Storage và Key Vault, Private DNS zone `privatelink.blob.core.windows.net` và
`privatelink.vaultcore.azure.net` liên kết VNet; quản trị bằng Run Command hay Bastion. Kiểm toán: Activity Log của khách ghi
thao tác qua Lighthouse; khách xoá ủy quyền trong "Service providers" để cắt. Hỏi khách: Azure Policy nào đang áp (vùng, SKU,
tag bắt buộc), ai sở hữu Private DNS, có dùng Azure Firewall hay route qua hub không.

## Rubric

6 mục, đạt khi ≥ 4.

| Mục | Đạt khi |
| --- | --- |
| Mô hình truy cập | Chọn Lighthouse hay service principal đa tenant có lý do, phạm vi hẹp tới resource group |
| Quyền tối thiểu | Role cụ thể (không Owner, Contributor trên subscription), có nói tới thời hạn hay PIM |
| Managed Identity | Danh tính của VM là Managed Identity, quyền chỉ trên Storage và Key Vault cần dùng |
| Mạng riêng | Không IP public, Private Endpoint có Private DNS zone, kênh quản trị không mở cổng |
| Kiểm toán và thu hồi | Chỉ ra nơi khách xem thao tác và cách cắt quyền nhanh |
| Câu hỏi cho khách | Ba câu hỏi đổi được thiết kế (Azure Policy đang áp, quy ước tag, ai sở hữu Private DNS) |
