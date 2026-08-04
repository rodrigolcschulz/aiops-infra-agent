locals {
  common_tags = {
    Project = var.project_name
    Managed = "terraform"
    Demo    = "true"
  }
}

resource "aws_vpc" "demo" {
  count                = var.enable_resources ? 1 : 0
  cidr_block           = "10.42.0.0/16"
  enable_dns_hostnames = true

  tags = merge(local.common_tags, {
    Name = "${var.project_name}-vpc"
  })
}

resource "aws_security_group" "web" {
  count       = var.enable_resources ? 1 : 0
  name        = "${var.project_name}-sg"
  description = "Security group for web demo"
  vpc_id      = aws_vpc.demo[0].id

  ingress {
    description = "HTTP"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = merge(local.common_tags, {
    Name = "${var.project_name}-sg"
  })
}
