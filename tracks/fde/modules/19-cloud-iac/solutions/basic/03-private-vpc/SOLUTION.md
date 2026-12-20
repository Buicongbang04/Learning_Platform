# Lời giải: VPC riêng tư chỉ có endpoint

Lời giải: `vpc/main.tf`.

## Hướng làm

- VPC bật DNS (private DNS của endpoint interface cần cả hai cờ).
- Subnet private theo AZ bằng `for_each` trên map AZ → chỉ số, CIDR `cidrsubnet(vpc_cidr, 8, i)`.
- Một route table không có route mặc định; gateway endpoint S3 tự thêm route tới prefix list.
- Bốn endpoint interface bằng `for_each` trên tập tên dịch vụ, cùng một SG nhận 443 từ trong VPC.
- SG ứng dụng chỉ có egress 443 tới SG endpoint và tới prefix list của S3.

## Ở hiện trường

- Endpoint interface tính tiền theo giờ và theo GB (khoảng 0,01 USD/giờ mỗi endpoint mỗi AZ, xem bảng giá hiện hành): 4
  endpoint × 2 AZ là một dòng chi phí khách sẽ hỏi.
- Cần thêm endpoint cho từng dịch vụ máy gọi tới (ECR `ecr.api`, `ecr.dkr`, CloudWatch `logs`…); thiếu một cái là lỗi timeout
  khó đoán ở hiện trường.
- Bundle tải qua gateway S3 cần bucket policy cho phép từ VPC endpoint (`aws:SourceVpce`).

## Lỗi hay gặp

- Thêm NAT "để cài gói": phá cam kết với ban an ninh.
- SG ứng dụng egress `0.0.0.0/0` 443: không có đường ra nhưng ban an ninh đọc policy sẽ từ chối.
- Quên private DNS: SDK gọi tên công khai của dịch vụ và timeout.
- Phần live (plan trên LocalStack) chưa kiểm lúc dựng vì mạng Docker của máy builder hỏng; phần offline đã kiểm.
