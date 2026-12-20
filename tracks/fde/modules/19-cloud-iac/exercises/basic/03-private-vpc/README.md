---
title: "VPC riêng tư: không đường ra internet, chỉ endpoint"
level: basic
services: []
files:
  - path: starter/vpc/providers.tf
    note: Provider (đã có)
  - path: starter/vpc/variables.tf
    note: Biến (đã có)
  - path: starter/vpc/main.tf
    note: Bạn viết VPC, subnet, endpoint, security group
  - path: starter/vpc/.gitignore
    note: Chặn state và tfvars (đã có)
  - path: tests/fixtures/grader.tftest.hcl
    note: Test OpenTofu với mock provider mà bộ chấm chép vào cấu hình của bạn
  - path: tests/test_private_vpc.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/19-cloud-iac/exercises/basic/03-private-vpc -q
---

## Mục tiêu

Ban an ninh của khách BYOC thường đặt một điều kiện: máy chạy sản phẩm **không có đường ra internet**. Không internet
gateway, không NAT, không IP public. Máy vẫn phải được quản trị qua SSM, đọc khoá KMS và tải bundle từ S3. Bài này dựng VPC
đó bằng VPC endpoint, cùng tinh thần air-gapped của module 03 nhưng trên cloud.

## Đề bài

Viết `starter/vpc/main.tf` với **đúng các địa chỉ tài nguyên** sau (bộ chấm đọc chúng):

- `aws_vpc.this` (CIDR `var.vpc_cidr`, bật DNS support và DNS hostnames).
- `aws_subnet.private`: một subnet mỗi AZ trong `var.azs` (dùng `for_each` hay `count`), không gán IP public.
- `aws_route_table.private` cho mọi subnet private (gắn bằng `aws_route_table_association.private`), **không** có route
  nào ngoài route local; S3 đi qua gateway endpoint.
- `aws_vpc_endpoint.interface`: `for_each` trên `ssm`, `ssmmessages`, `ec2messages`, `kms`; loại `Interface`, bật private
  DNS, đặt trong các subnet private, gắn `aws_security_group.endpoints`. Tên dịch vụ `com.amazonaws.${var.region}.<tên>`.
- `aws_vpc_endpoint.s3`: gateway endpoint của S3 gắn vào route table private.
- `aws_security_group.endpoints`: chỉ nhận TCP 443 từ `var.vpc_cidr`.
- `aws_security_group.app`: SG cho máy ứng dụng; egress **chỉ** TCP 443 tới `aws_security_group.endpoints` (qua
  `security_groups`) và tới prefix list của gateway S3; không egress tới dải IP nào.
- Output `vpc_id`.

Không được có: `aws_internet_gateway`, `aws_nat_gateway`, `aws_eip`, `aws_egress_only_internet_gateway`,
`aws_vpc_peering_connection`, `map_public_ip_on_launch = true`, `associate_public_ip_address = true`, chuỗi `0.0.0.0/0` hay
`::/0` trong mọi tệp `.tf`. Chỉ được dùng các loại tài nguyên `aws_vpc`, `aws_subnet`, `aws_route_table`,
`aws_route_table_association`, `aws_security_group`, `aws_vpc_endpoint`; không gọi `module`, không dùng tệp `.tf.json`. Danh
sách cho phép chặn cả các đường vòng như transit gateway, VPN, `aws_route` riêng hay luật SG tách rời
(`aws_vpc_security_group_egress_rule`).

## Tiêu chí đạt

`tests/test_private_vpc.py`:

- `test_no_public_path_in_code`: đọc mọi tệp `.tf`, không có thứ bị cấm ở trên, chỉ có loại tài nguyên trong danh sách cho
  phép.
- `test_offline_plan_and_secrets`: `fdecloud.static_check` (fmt, validate, `tofu test` với `tests/fixtures/grader.tftest.hcl`
  bằng mock provider, không mạng) kiểm từng ý của danh sách địa chỉ ở trên (DNS, subnet của endpoint, gắn route table, route
  table không có route, luật vào và ra của hai SG); `secret_problems` rỗng.
- `test_live_plan_has_no_public_resources` (cần `localstack-devops`, không có thì SKIP): `plan` thật, không có loại tài nguyên
  bị cấm, có đủ 5 endpoint. LocalStack bản community không chạy VPC endpoint, nên chỉ kiểm bằng plan (như DevOps 08).

## Gợi ý

### Gợi ý 1

SSM Session Manager cần cả ba endpoint `ssm`, `ssmmessages`, `ec2messages`; thiếu một cái thì agent SSM không đăng ký được
và không ai vào được máy.

### Gợi ý 2

Gateway endpoint của S3 không có SG; nó thêm route tới prefix list của S3 vào route table. Egress của SG ứng dụng tới S3
dùng `prefix_list_ids`.
