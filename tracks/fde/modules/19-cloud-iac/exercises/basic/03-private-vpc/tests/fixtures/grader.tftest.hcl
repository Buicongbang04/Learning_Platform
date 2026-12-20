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
    condition     = alltrue([for r in aws_security_group.endpoints.ingress : r.from_port == 443 && r.to_port == 443 && toset(r.cidr_blocks) == toset([var.vpc_cidr])])
    error_message = "SG của endpoint chỉ nhận 443 từ CIDR của VPC"
  }

  assert {
    condition     = length(aws_security_group.app.egress) > 0 && alltrue([for r in aws_security_group.app.egress : r.from_port == 443 && r.to_port == 443 && try(length(r.cidr_blocks), 0) == 0 && try(length(r.ipv6_cidr_blocks), 0) == 0])
    error_message = "SG của ứng dụng chỉ ra 443, tới SG endpoint hay prefix list S3, không ra dải IP nào"
  }
}
