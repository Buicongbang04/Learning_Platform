---
customer: Phòng Pháp chế của tập đoàn (hư cấu)
interviewees: chị Ngọc Lan (trưởng Phòng Pháp chế), anh Quang (An ninh thông tin)
transcript: discovery/transcript-m11.jsonl
requirements:
  - id: R1
    statement: Phòng Pháp chế nhận khoảng 180 hợp đồng mỗi tháng cần rà soát; hệ thống phải theo kịp khối lượng đó.
    priority: must
    turn: 5
    quote: Mỗi tháng, Phòng Pháp chế nhận khoảng 180 hợp đồng cần rà soát
  - id: R2
    statement: Rút thời gian chờ ý kiến pháp lý của các phòng kinh doanh từ 4 ngày xuống 2 ngày làm việc.
    priority: must
    turn: 2
    quote: giảm thời gian chờ đợi ý kiến pháp lý từ 4 ngày xuống còn 2 ngày làm việc
  - id: R3
    statement: Ý kiến pháp lý cuối cùng do luật sư ký và chịu trách nhiệm; hệ thống không tự sửa hay tự duyệt hợp đồng.
    priority: must
    turn: 3
    quote: Ý kiến pháp lý cuối cùng phải do luật sư ký và chịu trách nhiệm
  - id: R4
    statement: Mỗi câu trả lời chỉ ra điều khoản và trích nguyên văn kèm số điều; không có trích dẫn thì luật sư không dùng được.
    priority: must
    turn: 3
    quote: Hệ thống chỉ được chỉ ra điều khoản và trích đúng nguyên văn kèm số điều
  - id: R5
    statement: Người dùng là 12 luật sư Phòng Pháp chế và 6 chuyên viên Phòng Tài chính; mỗi phòng chỉ được xem hợp đồng của phòng mình, thư mục board chỉ quản trị viên hệ thống xem.
    priority: must
    turn: 4
    quote: Mỗi phòng chỉ được xem hợp đồng của phòng mình
  - id: R6
    statement: Lấy hợp đồng thẳng từ file share \\fileserver\contracts (thư mục legal, finance, board), không bắt các phòng tải lên lần hai.
    priority: must
    turn: 6
    quote: Hợp đồng hiện được lưu trên file server tại \\fileserver\contracts
  - id: R7
    statement: Đọc được hợp đồng PDF và Word tiếng Anh, phần lớn hợp đồng trên share ở hai định dạng này.
    priority: should
    turn: 6
    quote: Phần lớn là các tệp PDF và Word tiếng Anh
  - id: R8
    statement: Đăng nhập bằng tài khoản công ty qua Keycloak của tập đoàn, không có tài khoản riêng trong hệ thống.
    priority: must
    turn: 7
    quote: sử dụng tài khoản công ty qua Keycloak của tập đoàn
  - id: R9
    statement: Người nghỉ việc hay chuyển phòng mất quyền trong ngày, theo thay đổi trên Keycloak.
    priority: must
    turn: 14
    quote: quyền truy cập vào các ứng dụng nội bộ sẽ được thu hồi ngay lập tức thông qua Keycloak
  - id: R10
    statement: Dữ liệu hợp đồng không ra ngoài, không lên cloud hay dịch vụ AI bên ngoài; LLM và embedding chạy trong hệ thống nội bộ.
    priority: must
    turn: 8
    quote: Dữ liệu hợp đồng sẽ không được gửi ra ngoài, lên cloud hoặc dịch vụ AI bên ngoài
  - id: R11
    statement: Chạy trên cluster Kubernetes của tập đoàn trong một namespace riêng, không có quyền quản trị cụm, không có GPU.
    priority: must
    turn: 9
    quote: chúng tôi chỉ cấp cho bên cài đặt một namespace riêng biệt, không có quyền quản trị toàn bộ cụm
  - id: R12
    statement: Hạ tầng nội bộ không có internet; phần mềm và model mang vào qua USB hoặc mạng riêng, không tải từ internet.
    priority: must
    turn: 13
    quote: Vùng máy chủ nội bộ của chúng tôi hiện tại không có kết nối internet
  - id: R13
    statement: Mọi thay đổi trên production cần phiếu thay đổi và làm trong cửa sổ bảo trì tối thứ Bảy.
    priority: should
    turn: 9
    quote: Mọi thay đổi cần phải thông qua phiếu thay đổi và thực hiện trong cửa sổ bảo trì tối thứ Bảy
  - id: R14
    statement: Lưu vết mọi lần truy cập (ai, lúc nào, hỏi gì, mở hay trích hợp đồng nào), đẩy nhật ký về SIEM; kiểm toán nội bộ rà mỗi quý.
    priority: must
    turn: 10
    quote: Chúng cần được đẩy về hệ thống SIEM của An ninh thông tin
  - id: R15
    statement: Nhật ký truy cập giữ 5 năm; câu hỏi và câu trả lời giữ trong vòng 90 ngày.
    priority: must
    turn: 11
    quote: Nhật ký truy cập hệ thống phải giữ lại trong vòng 5 năm
  - id: R16
    statement: Hợp đồng đã xoá khỏi share phải biến mất khỏi hệ thống trong vòng một ngày, kể cả bản sao và chỉ mục.
    priority: must
    turn: 11
    quote: Dữ liệu hợp đồng đã xoá khỏi share thì phải biến mất khỏi hệ thống trong vòng một ngày
  - id: R17
    statement: Ngân sách khoảng 1,2 tỷ đồng; khoản mua trên 500 triệu qua Ban Mua sắm với 3 báo giá và đánh giá an ninh nhà cung cấp, mất 4 đến 6 tuần.
    priority: must
    turn: 12
    quote: Ngân sách cho việc này khoảng 1,2 tỷ đồng trong năm nay
  - id: R18
    statement: Đọc được khoảng 15% hợp đồng là bản scan từ giấy.
    priority: should
    turn: 6
    quote: khoảng 15% là bản scan từ giấy
