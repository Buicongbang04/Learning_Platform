# Xin duyệt máy chủ cho trợ lý rà soát hợp đồng (hư cấu)

Tổng công ty Bảo hiểm Sao Mai. Công ty, người và số liệu đều hư cấu; số liệu máy đọc được nằm ở `facts.yaml` cùng thư
mục.

## Kết quả đo mở rộng (12 tuần, ba văn phòng)

Sau pilot ở Hà Nội, trợ lý chạy trên máy chủ mượn của nhà cung cấp cho cả ba văn phòng rà soát trong 12 tuần. Nhóm triển
khai đo theo thiết kế có nhóm đối chứng (mỗi văn phòng có một tổ chưa dùng trợ lý trong 6 tuần đầu):

- Thời gian tiết kiệm mỗi hợp đồng: ước lượng **19 phút**, khoảng tin cậy 95% từ **12 tới 26 phút**.
- Ban Pháp chế rà khoảng **400 hợp đồng mỗi tháng** (4.800 hợp đồng mỗi năm), ổn định trong ba năm qua.
- Lỗi bỏ sót điều khoản bị phát hiện sau khi ký: năm 2025 có 31 lỗi. Với tỉ lệ cảnh báo đúng đo được, trợ lý tránh được
  khoảng **6 tới 14 lỗi mỗi năm**, ước lượng giữa là **10**. Phòng Tài chính ước chi phí trung bình một lỗi (sửa phụ lục,
  bồi thường, giờ luật sư ngoài) là **15 triệu đồng**.
- Chi phí đầy đủ một giờ công chuyên viên pháp chế (lương, bảo hiểm, phúc lợi), theo Phòng Nhân sự: **350.000 đồng**.

## Báo giá và chi phí chạy

- Máy chủ GPU đặt tại phòng máy của công ty: **620 triệu đồng**, khấu hao **5 năm** theo chính sách kế toán.
- Vận hành mỗi năm (điện, chỗ đặt máy, giờ quản trị của Phòng CNTT): **96 triệu đồng**.
- Hợp đồng hỗ trợ và cập nhật phần mềm của nhà cung cấp: **180 triệu đồng mỗi năm**.

## Quy định của Phòng Tài chính

- Dự án đầu tư dùng lãi suất chiết khấu **12%/năm** và đánh giá trên **3 năm**.
- Khoản chi đầu tư từ 500 triệu đồng trở lên do **Giám đốc Tài chính, ông Lê Minh Quân**, duyệt. Dưới mức đó Giám đốc
  CNTT duyệt.
- Ông Quân duyệt các tờ trình đầu tư trong buổi họp ngân sách ngày **29/12/2026**. Tờ trình gửi sau ngày đó chuyển sang kỳ
  duyệt quý 2/2027.
- Máy chủ mượn của nhà cung cấp phải trả lại ngày **15/01/2027**.

## Lời nhắn của ông Quân (21/12/2026)

> Gửi tôi một trang thôi. Tôi cần biết bỏ ra bao nhiêu, bao lâu thì lấy lại, và nếu con số tiết kiệm của các anh chị
> thấp hơn kỳ vọng thì sao.
