---
customer: Khối Pháp chế, Ngân hàng TMCP Phương Nam (hư cấu)
source: tests/fixtures/backlog.yaml
capacity_days: 16
must: [B01, B02, B03, B04, B05, B12]
must_days: 13
should: [B07, B06]
could: [B11, B14]
wont:
  - id: B08
    reason: OCR tốn 8 ngày công, cộng với nhóm phải có là 21 ngày, vượt năng lực 16 ngày của sprint; xem lại sau nghiệm thu khi biết chuyên viên hỏi văn bản scan nhiều tới đâu.
  - id: B09
    reason: Pilot chỉ có 20 chuyên viên ở hội sở, không ai ở chi nhánh nước ngoài; 3 ngày công này không đổi được số liệu nghiệm thu nào.
  - id: B10
    reason: Tích hợp Teams tốn 5 ngày công và cần Khối Công nghệ mở ứng dụng Teams nội bộ, một quy trình duyệt riêng chưa bắt đầu.
  - id: B13
    reason: Email tóm tắt hằng tuần là tính năng mới chưa ai trong pilot yêu cầu; 3 ngày công dành cho dự phòng có ích hơn.
---

# Phạm vi Sprint pilot 1: hỏi đáp quy chế cho Khối Pháp chế

Tài liệu này chia 14 hạng mục của backlog thành bốn nhóm phải có, nên có, có thể có và không làm, để thống nhất với chị Trần Thu Hà trước khi sprint bắt đầu ngày 04/01/2027.

## Phải có

Con số chính: sáu việc bắt buộc cần 13 ngày công, trong khi sprint chứa được 16 ngày công.

Vì sao SSO bắt buộc: Ban An toàn thông tin có quy định cấm nạp tài liệu thật vào hệ thống chưa có SSO, nên đăng nhập bằng tài khoản AD đứng đầu danh sách.

Thứ tự phụ thuộc: việc nạp 1.200 văn bản có lớp chữ phải xong trước bộ 40 câu hỏi nghiệm thu, vì bộ câu hỏi chạy trên chính các văn bản đó.

Phân quyền văn bản mật cũng phải xong trước buổi hướng dẫn 20 chuyên viên, vì ông Quân yêu cầu văn bản mật chỉ người của Ban Pháp chế đọc được.

## Dự phòng và nên có

Phần dự phòng 3 ngày công được giữ cho hai việc: chờ Khối Công nghệ mở kết nối từ máy chủ pilot tới AD và sửa lỗi trích dẫn sau lần chạy eval đầu tiên.

Không dùng hết dự phòng thì nhóm làm backup hằng đêm kèm một lần diễn tập restore (1 ngày công), rồi tới dashboard cho Khối Công nghệ (2 ngày công).

Xuất câu trả lời ra Word và giao diện nền tối là hai việc có thể có, chỉ làm khi cả nhóm nên có đã xong.

## Không làm trong sprint này

OCR bị loại vì tốn: riêng OCR cho 400 văn bản scan cần 8 ngày công, thêm vào nhóm phải có là 21 ngày, vượt 16 ngày của sprint.

Khi nào bàn lại OCR: tại buổi nghiệm thu ngày 29/01/2027, khi số liệu cho biết chuyên viên hỏi văn bản scan nhiều tới đâu.

Hỏi đáp trong Teams tốn 5 ngày công và cần Khối Công nghệ duyệt một ứng dụng Teams nội bộ, quy trình đó chưa bắt đầu.

Giao diện tiếng Anh và email tóm tắt hằng tuần không phục vụ người dùng nào trong pilot, nên không làm.

## Cần chị duyệt

Người duyệt: chị Trần Thu Hà, Giám đốc Khối Pháp chế, hạn duyệt 17 giờ ngày 30/12/2026.

Quá hạn đó mà chưa có ý kiến, nhóm bắt đầu sprint ngày 04/01/2027 với đúng sáu hạng mục phải có ở trên.
