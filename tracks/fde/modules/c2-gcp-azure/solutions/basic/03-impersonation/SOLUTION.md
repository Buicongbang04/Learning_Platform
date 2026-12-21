# Lời giải: impersonate service account của khách

Lời giải: `access/main.tf`.

- Quyền vận hành gắn vào service account của khách ở mức project; quyền **trở thành** service account đó gắn trên chính nó,
  cho đúng một service account của nhà cung cấp.
- Thu hồi: khách xoá binding `serviceAccountTokenCreator` (token đã cấp sống tối đa một giờ theo mặc định), hoặc tắt service
  account (`gcloud iam service-accounts disable`): token đang có cũng ngừng dùng được.
- So với AWS: không có ExternalId vì member là một danh tính cụ thể, không phải một account; confused deputy được chặn bằng
  việc mỗi khách cấp cho một service account riêng của nhà cung cấp.

Phần offline đã kiểm (21/12/2026). **Phần live chưa kiểm trên cloud thật.**
