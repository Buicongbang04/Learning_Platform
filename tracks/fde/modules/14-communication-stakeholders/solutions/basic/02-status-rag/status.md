---
project: Trợ lý tra cứu hợp đồng, Bệnh viện Đa khoa An Phước (hư cấu)
source: tests/fixtures/events.json
as_of: 2026-11-20
overall: red
schedule: {rag: red, drivers: [M3, B2]}
risk: {rag: amber, drivers: [R3]}
budget: {rag: amber, spent: 255000000, planned: 240000000}
---

# Báo cáo tình trạng tuần 47: trợ lý tra cứu hợp đồng

Gửi bà Trần Thị Hạnh, Phó Giám đốc. Ngày 20/11/2026.

Trạng thái: Đỏ. Mốc nạp 400 hợp đồng mẫu (hạn 11/11) đã trễ 9 ngày: một phần hợp đồng là bản scan, và từ 17/11 thư mục
hợp đồng trên file share chưa được cấp quyền đọc.

Đã xong: quillo chạy trên máy chủ bệnh viện từ 11/11; Phòng Vật tư được đào tạo ngày 16/11; Phòng Vật tư đã cử người kiểm
câu trả lời từ 19/11.

Đang mở: rủi ro bản scan do nhóm triển khai (anh Nam) xử lý, đặt hạn 27/11. Quyền đọc file share: đề nghị anh Huy, Phòng
CNTT, cấp trước 24/11.

Ngân sách: đã chi 255 triệu đồng, kế hoạch tới 15/11 là 240 triệu, vượt 15 triệu (6%).

Đề nghị bà: nhắc Phòng CNTT cấp quyền đọc thư mục hợp đồng trước thứ Ba 24/11. Quá ngày đó, đánh giá an toàn (27/11) và
go-live (07/12) phải lùi.

Tuần tới: 23/11 anh Nam nạp lô bản scan đầu tiên; 25/11 Phòng Vật tư kiểm 50 câu trả lời mẫu; 26/11 anh Huy và chị Lan
chốt lịch đánh giá an toàn.
