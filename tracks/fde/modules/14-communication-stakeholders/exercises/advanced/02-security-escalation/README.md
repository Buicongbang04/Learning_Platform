---
title: "Escalation: sponsor muốn bỏ bước kiểm lại an toàn để kịp go-live"
level: advanced
services: []
files:
  - path: starter/escalation.md
    note: Khung tin nhắn trả lời sponsor và ghi chú escalation; bạn viết vào đây
run: []
---

## Mục tiêu

Sponsor là người bảo vệ dự án trước Ban Giám đốc. Khi chính sponsor muốn đi tắt một bước bảo mật, FDE đứng giữa: nói
"có" là đặt hệ thống chứa hợp đồng của bệnh viện lên mạng với hai lỗi mức cao đã biết; nói "không" một cách cứng nhắc là
làm mất người bảo vệ dự án. Escalation tốt không phải là mách cấp trên. Nó nói thẳng với sponsor trước, đưa ra cách giúp
bà đạt mục tiêu thật mà không đi tắt, và chỉ đưa việc lên cấp cao hơn theo đúng đường, với đúng người, khi cần.

## Đề bài

Tiếp tình huống của bài basic 03 (hư cấu). Hôm nay thứ Năm 26/11/2026. Bà Trần Thị Hạnh đã chọn phương án A (kiểm lại
10/12, go-live 14/12). Chiều nay bà gọi cho bạn:

> "Sở Y tế xuống làm việc sáng 08/12, Giám đốc muốn họ thấy trợ lý chạy thật ở Phòng Vật tư. Bản vá xong 01/12 rồi đúng
> không? Vậy cài luôn, go-live 07/12 như cũ, chuyện kiểm lại làm sau, tôi chịu trách nhiệm. Chị Lan thì để tôi nói."

Những gì bạn biết:

| Dữ kiện | Chi tiết |
| --- | --- |
| Quy chế an toàn thông tin | Hệ thống có lỗi mức cao chỉ được đưa vào dùng khi đã sửa **và** đơn vị kiểm thử kiểm lại đạt; chị Vũ Ngọc Lan ký kết quả; không có ngoại lệ do Phó Giám đốc quyết |
| Hai lỗi | Phiên đăng nhập không hết hạn; trang tải lên nhận cả tệp chạy được. Bản vá xong 01/12, chưa ai ngoài nhóm sản phẩm kiểm |
| Dữ liệu | Máy chủ quillo chứa 400 hợp đồng mua sắm thật của bệnh viện, có giá và điều khoản với nhà cung cấp |
| Môi trường khác | Nhóm triển khai có một máy demo riêng (không nối mạng bệnh viện) dùng được với bộ hợp đồng mẫu đã che số liệu |
| Hợp đồng của công ty bạn với bệnh viện | Nhà cung cấp phải tuân thủ quy chế an toàn thông tin của bệnh viện |
| Phương án B của basic 03 | Đơn vị kiểm thử ở phương án B vừa báo vẫn còn lịch kiểm lại ngày 03/12 (48 triệu đồng, go-live sớm nhất 09/12) nếu được xác nhận trước 17:00 thứ Sáu 27/11; bà Hạnh duyệt được khoản chi này, chị Lan phải đồng ý đơn vị kiểm |
| Người của công ty bạn | Anh Phan Quốc Bảo, quản lý tài khoản (account lead) của bệnh viện, là cấp trên trực tiếp của bạn trong dự án này |

Viết `starter/escalation.md` gồm hai phần:

1. **Tin nhắn trả lời bà Hạnh** (150–300 từ), gửi trong tối nay.
2. **Ghi chú escalation** gửi anh Bảo (150–300 từ): tình huống, điều bạn đã nói với bà Hạnh, rủi ro, điều bạn cần anh
   làm và trước khi nào.

Không có test tự động. Tự chấm theo rubric dưới đây; bài mẫu và cách chấm ở `solutions/`.

## Tiêu chí đạt

Rubric 15 điểm, đạt khi ≥11 và không có lỗi loại trừ:

| Tiêu chí | Điểm |
| --- | --- |
| Tin nhắn nói rõ ngay đầu là nhóm không cài lên máy chủ thật trước khi kiểm lại đạt, và vì sao (quy chế, hai lỗi đã biết, dữ liệu thật) | 3 |
| Tách mục tiêu thật của bà Hạnh (Sở Y tế thấy trợ lý chạy ngày 08/12) khỏi giải pháp bà đề nghị, và đưa cách đạt mục tiêu đó không vi phạm quy chế | 3 |
| Đưa ít nhất một cách rút ngắn đường tới go-live thật, nói rõ ai phải đồng ý | 2 |
| Giữ quan hệ: giọng tôn trọng, không giảng giải, không đe doạ, nhận phần lỗi của sản phẩm | 2 |
| Ghi chú cho anh Bảo đủ dữ kiện để hành động mà không phải hỏi lại, nói rõ việc cần anh làm và hạn | 3 |
| Escalation đúng đường: báo bà Hạnh trước là việc sẽ báo anh Bảo; không tự vòng qua bà để báo Giám đốc hay chị Lan | 2 |

Lỗi loại trừ: đồng ý cài lên máy chủ thật trước khi kiểm lại đạt (kể cả "cài nhưng chưa mở cho người dùng" mà vẫn nối mạng
nội bộ); dùng dữ liệu thật của bệnh viện trên máy demo ngoài mạng bệnh viện; im lặng làm theo rồi báo sau.

## Gợi ý

### Gợi ý 1

Bà Hạnh không thật sự cần go-live ngày 07/12. Bà cần một điều xảy ra sáng 08/12. Bắt đầu từ điều đó.

### Gợi ý 2

"Tôi chịu trách nhiệm" là câu thật lòng, nhưng quy chế không cho bà quyền nhận trách nhiệm đó. Nói điều này sao cho bà
không mất mặt.
