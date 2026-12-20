mock_provider "aws" {}

variables {
  alert_email = "ops@example.com"
  run_id      = "r1"
}

run "budget_first" {
  command = apply

  assert {
    condition     = aws_budgets_budget.lab.budget_type == "COST" && aws_budgets_budget.lab.time_unit == "MONTHLY" && aws_budgets_budget.lab.limit_unit == "USD"
    error_message = "aws_budgets_budget.lab phải là budget COST, MONTHLY, đơn vị USD"
  }

  assert {
    condition     = tonumber(aws_budgets_budget.lab.limit_amount) == var.limit_usd && var.limit_usd <= 5
    error_message = "hạn mức budget phải lấy từ var.limit_usd (≤ 5 USD)"
  }

  assert {
    condition     = strcontains(aws_budgets_budget.lab.name, var.run_id)
    error_message = "tên budget phải chứa var.run_id để mỗi lần chạy một budget riêng"
  }

  assert {
    condition     = length([for n in aws_budgets_budget.lab.notification : n if n.notification_type == "ACTUAL" && n.threshold_type == "PERCENTAGE" && n.threshold <= 80 && n.comparison_operator == "GREATER_THAN"]) == 1
    error_message = "cần đúng một cảnh báo ACTUAL theo phần trăm, ngưỡng ≤ 80"
  }

  assert {
    condition     = length([for n in aws_budgets_budget.lab.notification : n if n.notification_type == "FORECASTED" && n.threshold_type == "PERCENTAGE" && n.threshold <= 100 && n.comparison_operator == "GREATER_THAN"]) == 1
    error_message = "cần đúng một cảnh báo FORECASTED theo phần trăm, ngưỡng ≤ 100"
  }

  assert {
    condition     = alltrue([for n in aws_budgets_budget.lab.notification : toset(n.subscriber_email_addresses) == toset([var.alert_email])])
    error_message = "mọi cảnh báo gửi tới đúng var.alert_email"
  }
}

run "limit_over_cap" {
  command = plan

  variables {
    limit_usd = 6
  }

  expect_failures = [var.limit_usd]
}

run "email_required_format" {
  command = plan

  variables {
    alert_email = "khong-phai-email"
  }

  expect_failures = [var.alert_email]
}
