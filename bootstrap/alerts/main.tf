terraform {
  required_version = "= 1.13.9"
  required_providers { aws = { source = "hashicorp/aws", version = "= 6.73.0" } }
}
provider "aws" {
  region              = var.region
  allowed_account_ids = [var.account_id]
}
provider "aws" {
  alias               = "billing"
  region              = "us-east-1"
  allowed_account_ids = [var.account_id]
}
variable "account_id" { type = string }
variable "region" { type = string }
variable "alert_email" {
  type      = string
  sensitive = true
  validation {
    condition     = can(regex("^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$", var.alert_email))
    error_message = "A valid owner-provided email address is required."
  }
}
locals {
  topic_arn = "arn:aws:sns:${var.region}:${var.account_id}:paved-road-alerts"
  tags      = { Project = "paved-road", Owner = "surya-8143", ManagedBy = "opentofu", Purpose = "notifications" }
}
resource "aws_sns_topic" "alerts" {
  name         = "paved-road-alerts"
  display_name = "Paved Road alerts"
  tags         = local.tags
  policy = jsonencode({ Version = "2012-10-17", Statement = [
    { Sid = "OwnerManagement", Effect = "Allow", Principal = { AWS = "arn:aws:iam::${var.account_id}:root" },
    Action = ["sns:GetTopicAttributes", "sns:SetTopicAttributes", "sns:Subscribe", "sns:ListSubscriptionsByTopic", "sns:Publish", "sns:DeleteTopic"], Resource = local.topic_arn },
    { Sid = "OnlyProjectAlarms", Effect = "Allow", Principal = { Service = "cloudwatch.amazonaws.com" },
      Action = "sns:Publish", Resource = local.topic_arn, Condition = {
        StringEquals = { "aws:SourceAccount" = var.account_id },
        ArnEquals    = { "aws:SourceArn" = [for suffix in ["demo-errors", "demo-throttles", "template-errors", "template-throttles"] : "arn:aws:cloudwatch:${var.region}:${var.account_id}:alarm:paved-${suffix}"] }
    } }
  ] })
}
resource "aws_sns_topic_subscription" "email" {
  topic_arn = aws_sns_topic.alerts.arn
  protocol  = "email"
  endpoint  = var.alert_email
}
resource "aws_budgets_budget" "monthly" {
  provider     = aws.billing
  account_id   = var.account_id
  name         = "paved-road-monthly"
  budget_type  = "COST"
  limit_amount = "1.00"
  limit_unit   = "USD"
  time_unit    = "MONTHLY"
  cost_types { include_credit = false }
  dynamic "notification" {
    for_each = [80, 100]
    content {
      comparison_operator        = "GREATER_THAN"
      threshold                  = notification.value
      threshold_type             = "PERCENTAGE"
      notification_type          = "ACTUAL"
      subscriber_email_addresses = [var.alert_email]
    }
  }
  tags = local.tags
}
output "topic_arn" { value = aws_sns_topic.alerts.arn }
