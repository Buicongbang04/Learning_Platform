# Lời giải: máy private trong account khách, cài bằng SSM

Lời giải: `site/compute.tf`.

- AMI lấy từ tham số SSM công khai, không ghi cứng ID: ID AMI khác theo region và đổi mỗi bản vá.
- Role của máy có đúng hai thứ: `AmazonSSMManagedInstanceCore` (đăng ký SSM, Run Command, Session Manager) và đọc bundle.
  Không có quyền ghi S3 hay quyền IAM.
- `force_destroy` trên bucket bundle: không có thì `destroy` dừng vì bucket còn đối tượng, và máy cùng endpoint vẫn chạy
  tính phí trong lúc bạn đi tìm lỗi.
- Cài qua SSM thay cho SSH: không mở cổng vào, không có khoá SSH để lộ, mọi lệnh có vết trong SSM và CloudTrail của khách.

Phần offline đã kiểm (21/12/2026). **Phần live chưa kiểm trên cloud thật**: chưa đo thời gian cài, và việc `dnf install
docker` qua S3 gateway endpoint dựa trên tài liệu của Amazon Linux 2023, chưa chạy.
