data "google_project" "this" {
  project_id = var.project
}

resource "google_monitoring_notification_channel" "email" {
  display_name = "fde-c2-${var.run_id}"
  type         = "email"
  labels = {
    email_address = var.alert_email
  }
}

resource "google_billing_budget" "lab" {
  billing_account = var.billing_account
  display_name    = "fde-c2-${var.run_id}"

  budget_filter {
    projects = ["projects/${data.google_project.this.number}"]
  }

  amount {
    specified_amount {
      currency_code = "USD"
      units         = tostring(var.limit_usd)
    }
  }

  threshold_rules {
    threshold_percent = 0.8
    spend_basis       = "CURRENT_SPEND"
  }

  threshold_rules {
    threshold_percent = 1.0
    spend_basis       = "FORECASTED_SPEND"
  }

  all_updates_rule {
    monitoring_notification_channels = [google_monitoring_notification_channel.email.id]
  }
}

output "budget_name" {
  value = google_billing_budget.lab.name
}
