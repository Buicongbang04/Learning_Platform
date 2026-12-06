---
customer: Ngân hàng TMCP Phương Nam, Phòng Tín dụng doanh nghiệp nhỏ và vừa (hư cấu)
interviewee: Chị Thu Hà, trưởng Phòng Tín dụng
requirements:
  - id: R1
    type: need
    statement: Rút thời gian xử lý một hồ sơ vay từ 9 ngày làm việc xuống 5 ngày làm việc, với khối lượng khoảng 1.200 hồ sơ mỗi tháng.
    turn: 2
    quote: mất khoảng 9 ngày làm việc để hoàn tất từ khi đủ giấy tờ đến khi báo kết quả cho khách
  - id: R2
    type: constraint
    statement: Quyết định phê duyệt hay từ chối thuộc cấp có thẩm quyền (giám đốc khối tới 10 tỷ, Hội đồng tín dụng trên 10 tỷ); hệ thống không thay thế quyết định đó.
    turn: 4
    quote: Nếu số tiền trên 10 tỷ đồng, thì cần lên Hội đồng tín dụng để xem xét và đưa ra quyết định
  - id: R3
    type: need
    statement: Người dùng hằng ngày là 60 chuyên viên tín dụng ở 25 chi nhánh, đang làm tờ trình trên Word và Excel.
    turn: 5
    quote: Người dùng hằng ngày của công cụ mới sẽ là 60 chuyên viên tín dụng tại 25 chi nhánh
  - id: R4
    type: constraint
    statement: Công cụ không được bắt chuyên viên nhập lại dữ liệu; phần mềm chấm điểm năm ngoái bị bỏ sau ba tháng vì nhập hai lần.
    turn: 6
    quote: nó bị bỏ sau ba tháng vì người dùng phải nhập lại dữ liệu từ giấy tờ gốc hai lần
  - id: R5
    type: need
    statement: Đọc được báo cáo tài chính bản scan và ảnh chụp điện thoại (khoảng 40% hồ sơ), kể cả sổ sách tự lập không kiểm toán.
    turn: 7
    quote: Khoảng 40% báo cáo tài chính của doanh nghiệp nhỏ và vừa mà chúng tôi nhận là bản scan hoặc ảnh chụp bằng điện thoại
  - id: R6
    type: constraint
    statement: Lấy dữ liệu hồ sơ từ LOS qua file CSV xuất mỗi đêm; LOS không có API và một yêu cầu thay đổi với nhà cung cấp mất khoảng 3 tháng.
    turn: 8
    quote: Dữ liệu từ LOS được xuất thành file CSV mỗi đêm
  - id: R7
    type: constraint
    statement: Hệ thống chạy trên máy chủ trong trung tâm dữ liệu của ngân hàng; không gửi tài liệu khách hàng lên cloud hay dịch vụ AI bên ngoài.
    turn: 9
    quote: Chúng tôi đã cấm việc gửi tài liệu khách hàng lên ChatGPT hoặc bất kỳ dịch vụ cloud nào khác
  - id: R8
    type: constraint
    statement: Lưu vết mọi gợi ý (số liệu lấy từ trang nào của tài liệu nào, ai xem, ai sửa gì); nhật ký giữ cùng hồ sơ tín dụng ít nhất 10 năm.
    turn: 10
    quote: Nhật ký truy vết này cần được lưu cùng với hồ sơ tín dụng ít nhất 10 năm
  - id: R9
    type: constraint
    statement: Ngân sách khoảng 2 tỷ đồng; khoản chi trên 1 tỷ phải qua Hội đồng mua sắm, mỗi vòng 6 đến 8 tuần, ngân sách năm sau chốt tháng 10.
    turn: 11
    quote: Khoản chi trên 1 tỷ đồng cần được duyệt qua Hội đồng mua sắm, mỗi vòng duyệt mất từ 6 đến 8 tuần
open_questions:
  - AI có được ghi đề xuất "nên duyệt / không nên duyệt" trong tờ trình nháp không, hay chỉ trích số liệu? Hỏi Khối Pháp chế và Quản lý rủi ro.
  - Lượt 1 nói viết tờ trình mất 15-20 phút, lượt 2 nói 3 ngày. Con số nào đúng? Đo khi ngồi cạnh chuyên viên ở chi nhánh.
  - Máy chủ trong trung tâm dữ liệu có GPU không, và ai cấp? Hỏi Khối Công nghệ.
