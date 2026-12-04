resource "aws_dynamodb_table" "example" {
  name           = "paved-offline-review"
  billing_mode   = "PROVISIONED"
  read_capacity  = 50
  write_capacity = 1
  hash_key       = "pk"
  attribute {
    name = "pk"
    type = "S"
  }
  tags = { Project = "paved-road", Owner = "surya-8143", Environment = "demo", Service = "offline-demo", ManagedBy = "opentofu" }
}
