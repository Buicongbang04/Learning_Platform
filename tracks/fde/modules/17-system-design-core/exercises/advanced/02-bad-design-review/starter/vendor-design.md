# Thiết kế đề xuất: đồng bộ đơn hàng từ 300 cửa hàng về trung tâm (bản của nhà thầu cũ)

Mục tiêu: mỗi cửa hàng gửi đơn hàng về trung tâm để báo cáo doanh thu theo giờ. 300 cửa hàng, mỗi cửa hàng tới 2.000 đơn
mỗi giờ cao điểm.

1. Mỗi cửa hàng chạy một script mỗi phút, đọc mọi đơn trong ngày từ database của cửa hàng và gửi toàn bộ qua HTTP POST
   tới API trung tâm.
2. API trung tâm nhận danh sách đơn, xoá mọi đơn cũ của cửa hàng đó trong ngày rồi chèn lại toàn bộ, trong một giao dịch.
3. API chạy trên một máy ảo, database Postgres trên cùng máy ảo đó. Backup bằng snapshot máy ảo mỗi tuần.
4. Nếu POST lỗi, script thử lại ngay lập tức tối đa 100 lần.
5. Báo cáo doanh thu chạy thẳng trên bảng đơn hàng, mỗi lần quản lý mở dashboard (khoảng 200 người, tự làm mới mỗi 10 giây).
6. Mã cửa hàng gửi trong body; API tin mã đó, không cần xác thực vì chạy trong VPN.
7. Đồng hồ của máy cửa hàng dùng làm thời gian đơn hàng.
