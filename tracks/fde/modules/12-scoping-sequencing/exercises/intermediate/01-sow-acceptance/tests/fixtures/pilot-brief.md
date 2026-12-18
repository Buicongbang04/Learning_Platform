# Brief pilot: hỏi đáp quy chế nội bộ cho Khối Pháp chế, Ngân hàng TMCP Phương Nam

Tài liệu hư cấu, do đội kinh doanh soạn sau buổi chốt pilot ngày 15/12/2026. Ngân hàng, con người và số liệu đều không
có thật.

## Khách và người liên quan

- Sponsor: bà Trần Thu Hà, Giám đốc Khối Pháp chế. Người ký hợp đồng pilot và biên bản nghiệm thu.
- Người dùng chính: chị Ngô Bích Vân, trưởng nhóm chuyên viên pháp chế; 20 chuyên viên dùng thử.
- Ban An toàn thông tin: ông Lê Minh Quân.
- Khối Công nghệ: anh Phạm Đức Long, quản trị máy chủ và AD.

## Mục tiêu và mốc

- Chuyên viên hỏi đáp trên 1.200 văn bản quy chế nội bộ (PDF có lớp chữ), câu trả lời có trích dẫn tới văn bản gốc.
- Pilot chạy từ 04/01/2027 tới 29/01/2027 (4 tuần). Buổi nghiệm thu dự kiến 29/01/2027.
- Sản phẩm: quillo 1.1.0, bản cài offline.

## Hạ tầng ngân hàng cấp

- Một máy ảo RHEL 9 trong trung tâm dữ liệu của ngân hàng: 16 vCPU, 64 GB RAM, 500 GB đĩa, **không có GPU**, không ra
  internet. Khối Công nghệ hứa bàn giao trước 28/12/2026.
- Đăng nhập qua OIDC nối với AD của ngân hàng; anh Long tạo client OIDC trước 30/12/2026.
- Tài liệu chỉ nằm trên máy ảo này; không bản sao nào ra khỏi trung tâm dữ liệu.

## Điều khách đã nói về "thế nào là được"

- Bà Hà: "Trích dẫn phải đúng ít nhất 9 trên 10 lần, sai trích dẫn là chuyên viên mất niềm tin ngay."
- Chị Vân: "Câu hỏi không có trong quy chế thì phải nói không biết. Tôi chấp nhận nó từ chối đúng ít nhất 8 trên 10 câu
  như vậy."
- Chị Vân: "Chờ quá 20 giây là chuyên viên quay lại tra tay. 95% câu hỏi phải có trả lời trong 20 giây."
- Anh Long: "Trong giờ hành chính hệ thống phải sống ít nhất 99% số lần kiểm tra."
- Ông Quân: "Trước khi nạp tài liệu thật, chúng tôi cần thấy khôi phục được từ backup trong vòng 60 phút."
- Chị Vân sẽ viết bộ 40 câu hỏi có nhãn (30 câu có căn cứ, 10 câu không có trong quy chế) trước 08/01/2027.

## Ngoài phạm vi đã thống nhất miệng

- Văn bản scan không có lớp chữ (khoảng 400 văn bản) chưa nạp trong pilot.
- Tích hợp Microsoft Teams.
