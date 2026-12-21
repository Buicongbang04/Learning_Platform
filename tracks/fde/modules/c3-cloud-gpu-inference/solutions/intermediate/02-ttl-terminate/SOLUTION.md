# Lời giải: TTL và kiểm toán máy GPU

Lời giải: `audit.py`. `gpu/` là lời giải basic 01.

- Mỗi lớp thiếu một dòng riêng, để người đọc biết sửa lớp nào.
- Tag sai dạng tính như thiếu: một tag không đọc được không bảo vệ được gì.
- Dùng được trên account của khách hằng ngày: chạy bằng role chỉ đọc (`ec2:DescribeInstances`,
  `ec2:DescribeInstanceAttribute`) và gửi danh sách cho người trực.

Phần offline đã kiểm (21/12/2026). **Phần live chưa kiểm trên cloud thật**: chưa đo thời gian từ `shutdown` tới `terminated`.
