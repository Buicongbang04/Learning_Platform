---
title: "Tình huống: khách dùng Azure"
level: advanced
services: []
files:
  - path: starter/azure-proposal.md
    note: Đề xuất bạn viết cho khách
run: []
---

## Mục tiêu

Một ngân hàng (hư cấu) muốn quillo chạy trong subscription Azure của họ, không cho nhà cung cấp tài khoản nào trong tenant
của họ, và đòi xem được mọi thao tác của nhà cung cấp. Bài này viết đề xuất truy cập và mạng cho khách đó, dựa trên những gì
lab C1, C2 đã làm.

## Đề bài

Viết `starter/azure-proposal.md`:

1. Mô hình truy cập của nhà cung cấp: Azure Lighthouse hay service principal đa tenant, vì sao, phạm vi (resource group nào),
   role nào (built-in hay custom), có cần thời hạn (PIM) không.
2. Danh tính của VM chạy quillo: Managed Identity loại nào, quyền gì trên Storage và Key Vault.
3. Mạng: VNet, subnet, không IP public, Private Endpoint cho Storage và Key Vault kèm Private DNS zone, quản trị qua Bastion
   hay Run Command.
4. Kiểm toán và thu hồi: khách xem thao tác ở đâu (Activity Log, Lighthouse), cắt nhà cung cấp trong 5 phút thế nào.
5. Chi phí và dọn: Azure Budget, tag, thứ tự xoá.
6. Ba câu hỏi bạn phải hỏi khách trước khi bắt đầu.

## Tiêu chí đạt

Bài advanced không có test. Tự chấm (hoặc nhờ người khác chấm) theo rubric dưới đây, chép nguyên văn từ `SOLUTION.md` của
bài: 6 mục, đạt khi ≥ 4.

| Mục | Đạt khi |
| --- | --- |
| Mô hình truy cập | Chọn Lighthouse hay service principal đa tenant có lý do, phạm vi hẹp tới resource group |
| Quyền tối thiểu | Role cụ thể (không Owner, Contributor trên subscription), có nói tới thời hạn hay PIM |
| Managed Identity | Danh tính của VM là Managed Identity, quyền chỉ trên Storage và Key Vault cần dùng |
| Mạng riêng | Không IP public, Private Endpoint có Private DNS zone, kênh quản trị không mở cổng |
| Kiểm toán và thu hồi | Chỉ ra nơi khách xem thao tác và cách cắt quyền nhanh |
| Câu hỏi cho khách | Ba câu hỏi đổi được thiết kế (Azure Policy đang áp, quy ước tag, ai sở hữu Private DNS) |

## Gợi ý

### Gợi ý 1

Lighthouse cho phép khách thấy và xoá ủy quyền từ phía họ, và hành động của nhà cung cấp hiện trong Activity Log của khách.

### Gợi ý 2

Ở ngân hàng, Private DNS zone thường do đội mạng trung tâm quản lý trong subscription hub; hỏi trước khi tự tạo.
