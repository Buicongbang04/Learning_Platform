# Lời giải: bảng chi phí lab C3 và quota GPU

Lời giải: `COST.md`, `quota.py`.

- Tổng 6,95 USD, phần lớn là dự phòng 12 giờ on-demand; phần chạy thật dưới 1 USD vì TTL giới hạn máy ở 2 giờ.
- `L-3819A6DF` là "All G and VT Spot Instance Requests", `L-DB2E81BA` là "Running On-Demand G and VT instances", cả hai tính
  bằng vCPU. Mã quota lấy theo tài liệu Service Quotas của EC2; kiểm lại trong console nếu AWS đổi.
- `get_service_quota` báo `NoSuchResourceException` khi quota chưa từng được áp riêng cho tài khoản; giá trị đúng khi đó là giá
  trị mặc định.
- Giá theo bảng giá công bố, **không mở lại trang giá ngày 21/12/2026**. Giá spot đổi theo giờ và theo AZ; `max_price` mới là
  thứ bảo đảm trần.

Phần offline đã kiểm (21/12/2026). **Phần live chưa kiểm trên cloud thật.**
