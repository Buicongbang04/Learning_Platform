mock_provider "google" {
  mock_resource "google_service_account" {
    defaults = {
      email = "fde-c2-vm-r1@fde-c2-lab.iam.gserviceaccount.com"
    }
  }
}

variables {
  project = "fde-c2-lab"
  run_id  = "r1"
}

run "private_vm" {
  command = apply

  assert {
    condition     = google_compute_instance.app.machine_type == "e2-standard-2" && contains(google_compute_instance.app.tags, "iap-ssh")
    error_message = "VM e2-standard-2 mang tag iap-ssh"
  }

  assert {
    condition     = length(google_compute_instance.app.network_interface) == 1 && length(google_compute_instance.app.network_interface[0].access_config) == 0 && google_compute_instance.app.network_interface[0].subnetwork == google_compute_subnetwork.private.id
    error_message = "VM chỉ có một card mạng trong subnet private, không access_config (không external IP)"
  }

  assert {
    condition     = google_compute_instance.app.service_account[0].email == google_service_account.vm.email
    error_message = "VM chạy bằng service account riêng, không phải service account mặc định của Compute Engine"
  }

  assert {
    condition     = google_compute_instance.app.metadata["enable-oslogin"] == "TRUE" && google_compute_instance.app.shielded_instance_config[0].enable_secure_boot
    error_message = "bật OS Login (quyền SSH theo IAM) và Secure Boot"
  }

  assert {
    condition     = google_storage_bucket.bundle.force_destroy && google_storage_bucket.bundle.uniform_bucket_level_access && google_storage_bucket.bundle.public_access_prevention == "enforced" && strcontains(google_storage_bucket.bundle.name, var.run_id)
    error_message = "bucket bundle: tên chứa run_id, force_destroy, uniform access, chặn public"
  }

  assert {
    condition     = google_storage_bucket_iam_member.vm_reads_bundle.bucket == google_storage_bucket.bundle.name && google_storage_bucket_iam_member.vm_reads_bundle.role == "roles/storage.objectViewer" && google_storage_bucket_iam_member.vm_reads_bundle.member == "serviceAccount:${google_service_account.vm.email}"
    error_message = "service account của VM chỉ đọc đối tượng trong bucket bundle"
  }

  assert {
    condition     = google_compute_subnetwork.private.private_ip_google_access && toset(google_compute_firewall.iap_ssh.source_ranges) == toset(["35.235.240.0/20"])
    error_message = "network.tf đã cho: Private Google Access bật, firewall chỉ mở cho dải IAP"
  }
}
