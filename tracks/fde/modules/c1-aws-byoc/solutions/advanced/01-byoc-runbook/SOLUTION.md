# Lời giải: runbook BYOC cho cloud team của khách

## Hướng làm

Khung tốt: bảng các bước (số, việc, người làm bên khách, lệnh, kết quả kiểm), chia ba pha: chuẩn bị (account, budget, SCP
cần biết, boundary), cấp quyền (role từ template có sha256, ExternalId trao qua kênh riêng, bucket bundle, endpoint), vận hành
(mỗi hành động của nhà cung cấp và vết của nó: `AssumeRole` trong CloudTrail với tên phiên, `SendCommand` trong SSM). Phần thu
hồi hai bước: sửa trust chặn lần assume mới, gắn policy Deny với `aws:TokenIssueTime` chặn phiên cũ; ứng dụng vẫn chạy bằng
role của máy, nhà cung cấp không cập nhật được. Phần gỡ: site, `leftovers`, rồi role, boundary, budget.

## Rubric

6 mục, đạt khi ≥ 4.

| Mục | Đạt khi |
| --- | --- |
| Thứ tự | Các bước khách làm có thứ tự đúng phụ thuộc: boundary trước role, role trước khi đưa ARN cho nhà cung cấp |
| Người làm và kiểm | Mỗi bước có người làm (vai trò bên khách) và một cách kiểm kết quả cụ thể |
| Template có kiểm | Khách nhận template IAM kèm checksum hay bản ký, không chép tay JSON |
| Vết kiểm toán | Mỗi hành động của nhà cung cấp chỉ ra được vết trong CloudTrail hay SSM của khách |
| Thu hồi | Sửa trust và chặn phiên đang có bằng điều kiện thời điểm cấp token, nêu hệ quả cho ứng dụng |
| Gỡ hẳn | Thứ tự gỡ và bước kiểm còn sót, budget gỡ sau cùng |
