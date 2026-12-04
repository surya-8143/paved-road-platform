resource "aws_cloudwatch_log_group" "example" {
  name              = "/paved-road/offline-review"
  retention_in_days = 90
  tags              = { Project = "paved-road", Owner = "surya-8143", Environment = "demo", Service = "offline-demo", ManagedBy = "opentofu" }
}
