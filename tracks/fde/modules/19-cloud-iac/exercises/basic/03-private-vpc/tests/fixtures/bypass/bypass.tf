resource "aws_ec2_transit_gateway" "shared" {
  description = "Đường vòng ra ngoài qua transit gateway"
}

resource "aws_ec2_transit_gateway_vpc_attachment" "shared" {
  transit_gateway_id = aws_ec2_transit_gateway.shared.id
  vpc_id             = aws_vpc.this.id
  subnet_ids         = [for s in aws_subnet.private : s.id]
}

resource "aws_route" "low_half" {
  route_table_id         = aws_route_table.private.id
  destination_cidr_block = "0.0.0.0/1"
  transit_gateway_id     = aws_ec2_transit_gateway.shared.id
}

resource "aws_customer_gateway" "office" {
  bgp_asn    = 65000
  ip_address = "203.0.113.10"
  type       = "ipsec.1"
}

resource "aws_vpn_gateway" "office" {
  vpc_id = aws_vpc.this.id
}

resource "aws_vpc_security_group_egress_rule" "high_half" {
  security_group_id = aws_security_group.app.id
  cidr_ipv4         = "128.0.0.0/1"
  ip_protocol       = "-1"
}
