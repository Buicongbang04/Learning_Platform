mock_provider "google" {
  mock_resource "google_service_account" {
    defaults = {
      email = "vnd-ops-r1@fde-c2-lab.iam.gserviceaccount.com"
      name  = "projects/fde-c2-lab/serviceAccounts/vnd-ops-r1@fde-c2-lab.iam.gserviceaccount.com"
    }
  }
}

variables {
  project         = "fde-c2-lab"
  run_id          = "r1"
  vendor_sa_email = "deployer@vendor-ops.iam.gserviceaccount.com"
}

run "impersonation_on_one_sa" {
  command = apply

  assert {
    condition     = google_service_account_iam_member.vendor_impersonates.service_account_id == google_service_account.vendor_ops.name
    error_message = "quyền impersonate gắn trên đúng service account vendor_ops, không ở mức project"
  }

  assert {
    condition     = google_service_account_iam_member.vendor_impersonates.role == "roles/iam.serviceAccountTokenCreator" && google_service_account_iam_member.vendor_impersonates.member == "serviceAccount:${var.vendor_sa_email}"
    error_message = "chỉ service account của nhà cung cấp được roles/iam.serviceAccountTokenCreator"
  }

  assert {
    condition     = strcontains(google_service_account.vendor_ops.account_id, var.run_id)
    error_message = "account_id chứa var.run_id"
  }
}

run "bad_vendor_email" {
  command = plan

  variables {
    vendor_sa_email = "someone@gmail.com"
  }

  expect_failures = [var.vendor_sa_email]
}
