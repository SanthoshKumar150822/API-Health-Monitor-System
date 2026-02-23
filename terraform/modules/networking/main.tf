# =========================
# VPC
# =========================
resource "aws_vpc" "this" {
  cidr_block           = "10.0.0.0/16"
  enable_dns_support   = true
  enable_dns_hostnames = true

  tags = {
    Name = "api-health-monitor-vpc"
  }
}

# =========================
# Internet Gateway
# =========================
resource "aws_internet_gateway" "igw" {
  vpc_id = aws_vpc.this.id

  tags = {
    Name = "api-health-monitor-igw"
  }
}

# =========================
# Public Subnets
# =========================
resource "aws_subnet" "public" {
  count                   = 2
  vpc_id                  = aws_vpc.this.id
  cidr_block              = cidrsubnet("10.0.0.0/16", 8, count.index)
  availability_zone       = ["ap-south-1a", "ap-south-1b"][count.index]
  map_public_ip_on_launch = true

  tags = {
    Name = "api-health-monitor-public-${count.index}"
  }
}

# =========================
# Private Subnets
# =========================
resource "aws_subnet" "private" {
  count             = 2
  vpc_id            = aws_vpc.this.id
  cidr_block        = cidrsubnet("10.0.0.0/16", 8, count.index + 2)
  availability_zone = ["ap-south-1a", "ap-south-1b"][count.index]
  map_public_ip_on_launch = false

  tags = {
    Name = "api-health-monitor-private-${count.index}"
  }
}

# =========================
# Elastic IP for NAT Gateway
# =========================
resource "aws_eip" "nat" {
  # vpc argument is deprecated; use domain instead
  domain = "vpc"

  tags = {
    Name = "api-health-monitor-eip-nat"
  }
}

# =========================
# NAT Gateway
# =========================
resource "aws_nat_gateway" "nat" {
  allocation_id = aws_eip.nat.id
  subnet_id     = aws_subnet.public[0].id

  tags = {
    Name = "api-health-monitor-nat"
  }
}

# =========================
# Public Route Table
# =========================
resource "aws_route_table" "public" {
  vpc_id = aws_vpc.this.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.igw.id
  }

  tags = {
    Name = "api-health-monitor-public-rt"
  }
}

# =========================
# Private Route Table
# =========================
resource "aws_route_table" "private" {
  vpc_id = aws_vpc.this.id

  tags = {
    Name = "api-health-monitor-private-rt"
  }
}

# Separate route resource for better dependency management
resource "aws_route" "private_nat" {
  route_table_id         = aws_route_table.private.id
  destination_cidr_block = "0.0.0.0/0"
  nat_gateway_id         = aws_nat_gateway.nat.id

  depends_on = [aws_nat_gateway.nat]
}

# =========================
# Associate Public Subnets with Public Route Table
# =========================
resource "aws_route_table_association" "public" {
  count          = length(aws_subnet.public)
  subnet_id      = aws_subnet.public[count.index].id
  route_table_id = aws_route_table.public.id
}

# =========================
# Associate Private Subnets with Private Route Table
# =========================
resource "aws_route_table_association" "private" {
  count          = length(aws_subnet.private)
  subnet_id      = aws_subnet.private[count.index].id
  route_table_id = aws_route_table.private.id

  depends_on = [
    aws_route_table.private,
    aws_subnet.private
  ]
}
