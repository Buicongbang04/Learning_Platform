# Lời giải: data residency đa vùng

## Hướng làm

- **Bản đồ dữ liệu:** tài liệu, chunk, embedding, log câu hỏi và câu trả lời, phản hồi người dùng đều là dữ liệu của vùng
  (embedding và log chứa hay suy ra được nội dung). Danh tính có thể ở IdP toàn cục nếu chỉ chứa thông tin nhân viên được
  phép; model nền (trọng số tải từ nhà phát hành) không phải dữ liệu khách, dùng chung được, nhưng trọng số hay adapter fine-tune trên
  dữ liệu của một vùng là dữ liệu suy ra và ở lại vùng đó; metric số tổng hợp không chứa nội dung, đi ra được.
- **Cell theo vùng:** mỗi nước một cell đầy đủ (ứng dụng, kho, chỉ mục, GPU hay endpoint model trong vùng), không gọi chéo
  khi phục vụ. Thành phần toàn cục duy nhất: danh mục định tuyến (tenant/công ty con → vùng) và kho metric tổng hợp.
- **Định tuyến:** theo vùng của dữ liệu được hỏi, không theo vị trí người hỏi. Nhân viên Việt Nam ở Đức vẫn đi vào cell Việt
  Nam; câu hỏi chạm dữ liệu hai nước thì hỏi hai cell, mỗi cell trả phần được phép, gộp ở phía người dùng hay ở cell của
  người hỏi chỉ với nội dung được phép chuyển (cần ý kiến pháp chế).
- **Báo cáo toàn tập đoàn:** chỉ số tổng hợp (số câu hỏi, độ trễ, tỉ lệ hữu ích) với ngưỡng tối thiểu nhóm để không suy ra
  cá nhân.
- **Backup:** trong vùng, hoặc vùng thứ hai được quy định cho phép (ví dụ Đức sang một vùng khác trong EU); khôi phục thử định
  kỳ có biên bản.
- **Bằng chứng:** sơ đồ luồng dữ liệu, cấu hình chặn ghi ra ngoài vùng (SCP, chính sách bucket), log truy cập, kết quả quét
  định kỳ không có dữ liệu vùng nằm ngoài vùng.

## Rubric (6 mục, đạt khi ≥ 4)

| Mục | Đạt khi |
| --- | --- |
| Bản đồ dữ liệu | Có cả embedding và log câu hỏi, giải thích vì sao chúng bị ràng buộc |
| Cell theo vùng | Không phụ thuộc chéo vùng khi phục vụ; nêu rõ phần toàn cục |
| Định tuyến | Theo vùng của dữ liệu; có cách xử lý câu hỏi chạm nhiều vùng |
| Dữ liệu qua biên giới | Chỉ tổng hợp, có ngưỡng chống suy ra cá nhân |
| Backup | Trong vùng hay vùng được phép, có khôi phục thử |
| Bằng chứng | Ít nhất ba loại bằng chứng cụ thể cho kiểm toán |