open_questions:
  - Lượt 1 nói 50 đến 100 hợp đồng mỗi tháng, lượt 5 nói 180; cả hai lượt nói 2 đến 4 giờ cho một hợp đồng. Số nào đúng? Hỏi chị Lan số từ sổ theo dõi của phòng, và đo khi ngồi cạnh luật sư (lượt 15).
  - 90 ngày ở lượt 11 là thời hạn giữ tối thiểu hay tối đa của câu hỏi và câu trả lời? Hỏi anh Quang và Phòng Pháp chế.
  - Lượt 7 nói dùng Keycloak nhưng "không sử dụng đăng nhập một lần". quillo đăng nhập qua OIDC với Keycloak được không, nhóm nào ứng với phòng nào? Hỏi nhóm IT quản trị Keycloak.
  - Nhật ký gửi về SIEM theo định dạng và giao thức nào? Hỏi An ninh thông tin.
  - Đánh giá an ninh nhà cung cấp phải xong trước khi pilot dùng hợp đồng thật không? Hỏi Ban Mua sắm.
stakeholders:
  - role: Trưởng Phòng Pháp chế (chị Ngọc Lan)
    concern: Rút thời gian chờ ý kiến pháp lý từ 4 xuống 2 ngày; luật sư vẫn ký và chịu trách nhiệm; câu trả lời phải trích nguyên văn kèm số điều.
  - role: Đại diện An ninh thông tin (anh Quang)
    concern: Hợp đồng không ra khỏi hệ thống nội bộ; đăng nhập qua Keycloak; lưu vết truy cập về SIEM, giữ 5 năm.
  - role: Ban Tổng Giám đốc (sponsor, không dự buổi khảo sát)
    concern: Muốn "trợ lý AI như ChatGPT tự rà soát và tự sửa hợp đồng" để các phòng kinh doanh không phải chờ lâu.
  - role: Ban Mua sắm (chưa gặp)
    concern: Khoản trên 500 triệu cần 3 báo giá và đánh giá an ninh nhà cung cấp, 4 đến 6 tuần.
---

# Yêu cầu sau buổi khảo sát với Phòng Pháp chế và An ninh thông tin

## Con số đo được

Khối lượng: khoảng 180 hợp đồng mỗi tháng (lượt 5).

## Giải pháp khách nêu và nhu cầu thật

Ban Tổng Giám đốc đặt hàng "trợ lý AI tự rà soát và tự sửa hợp đồng"; điều họ thật sự cần là phòng kinh doanh có ý kiến pháp lý trong 2 ngày thay vì 4, còn luật sư vẫn ký.

## Nguồn

Nguồn: lượt 3, chị Lan nói luật sư ký ý kiến pháp lý cuối cùng.

## Mối lo của hai bên

Chị Lan lo câu trả lời không có trích dẫn; anh Quang lo hợp đồng bị gửi lên cloud.

## Ràng buộc khách không tự nói và hệ quả

Lưu vết: mọi lần hỏi đẩy về SIEM, giữ 5 năm (lượt 10–11). Hệ quả: nhật ký truy cập làm ngay trong pilot, không dời tới production.

Mua sắm: khoản trên 500 triệu cần 3 báo giá và đánh giá an ninh nhà cung cấp (lượt 12). Hệ quả: pilot bắt đầu sau vòng mua sắm 4 đến 6 tuần.

## Câu hỏi còn mở

Câu hỏi cho anh Quang: 90 ngày ở lượt 11 là thời hạn giữ tối thiểu hay tối đa của câu hỏi và câu trả lời?

Câu hỏi cho chị Lan: mỗi tháng 50 đến 100 hợp đồng (lượt 1) hay 180 (lượt 5)?
