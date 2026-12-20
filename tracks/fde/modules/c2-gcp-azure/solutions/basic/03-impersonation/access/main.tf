resource "google_service_account" "vendor_ops" {
  account_id   = "vnd-ops-${substr(var.run_id, 0, 12)}"
  display_name = "Nhà cung cấp quillo vận hành (impersonate)"
}

resource "google_project_iam_member" "vendor_ops_compute" {
  project = var.project
  role    = "roles/compute.instanceAdmin.v1"
  member  = "serviceAccount:${google_service_account.vendor_ops.email}"
}

resource "google_project_iam_member" "vendor_ops_iap" {
  project = var.project
  role    = "roles/iap.tunnelResourceAccessor"
  member  = "serviceAccount:${google_service_account.vendor_ops.email}"
}

resource "google_service_account_iam_member" "vendor_impersonates" {
  service_account_id = google_service_account.vendor_ops.name
  role               = "roles/iam.serviceAccountTokenCreator"
  member             = "serviceAccount:${var.vendor_sa_email}"
}

output "customer_sa_email" {
  value = google_service_account.vendor_ops.email
}