---

# Yêu cầu sau buổi discovery với Phòng Tín dụng

Tài liệu này tóm tắt buổi phỏng vấn 12 lượt với chị Thu Hà ngày 08/12/2026 để đội thống nhất phạm vi.

## Giải pháp khách nêu và nhu cầu thật

Ban Giám đốc giao tìm "một con chatbot AI đọc hồ sơ và chấm duyệt khoản vay tự động", nhưng nhu cầu thật phía sau là trả lời khách vay trong 5 ngày làm việc thay vì 9 ngày để không mất khách vào tay đối thủ.

Chấm duyệt tự động không làm được và cũng không cần, vì quyết định thuộc cấp có thẩm quyền. Phần chậm và hay sai là chép số liệu từ giấy tờ sang mẫu tờ trình bằng tay.

## Yêu cầu chính

Mỗi hồ sơ phải xử lý xong trong 5 ngày làm việc thay vì 9 ngày như hiện nay, với khoảng 1.200 hồ sơ mỗi tháng.

Theo lượt 7, khoảng 40% báo cáo tài chính là bản scan hoặc ảnh chụp điện thoại, nên phải đọc được ảnh chụp chứ không chỉ PDF có chữ.

Theo lượt 6, phần mềm chấm điểm tín dụng năm ngoái bị bỏ sau ba tháng vì bắt nhập lại dữ liệu hai lần.

## Ràng buộc và hệ quả lên thiết kế

Ràng buộc về dữ liệu: dữ liệu không được rời trung tâm dữ liệu của ngân hàng. Hệ quả: model phải chạy trên máy chủ của ngân hàng, và cỡ model phụ thuộc GPU mà Khối Công nghệ cấp được.

Ràng buộc về hệ thống: LOS không có API và sửa LOS mất khoảng 3 tháng. Hệ quả: bản đầu chỉ đọc file CSV xuất mỗi đêm và không ghi ngược vào LOS.

Ràng buộc về kiểm toán: mọi gợi ý phải lưu vết tới trang tài liệu gốc và giữ 10 năm. Hệ quả: mỗi số liệu trong tờ trình nháp phải kèm nguồn và lịch sử sửa.

Ràng buộc về mua sắm: khoản chi trên 1 tỷ phải qua Hội đồng mua sắm 6 đến 8 tuần. Hệ quả: pilot đầu giữ dưới 1 tỷ đồng hoặc nộp hồ sơ mua sắm ngay trong tuần này.

## Thứ tự ưu tiên

Ưu tiên 1 là đọc được ảnh chụp và không bắt nhập lại, vì nếu không đọc được ảnh chụp hay vẫn bắt nhập lại thì chuyên viên sẽ bỏ công cụ như năm ngoái.

Ưu tiên 2 là lưu vết, vì thiếu lưu vết thì Khối Pháp chế không cho chạy với hồ sơ thật.

Ưu tiên 3 là thời gian xử lý 5 ngày, thước đo của cả dự án, đo lại sau pilot trên cùng loại hồ sơ.

## Câu hỏi còn mở

Câu hỏi cho Khối Pháp chế và Quản lý rủi ro: AI có được ghi đề xuất "nên duyệt" trong tờ trình nháp không?

Câu hỏi cho Khối Công nghệ: máy chủ trong trung tâm dữ liệu có GPU không, và ai cấp?

## Email xác nhận gửi chị Thu Hà

Chào chị Thu Hà, em tóm tắt điều em hiểu sau buổi hôm nay: mục tiêu là trả lời khách trong 5 ngày làm việc; hệ thống soạn nháp tờ trình, chuyên viên và cấp có thẩm quyền vẫn quyết định; hệ thống chạy trong trung tâm dữ liệu của ngân hàng, đọc CSV từ LOS và lưu vết 10 năm.

Chị sửa giúp em chỗ nào em hiểu sai, nhất là thời gian viết tờ trình (lượt 1 nói 15-20 phút, lượt 2 nói 3 ngày). Em mong chị phản hồi trước ngày 11/12/2026 để chốt lịch ngồi cạnh chuyên viên ở chi nhánh.
