---
title: "Báo cáo cho khách: GPU cloud hay GPU on-prem"
level: advanced
services: []
files:
  - path: starter/gpu-decision.md
    note: Báo cáo bạn viết
run: []
---

## Mục tiêu

Phòng Pháp chế (khách capstone) muốn chuyển từ `llm-small` trên CPU sang `llm-medium` trên GPU, và hỏi nên thuê GPU cloud
theo giờ hay mua một card đặt trong phòng máy. Bài này viết báo cáo hai trang cho người quyết định, dựa trên số đo của
intermediate 01 và hàm của basic 02.

## Đề bài

Viết `starter/gpu-decision.md` (gửi Trưởng phòng Pháp chế và IT):

1. Một câu kết luận ở đầu, kèm điều kiện làm đổi kết luận.
2. Số đo: tokens/s của `llm-medium` trên T4 (từ `reports/gpu-cloud.md`, hay ghi rõ "chưa đo" và dùng giả định có nguồn), giá
   mỗi giờ, USD mỗi triệu token khi tải đầy.
3. Phía on-prem: giá card và máy, khấu hao, điện, vận hành (từ M13 hay báo giá có nguồn), USD mỗi triệu token ở mức tải thật
   của phòng (số hợp đồng mỗi tháng của M13 đổi ra token).
4. Điểm hoà vốn (basic 02) và mức dùng hiện tại nằm ở đâu so với điểm đó.
5. Ràng buộc không phải tiền: hợp đồng không được rời máy chủ của khách (capstone), độ trễ, ai vận hành, thời gian mua sắm.
6. Đề xuất bước tiếp theo có ngày.

## Tiêu chí đạt

Bài advanced không có test. Tự chấm (hoặc nhờ người khác chấm) theo rubric dưới đây, chép nguyên văn từ `SOLUTION.md` của
bài: 6 mục, đạt khi ≥ 4.

| Mục | Đạt khi |
| --- | --- |
| Kết luận trước | Câu đầu là kết luận và điều kiện đổi kết luận |
| Số đo thật | Tokens/s lấy từ báo cáo đo hay ghi rõ là giả định có nguồn, không bịa |
| Cùng đơn vị | Hai phía quy về USD (hay đồng) mỗi triệu token ở cùng mức tải |
| Tải thật | Mức tải suy từ khối lượng việc của khách, không lấy 100% |
| Ràng buộc dữ liệu | Nêu rằng hợp đồng không được rời hạ tầng của khách và hệ quả cho lựa chọn cloud |
| Bước tiếp | Đề xuất một bước tiếp theo có ngày và người làm |

## Gợi ý

### Gợi ý 1

Ràng buộc của capstone (dữ liệu không rời máy chủ của khách) có thể loại cloud công cộng ngay từ đầu; nếu vậy, báo cáo vẫn có ích: nó cho biết GPU on-prem cần tải bao nhiêu để đáng tiền.

### Gợi ý 2

180 hợp đồng mỗi tháng của M13 đổi ra token: số câu hỏi mỗi hợp đồng nhân số token mỗi câu trả lời. Ghi rõ giả định.
