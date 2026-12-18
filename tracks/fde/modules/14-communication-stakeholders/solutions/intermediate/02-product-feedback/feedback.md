---
product: quillo
source: tests/fixtures/tickets.json
issues:
  - title: Bản quét (PDF ảnh) nạp "thành công" nhưng không hỏi được gì
    tickets: [T02, T05, T08, T11, T14, T19, T22, T26, T29]
    sites: 4
    proposal: Thêm bước OCR tiếng Việt và tiếng Anh trong worker cho trang không có lớp chữ, và báo lỗi rõ khi một tài liệu nạp xong mà 0 đoạn.
  - title: Trả lời chậm, hết thời gian chờ vào giờ cao điểm buổi sáng
    tickets: [T01, T07, T12, T16, T21, T25, T28]
    sites: 3
    proposal: Hàng đợi có giới hạn và báo vị trí chờ, chặn bấm hỏi lại, đo p95 thời gian trả lời theo giờ; hướng dẫn cấu hình luồng llama.cpp theo số người dùng.
  - title: Tìm bằng từ không dấu không ra tài liệu
    tickets: [T03, T09, T15, T18, T24, T30]
    sites: 2
    proposal: Chuẩn hoá bỏ dấu cho cả câu hỏi và chỉ mục từ khoá, giữ nguyên bản có dấu cho phần trả lời.
  - title: Thêm thư mục hay người dùng mới phải sửa cấu hình và khởi động lại
    tickets: [T04, T10, T17, T27]
    sites: 2
    proposal: Nạp lại QUILLO_ACL không cần khởi động lại và cho gán quyền theo nhóm của IdP.
---

# Đề xuất cho nhóm sản phẩm: bản quét không hỏi được

Người dùng gặp gì: họ nạp hợp đồng bản quét, quillo báo nạp thành công, rồi mọi câu hỏi về hợp đồng đó đều ra "không tìm
thấy thông tin".

Bằng chứng: 9 trên 30 ticket quý 4 thuộc vấn đề này, đến từ cả 4 khách hàng, gồm T02, T05, T22 và T26.

Thiệt hại nếu không sửa: Ngân hàng Bắc Hải đang mất 2 người mỗi tuần để tự chạy OCR bên ngoài, theo T22.

Đề xuất: worker chạy OCR cho trang không có lớp chữ và báo lỗi khi tài liệu nạp xong mà 0 đoạn. Thước đo: tỉ lệ tài liệu
0 đoạn ở mỗi khách, mục tiêu dưới 1% sau một tháng.

Vì sao đứng trên chuyện trả lời chậm: chậm có 7 ticket từ 3 khách và người dùng còn hỏi lại được ngoài giờ cao điểm; bản
quét chặn hẳn dữ liệu ở cả 4 khách.

Báo lại khách: trong tuần này FDE của từng khách trả lời 9 ticket rằng nhóm sản phẩm đã nhận đề xuất; ngày có bản sửa,
FDE gửi ngày phát hành cho cả 4 khách.
