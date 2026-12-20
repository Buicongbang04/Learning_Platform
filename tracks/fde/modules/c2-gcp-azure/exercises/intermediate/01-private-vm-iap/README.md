---
title: "VM private trên GCP: IAP, Private Google Access, cài từ bucket"
level: intermediate
services: []
files:
  - path: starter/site/compute.tf
    note: Bucket, service account và VM bạn viết
  - path: starter/site/network.tf
    note: Mạng, subnet có Private Google Access, firewall cho IAP (đã có)
  - path: starter/site/providers.tf
    note: Provider google (đã có)
  - path: starter/site/variables.tf
    note: Biến (đã có)
  - path: starter/site/.gitignore
    note: Chặn state và tfvars (đã có)
  - path: starter/COST.md
    note: Chi phí của bài này (đã có)
  - path: tests/fixtures/grader.tftest.hcl
    note: Test OpenTofu với mock provider
  - path: tests/test_private_vm_iap.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/c2-gcp-azure/exercises/intermediate/01-private-vm-iap -q
---

## Mục tiêu

Làm lại C1 intermediate 01 trên GCP. Ba chỗ khác cần biết khi khách dùng GCP: máy không có external IP vẫn gọi được Google API
nhờ **Private Google Access** (cờ của subnet, không phải endpoint), quản trị đi qua **IAP TCP forwarding** (SSH qua tunnel của
Google, firewall chỉ mở cho dải `35.235.240.0/20`), và quyền SSH theo IAM nhờ **OS Login**.

## Đề bài

`network.tf` đã có mạng, subnet private bật Private Google Access và firewall cho IAP. Viết `starter/site/compute.tf`:

- `google_storage_bucket.bundle`: tên chứa `var.run_id`, `force_destroy`, `uniform_bucket_level_access`,
  `public_access_prevention = "enforced"`.
- `google_service_account.vm` và `google_storage_bucket_iam_member.vm_reads_bundle`: service account riêng cho VM, chỉ
  `roles/storage.objectViewer` trên bucket bundle.
- `google_compute_instance.app`: `e2-standard-2`, ảnh `debian-cloud/debian-12`, ổ 30 GB `pd-balanced`, tag `iap-ssh`, một card
  mạng trong subnet private **không** `access_config`, chạy bằng service account ở trên, Secure Boot, metadata
  `enable-oslogin = "TRUE"`.
- Output `instance_name`, `zone`, `bundle_bucket`.

Chỉ dùng các loại tài nguyên trong danh sách ở test (không `google_compute_address`, router, Cloud NAT).

Debian 12 không có Docker và máy không ra internet, nên bundle phải mang theo gói `.deb` của Docker trong thư mục `debs/` (tải
bằng `apt-get download` trên một máy Debian 12 có mạng, như bài cài offline ở module 03).

## Tiêu chí đạt

`tests/test_private_vm_iap.py`:

- `test_offline_plan_types_and_secrets`: danh sách loại tài nguyên, không `access_config`, `fdecloud.static_check` với
  `tests/fixtures/grader.tftest.hcl` (mock provider) kiểm mọi ý ở trên, `secret_problems` rỗng.
- `test_live_install_over_iap` (cloud thật, có phí, mặc định SKIP; cần đủ ba điều kiện của lab và `FDE_C2_BUNDLE_DIR`):
  apply, đưa bundle lên bucket, SSH qua IAP (`gcloud compute ssh --tunnel-through-iap`), cài gói Docker, chạy `install.sh` và
  `verify.sh`, kiểm VM không có external IP, destroy, `leftovers gcp` rỗng. Danh tính của lab cần
  `roles/iap.tunnelResourceAccessor` và `roles/compute.osAdminLogin`. **Chạy bằng terminal. Chưa kiểm trên cloud thật.**

## Gợi ý

### Gợi ý 1

Private Google Access chỉ mở đường tới Google API (Cloud Storage, Artifact Registry...), không tới kho gói Debian. Đó là lý
do bundle phải mang gói theo, hoặc khách dùng một kho nội bộ (Artifact Registry remote repository).

### Gợi ý 2

VM không khai `service_account` sẽ chạy bằng service account mặc định của Compute Engine, thường có role Editor trên cả
project. Luôn tạo service account riêng.
