resource "google_storage_bucket" "bundle" {
  name                        = "fde-c2-bundle-${var.run_id}"
  location                    = var.region
  force_destroy               = true
  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"
}

resource "google_service_account" "vm" {
  account_id   = "fde-c2-vm-${substr(var.run_id, 0, 12)}"
  display_name = "Máy quillo của lab C2"
}

resource "google_storage_bucket_iam_member" "vm_reads_bundle" {
  bucket = google_storage_bucket.bundle.name
  role   = "roles/storage.objectViewer"
  member = "serviceAccount:${google_service_account.vm.email}"
}

resource "google_compute_instance" "app" {
  name         = "fde-c2-quillo-${var.run_id}"
  zone         = var.zone
  machine_type = "e2-standard-2"
  tags         = ["iap-ssh"]

  boot_disk {
    initialize_params {
      image = "debian-cloud/debian-12"
      size  = 30
      type  = "pd-balanced"
    }
  }

  network_interface {
    subnetwork = google_compute_subnetwork.private.id
  }

  service_account {
    email  = google_service_account.vm.email
    scopes = ["cloud-platform"]
  }

  shielded_instance_config {
    enable_secure_boot = true
  }

  metadata = {
    enable-oslogin = "TRUE"
  }
}

output "instance_name" {
  value = google_compute_instance.app.name
}

output "zone" {
  value = google_compute_instance.app.zone
}

output "bundle_bucket" {
  value = google_storage_bucket.bundle.name
}
