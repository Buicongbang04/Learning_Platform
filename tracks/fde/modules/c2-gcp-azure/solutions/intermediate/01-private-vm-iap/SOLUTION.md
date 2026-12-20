# Lời giải: VM private trên GCP

Lời giải: `site/compute.tf`.

- Không `access_config` là không external IP; Private Google Access của subnet cho VM gọi Cloud Storage bằng IP nội bộ.
- Service account riêng chỉ đọc bucket bundle, thay cho service account mặc định (thường là Editor của project).
- OS Login: quyền SSH đi theo IAM (`roles/compute.osAdminLogin`), thu hồi bằng IAM, không phải xoá khoá trong metadata.
- So với C1: không có interface endpoint tính phí, không có SSM; IAP là kênh quản trị, và mọi lần kết nối có trong Cloud Audit
  Logs của khách.

Phần offline đã kiểm (21/12/2026). **Phần live chưa kiểm trên cloud thật**: chưa đo thời gian, chưa kiểm cách cài gói Docker
từ `debs/`.
