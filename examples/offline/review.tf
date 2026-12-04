resource "aws_lambda_function" "example" {
  function_name    = "paved-offline-review"
  role             = "arn:aws:iam::123456789012:role/paved-road/offline-review-runtime"
  filename         = "../../modules/serverless-service/tests/fixture.zip"
  source_code_hash = filebase64sha256("../../modules/serverless-service/tests/fixture.zip")
  runtime          = "python3.12"
  handler          = "app.main.handler"
  memory_size      = 2048
  tags             = { Project = "paved-road", Owner = "surya-8143", Environment = "demo", Service = "offline-demo", ManagedBy = "opentofu" }
}
