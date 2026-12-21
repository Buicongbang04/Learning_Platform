# Lời giải: bảng chi phí lab C1

Lời giải: `COST.md`. Tổng 2,48 USD cho 3 giờ, trong đó 1,96 USD là dự phòng quên destroy 12 giờ; phần chạy thật khoảng 0,52
USD. Dữ liệu qua interface endpoint chỉ là lệnh và log SSM; bundle đi qua S3 gateway endpoint (miễn phí).

- Đơn giá là giá on-demand `us-east-1` công bố trên các trang ở dòng `Nguồn`. Builder ghi theo bảng giá đã biết, **không
  mở lại trang giá ngày 21/12/2026** (phiên dựng không truy cập AWS); kiểm lại từng dòng trước khi chạy.
- Interface endpoint tính theo ENI mỗi AZ, nên 4 endpoint × 2 AZ × 0,01 USD/giờ gần bằng giá máy `t3.large`.
- Elastic IP tính phí từ tháng 2/2024 kể cả khi đang gắn vào máy; lab không cần IP public nào.
