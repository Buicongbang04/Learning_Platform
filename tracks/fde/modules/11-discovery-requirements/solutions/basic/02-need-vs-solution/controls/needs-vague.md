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

Bản đối chứng: cùng frontmatter với bài mẫu, phần thân chỉ chép lại giải pháp của khách.

## Chatbot Zalo

Khách cần chatbot Zalo. Chúng tôi làm chatbot Zalo cho khách.

## Dashboard Power BI

Khách cần dashboard để theo dõi công việc tốt hơn.

## AI đọc hoá đơn

Khách cần AI đọc hoá đơn để giảm công sức.

## Tự động duyệt

Khách muốn tự động duyệt hồ sơ nhỏ cho nhanh. Cần trao đổi thêm.
