# Enquiry form on /contact.html: HTTP API -> Lambda -> SES email to the sales inbox.
# The vintract.com SES identity already exists in this account (verified, out of sandbox).

variable "enquiry_to" {
  description = "Inbox that receives website enquiries."
  type        = string
  default     = "admin@vintract.com"
}

variable "enquiry_from" {
  description = "Sender shown on enquiry emails (must be on the SES-verified domain)."
  type        = string
  default     = "Vintract Website <website@vintract.com>"
}

variable "enquiry_daily_cap" {
  description = "Most enquiry emails sent in one day; further submissions are refused until the next day."
  type        = number
  default     = 40
}

locals {
  enquiry_name    = "vintract-website-prod-enquiry"
  enquiry_origins = [for a in local.aliases : "https://${a}"]
}

data "aws_caller_identity" "current" {}

data "archive_file" "enquiry" {
  type        = "zip"
  source_file = "${path.module}/contact_form/handler.py"
  output_path = "${path.module}/.terraform/enquiry.zip"
}

resource "aws_dynamodb_table" "enquiry_counter" {
  name         = "${local.enquiry_name}-counter"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "day"

  attribute {
    name = "day"
    type = "S"
  }

  ttl {
    attribute_name = "expires_at"
    enabled        = true
  }
}

resource "aws_iam_role" "enquiry" {
  name = local.enquiry_name
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Action    = "sts:AssumeRole"
      Principal = { Service = "lambda.amazonaws.com" }
    }]
  })
}

resource "aws_iam_role_policy" "enquiry" {
  name = "send-enquiry"
  role = aws_iam_role.enquiry.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect   = "Allow"
        Action   = ["logs:CreateLogStream", "logs:PutLogEvents"]
        Resource = "${aws_cloudwatch_log_group.enquiry.arn}:*"
      },
      {
        Effect   = "Allow"
        Action   = "ses:SendEmail"
        Resource = "arn:aws:ses:ap-south-1:${data.aws_caller_identity.current.account_id}:identity/${var.domain}"
      },
      {
        Effect   = "Allow"
        Action   = "dynamodb:UpdateItem"
        Resource = aws_dynamodb_table.enquiry_counter.arn
      },
    ]
  })
}

resource "aws_cloudwatch_log_group" "enquiry" {
  name              = "/aws/lambda/${local.enquiry_name}"
  retention_in_days = 30
}

resource "aws_lambda_function" "enquiry" {
  function_name    = local.enquiry_name
  role             = aws_iam_role.enquiry.arn
  runtime          = "python3.13"
  architectures    = ["arm64"]
  handler          = "handler.handler"
  filename         = data.archive_file.enquiry.output_path
  source_code_hash = data.archive_file.enquiry.output_base64sha256
  timeout          = 10
  memory_size      = 128

  environment {
    variables = {
      TO_ADDRESS    = var.enquiry_to
      FROM_ADDRESS  = var.enquiry_from
      COUNTER_TABLE = aws_dynamodb_table.enquiry_counter.name
      DAILY_CAP     = tostring(var.enquiry_daily_cap)
    }
  }

  depends_on = [aws_cloudwatch_log_group.enquiry]
}

resource "aws_apigatewayv2_api" "enquiry" {
  name          = local.enquiry_name
  protocol_type = "HTTP"

  cors_configuration {
    allow_origins = local.enquiry_origins
    allow_methods = ["POST"]
    allow_headers = ["content-type"]
    max_age       = 3600
  }
}

resource "aws_apigatewayv2_integration" "enquiry" {
  api_id                 = aws_apigatewayv2_api.enquiry.id
  integration_type       = "AWS_PROXY"
  integration_uri        = aws_lambda_function.enquiry.invoke_arn
  payload_format_version = "2.0"
}

resource "aws_apigatewayv2_route" "enquiry" {
  api_id    = aws_apigatewayv2_api.enquiry.id
  route_key = "POST /enquiry"
  target    = "integrations/${aws_apigatewayv2_integration.enquiry.id}"
}

resource "aws_apigatewayv2_stage" "enquiry" {
  api_id      = aws_apigatewayv2_api.enquiry.id
  name        = "$default"
  auto_deploy = true

  default_route_settings {
    throttling_rate_limit  = 2
    throttling_burst_limit = 5
  }
}

resource "aws_lambda_permission" "enquiry" {
  statement_id  = "AllowHttpApi"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.enquiry.function_name
  principal     = "apigateway.amazonaws.com"
  source_arn    = "${aws_apigatewayv2_api.enquiry.execution_arn}/*/*"
}

output "enquiry_url" {
  description = "Endpoint the contact form posts to."
  value       = "${aws_apigatewayv2_api.enquiry.api_endpoint}/enquiry"
}
