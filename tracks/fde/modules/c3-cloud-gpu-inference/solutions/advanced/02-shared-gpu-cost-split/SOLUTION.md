# Lời giải: chia chi phí GPU dùng chung

## Hướng làm

Đơn vị: GPU-giây theo tenant, đo từ log của server LLM (mỗi yêu cầu có header tenant, thời gian xử lý). Phần cố định (khấu hao,
vận hành, phần rảnh) chia theo tỉ lệ dung lượng đảm bảo mỗi tenant đã đặt, hay đều nếu không ai đặt; phần biến đổi (điện theo
tải, giờ cloud bật thêm lúc cao điểm) chia theo GPU-giây thực dùng. Bảng một tháng: tổng chi phí, mỗi tenant một dòng gồm phần
cố định, phần biến đổi, tổng; cột cuối khớp tổng chi phí. Tranh chấp: mỗi tenant nhận báo cáo GPU-giây theo ngày của chính họ
và đối chiếu với log yêu cầu của họ.

## Rubric

6 mục, đạt khi ≥ 4.

| Mục | Đạt khi |
| --- | --- |
| Đơn vị đo | Chọn một đơn vị đo mức dùng, nói vì sao và đo ở đâu |
| Cố định và biến đổi | Tách phần cố định khỏi phần biến đổi, có cách chia riêng cho mỗi phần |
| Phần rảnh | Nói rõ ai trả phần GPU rảnh |
| Dung lượng đảm bảo | Tenant đòi dung lượng đảm bảo trả cho phần đó |
| Bảng khớp tổng | Bảng ví dụ năm tenant có tổng bằng tổng chi phí |
| Đối chiếu | Có cách để tenant tự kiểm số đo của mình |
