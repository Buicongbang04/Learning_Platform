# Lời giải: tự review portfolio capstone

## Hướng làm

Portfolio FDE không phải danh sách milestone đã qua. Người phỏng vấn có 10 phút để đọc, nên chỉ chọn ba sản phẩm, mỗi cái
kể theo cùng một khuôn: vấn đề của khách (một câu, có ràng buộc), quyết định của bạn và phương án đã bỏ, bằng chứng (đường
dẫn tới tệp trong repo của bạn, con số), và điều sẽ làm khác nếu làm lại.

Bộ ba nên phủ ba loại việc khác nhau của FDE, ví dụ:

- Hạ tầng ở site khách: cài air-gapped (m03) hoặc Helm trên k3s của khách không có cluster-admin (m06). Bằng chứng: lệnh cài
  một dòng, thời gian cài, danh sách quyền đã xin IT.
- Niềm tin: eval chống bịa (m09). Bằng chứng: bảng số trước và sau nâng cấp, ngưỡng chặn phát hành.
- Khách và tiền: scoping (m12) hoặc báo cáo ROI (m13). Bằng chứng: phạm vi đã cắt, con số ROI và giả định yếu nhất.

Phần khoảng trống: đặt cạnh một tin tuyển FDE thật (tên công ty để trong ghi chú riêng), liệt kê yêu cầu bạn chưa có bằng
chứng (ví dụ cloud thật, vì module 19 chạy trên LocalStack) và việc cụ thể để lấp trước buổi phỏng vấn (Cloud lab C1).

Phần câu hỏi đoán trước: với mỗi sản phẩm, câu "nếu khách có gấp 10 lần dữ liệu thì sao?" và câu "phần nào là của bạn?".
Viết sẵn câu trả lời hai câu.

## Rubric

6 mục, đạt khi ≥ 4.

| Mục | Đạt khi |
| --- | --- |
| Chọn lọc | Đúng ba sản phẩm, phủ ít nhất hai loại việc khác nhau (hạ tầng, niềm tin, khách và tiền) |
| Quyết định | Mỗi sản phẩm nêu một quyết định của chính bạn và phương án đã bỏ |
| Bằng chứng | Mỗi sản phẩm có đường dẫn tới tệp trong repo và ít nhất một con số |
| Nhìn lại | Mỗi sản phẩm có một điều sẽ làm khác, cụ thể tới mức làm được |
| Khoảng trống | Đối chiếu với một tin tuyển thật, có việc lấp khoảng trống kèm hạn |
| Đọc nhanh | Cả bài đọc trong 10 phút: tóm tắt một đoạn ở đầu, không chép lại đề milestone |
