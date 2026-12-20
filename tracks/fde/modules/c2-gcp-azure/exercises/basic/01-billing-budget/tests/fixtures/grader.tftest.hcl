mock_provider "google" {
  mock_data "google_project" {
    defaults = {
      number = "123456789012"
    }
  }
}

variables {
  project         = "fde-c2-lab"
  billing_account = "0A1B2C-3D4E5F-6A7B8C"
  alert_email     = "ops@example.com"
  run_id          = "r1"
}

run "budget_first" {
  command = apply

  assert {
    condition     = google_billing_budget.lab.billing_account == var.billing_account && strcontains(google_billing_budget.lab.display_name, var.run_id)
    error_message = "budget trên đúng billing account, tên chứa var.run_id"
  }

  assert {
    condition     = toset(google_billing_budget.lab.budget_filter[0].projects) == toset(["projects/123456789012"])
    error_message = "budget chỉ tính chi tiêu của project lab (projects/<số project>)"
  }

  assert {
    condition     = google_billing_budget.lab.amount[0].specified_amount[0].currency_code == "USD" && tonumber(google_billing_budget.lab.amount[0].specified_amount[0].units) == var.limit_usd
    error_message = "hạn mức bằng var.limit_usd, đơn vị USD"
  }

  assert {
    condition     = length([for r in google_billing_budget.lab.threshold_rules : r if r.spend_basis == "CURRENT_SPEND" && r.threshold_percent <= 0.8]) == 1 && length([for r in google_billing_budget.lab.threshold_rules : r if r.spend_basis == "FORECASTED_SPEND" && r.threshold_percent <= 1.0]) == 1
    error_message = "một ngưỡng CURRENT_SPEND ≤ 0,8 và một ngưỡng FORECASTED_SPEND ≤ 1,0"
  }

  assert {
    condition     = toset(google_billing_budget.lab.all_updates_rule[0].monitoring_notification_channels) == toset([google_monitoring_notification_channel.email.id]) && google_monitoring_notification_channel.email.type == "email" && google_monitoring_notification_channel.email.labels.email_address == var.alert_email
    error_message = "cảnh báo gửi qua một notification channel email tới var.alert_email"
  }
}

run "limit_over_cap" {
  command = plan

  variables {
    limit_usd = 6
  }

  expect_failures = [var.limit_usd]
}
