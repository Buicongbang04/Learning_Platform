# Lời giải: BYOC, tách control plane và data plane

## Hướng làm

- **Ranh giới:** control plane (tài khoản nhà cung cấp) giữ danh mục khách, phiên bản mong muốn của mỗi khách, kênh phát
  hành, dashboard sức khoẻ tổng hợp. Data plane (tài khoản khách) giữ toàn bộ ứng dụng, dữ liệu, model, khoá KMS của khách,
  và một agent. Chỉ metric số, trạng thái sức khoẻ, phiên bản, log đã che PII đi ra; tài liệu, câu hỏi, embedding không bao
  giờ ra.
- **Kênh điều khiển kéo:** agent trong data plane gọi ra (HTTPS, mTLS) hỏi phiên bản mong muốn và lệnh vận hành đã ký; khách
  không mở cổng vào nào và cắt được bằng một luật tường lửa ra. Lệnh có chữ ký và hạn dùng (như bài basic 02).
- **Quyền:** cross-account role cho nhà cung cấp chỉ dùng khi cần can thiệp tay (break-glass), trust policy có ExternalId
  riêng mỗi khách, permission boundary do khách đặt, phiên có thời hạn; mọi hành động đi qua CloudTrail của khách.
- **Cập nhật:** vòng canary (khách nội bộ, rồi 2 khách đồng ý thí điểm, rồi 20%, rồi còn lại), tự dừng khi chỉ số sức khoẻ
  xấu; khách đặt cửa sổ bảo trì và hoãn tối đa N ngày; quay lui về phiên bản trước theo từng khách.
- **Mất control plane:** data plane chạy tiếp ở phiên bản hiện tại, chỉ không nhận cập nhật và không gửi metric; người dùng
  không thấy gì khác. Agent đệm metric trong một giới hạn.
- **Chi phí:** hạ tầng nằm trong hoá đơn AWS của khách; nhà cung cấp công bố kích thước mặc định và dashboard chi phí, khách
  quyết định Reserved/Savings Plans.

## Rubric (6 mục, đạt khi ≥ 4)

| Mục | Đạt khi |
| --- | --- |
| Ranh giới dữ liệu | Liệt kê rõ dữ liệu được ra và không bao giờ ra |
| Kênh kéo | Data plane gọi ra, không cổng vào; lệnh có chữ ký |
| Quyền tối thiểu | ExternalId mỗi khách, permission boundary của khách, phiên ngắn, break-glass có duyệt |
| Độc lập khi mất kết nối | Data plane chạy tiếp, nêu người dùng thấy gì |
| Kiểm toán | Hành động của nhà cung cấp có vết trong tài khoản khách (CloudTrail, log của agent) |
| Phát hành | Canary qua nhiều khách, tự dừng, quay lui theo khách, khách hoãn được |
