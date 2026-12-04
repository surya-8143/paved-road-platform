resource "aws_cloudwatch_log_group" "example" {
  name              = "/paved-road/offline-review"
  retention_in_days = 7
}
