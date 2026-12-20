resource "google_compute_network" "lab" {
  name                    = "fde-c2-${var.run_id}"
  auto_create_subnetworks = false
}

resource "google_compute_subnetwork" "private" {
  name                     = "fde-c2-${var.run_id}-private"
  network                  = google_compute_network.lab.id
  region                   = var.region
  ip_cidr_range            = var.subnet_cidr
  private_ip_google_access = true
}

resource "google_compute_firewall" "iap_ssh" {
  name          = "fde-c2-${var.run_id}-iap-ssh"
  network       = google_compute_network.lab.id
  direction     = "INGRESS"
  source_ranges = ["35.235.240.0/20"]
  target_tags   = ["iap-ssh"]

  allow {
    protocol = "tcp"
    ports    = ["22"]
  }
}
