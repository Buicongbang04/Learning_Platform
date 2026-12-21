mock_provider "aws" {}

variables {
  prefix = "acme"
}

run "private_vpc" {
  command = apply

  assert {
    condition     = toset([for e in aws_vpc_endpoint.interface : e.service_name]) == toset([for s in ["ssm", "ssmmessages", "ec2messages", "kms"] : "com.amazonaws.ap-southeast-1.${s}"])
    error_message = "aws_vpc_endpoint.interface phải gồm đúng ssm, ssmmessages, ec2messages, kms"
  }

  assert {
    condition     = alltrue([for e in aws_vpc_endpoint.interface : e.vpc_endpoint_type == "Interface" && e.private_dns_enabled])
    error_message = "endpoint interface phải là Interface và bật private DNS"
  }

  assert {
    condition     = alltrue([for e in aws_vpc_endpoint.interface : toset(e.security_group_ids) == toset([aws_security_group.endpoints.id])])
    error_message = "endpoint interface phải gắn aws_security_group.endpoints"
  }

  assert {
    condition     = aws_vpc_endpoint.s3.vpc_endpoint_type == "Gateway" && aws_vpc_endpoint.s3.service_name == "com.amazonaws.ap-southeast-1.s3"
    error_message = "aws_vpc_endpoint.s3 phải là gateway endpoint của S3"
  }

  assert {
    condition     = length(aws_subnet.private) >= 2 && alltrue([for s in aws_subnet.private : !s.map_public_ip_on_launch])
    error_message = "cần ít nhất 2 subnet private, không gán IP public"
  }

  assert {
    condition     = length(aws_security_group.endpoints.ingress) > 0 && alltrue([for r in aws_security_group.endpoints.ingress : r.protocol == "tcp" && r.from_port == 443 && r.to_port == 443 && toset(r.cidr_blocks) == toset([var.vpc_cidr]) && try(length(r.ipv6_cidr_blocks), 0) == 0 && try(length(r.security_groups), 0) == 0 && try(length(r.prefix_list_ids), 0) == 0])
    error_message = "SG của endpoint phải có luật vào, và chỉ nhận tcp 443 từ CIDR của VPC"
  }

  assert {
    condition = length(aws_security_group.app.egress) > 0 && alltrue([for r in aws_security_group.app.egress : r.protocol == "tcp" && r.from_port == 443 && r.to_port == 443 && try(length(r.cidr_blocks), 0) == 0 && try(length(r.ipv6_cidr_blocks), 0) == 0 && (
      (toset(r.security_groups) == toset([aws_security_group.endpoints.id]) && try(length(r.prefix_list_ids), 0) == 0) ||
      (toset(r.prefix_list_ids) == toset([aws_vpc_endpoint.s3.prefix_list_id]) && try(length(r.security_groups), 0) == 0)
    )])
    error_message = "mỗi luật ra của SG ứng dụng chỉ là tcp 443 tới đúng SG endpoint hoặc đúng prefix list S3"
  }

  assert {
    condition     = aws_vpc.this.enable_dns_support && aws_vpc.this.enable_dns_hostnames
    error_message = "VPC phải bật DNS support và DNS hostnames, không thì private DNS của endpoint không chạy"
  }

  assert {
    condition     = alltrue([for e in aws_vpc_endpoint.interface : toset(e.subnet_ids) == toset([for s in aws_subnet.private : s.id])])
    error_message = "mỗi endpoint interface phải nằm trên đúng các subnet private"
  }

  assert {
    condition     = toset([for a in aws_route_table_association.private : a.subnet_id]) == toset([for s in aws_subnet.private : s.id]) && alltrue([for a in aws_route_table_association.private : a.route_table_id == aws_route_table.private.id])
    error_message = "mọi subnet private phải gắn với aws_route_table.private"
  }

  assert {
    condition     = length(aws_route_table.private.route) == 0
    error_message = "route table private không có route nào ngoài route local (S3 đi qua gateway endpoint)"
  }

  assert {
    condition     = toset(aws_vpc_endpoint.s3.route_table_ids) == toset([aws_route_table.private.id])
    error_message = "gateway endpoint S3 phải gắn đúng route table private"
  }
}
