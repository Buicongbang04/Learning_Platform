---
customer: Phòng Bồi thường, Tổng công ty Bảo hiểm Hướng Dương (hư cấu)
source: tests/fixtures/statements.md
labels:
  C01: solution
  C02: need
  C03: constraint
  C04: solution
  C05: need
  C06: solution
  C07: constraint
  C08: need
  C09: constraint
  C10: solution
  C11: need
  C12: constraint
rewrites:
  - id: C01
    need: Khách hàng biết hồ sơ bồi thường của mình đang ở bước nào mà không phải gọi tổng đài (gần một nửa trong 3.000 cuộc gọi mỗi tuần là để hỏi việc này).
  - id: C04
    need: Trưởng phòng thấy sớm những hồ sơ có nguy cơ quá hạn 15 ngày và nhóm nào đang quá tải, để điều người kịp thời.
  - id: C06
    need: Thẩm định viên không phải gõ lại thông tin hoá đơn viện phí (hiện mất 25 phút mỗi hồ sơ), và việc nhập liệu không bị gián đoạn khi hợp đồng gia công hết hạn cuối tháng 6.
  - id: C10
    need: Hồ sơ giá trị nhỏ, đủ giấy tờ, được trả lời khách nhanh hơn nhiều so với hạn 15 ngày, mà quyết định từ chối vẫn có thẩm định viên ký.
---
# Nhu cầu phía sau các giải pháp khách đề xuất

Bốn câu trong buổi khảo sát là giải pháp khách tự nghĩ ra. Tài liệu này ghi lại nhu cầu thật phía sau chúng để thống nhất với anh Khoa trước khi ước lượng.

## Chatbot Zalo để khách tra tình trạng hồ sơ

Người hưởng lợi là khách hàng, và kết quả họ cần là biết hồ sơ bồi thường đang ở bước nào mà không phải gọi tổng đài.

Chị Ngân cho biết gần một nửa trong khoảng 3.000 cuộc gọi mỗi tuần tới tổng đài chỉ để hỏi hồ sơ đến đâu.

Câu hỏi lại anh Khoa: "Vì sao anh muốn khách tra trên Zalo, và khách hiện hỏi qua kênh nào nhiều nhất?"

Một cách khác là gửi SMS mỗi khi hồ sơ đổi trạng thái; cách này rẻ hơn chatbot vì khách không phải hỏi và không cần trả lời câu hỏi tự do.

## Dashboard Power BI có 40 chỉ số

Trưởng phòng cần thấy sớm hồ sơ sắp quá hạn 15 ngày và nhóm nào đang quá tải, để điều người trước khi hồ sơ trễ hạn.

Làm đúng nguyên văn yêu cầu thì đội mất khoảng 6 tuần dựng 40 chỉ số cho một màn hình ít ai mở, trong khi chị Ngân chỉ thiếu danh sách hồ sơ sắp quá hạn mỗi sáng.

Đề xuất thay thế: một danh sách hồ sơ còn dưới 3 ngày tới hạn, gửi email cho từng trưởng nhóm lúc 8 giờ sáng; làm trong 2 ngày thay vì 6 tuần.

## AI đọc hoá đơn để thay hẳn đội nhập liệu

Thẩm định viên cần thôi gõ lại thông tin hoá đơn, việc hiện mất trung bình 25 phút mỗi hồ sơ.

Ràng buộc từ anh Phát là phần mềm phải chạy trên máy để bàn Windows 10 hiện có, vì vậy phần đọc hoá đơn phải đặt trên một máy chủ chung thay vì cài trên từng máy.

Chỉ số theo dõi là thời gian nhập một hồ sơ: hiện tại 25 phút, mục tiêu dưới 5 phút, bấm giờ trên cùng loại hoá đơn trước và sau pilot.

## Tự động duyệt hồ sơ dưới 5 triệu đồng

Khách có hồ sơ nhỏ và đủ giấy tờ cần nhận trả lời sớm hơn nhiều so với hạn 15 ngày.

Chị Uyên nhắc mọi quyết định từ chối phải có thẩm định viên ký và nêu lý do bằng văn bản, nên hệ thống chỉ đẩy hồ sơ nhỏ lên đầu hàng chờ và soạn sẵn, không tự quyết.
