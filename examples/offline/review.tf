resource "aws_nat_gateway" "example" {
  connectivity_type = "private"
  subnet_id         = "subnet-00000000000000000"
}
