---
title: "Kế hoạch pilot → production có tiêu chí thoát từng giai đoạn"
level: advanced
services: []
files:
  - path: starter/rollout-plan.md
    note: Khung kế hoạch; bạn viết vào đây
run: []
---

## Mục tiêu

Pilot đạt nghiệm thu là lúc nguy hiểm nhất của dự án: sponsor muốn "bật cho cả khối ngay tuần sau", còn mọi điều pilot
chưa thử (300 người thay vì 20, văn bản scan, đội IT của khách tự vận hành, kiểm tra bảo mật trước production) đang chờ
phía trước. Bài này viết kế hoạch đi từ pilot tới production thành các giai đoạn, mỗi giai đoạn có **tiêu chí thoát** đo
được, người quyết, và đường lui khi tiêu chí trượt.

## Đề bài

Khách (hư cấu): Khối Pháp chế, **Ngân hàng TMCP Phương Nam**, tiếp nối các bài basic 03, intermediate 01 và 02. Những
gì đã biết sau pilot:

- Pilot 20 chuyên viên, 1.200 văn bản có lớp chữ, đạt nghiệm thu ngày 29/01/2027: trích dẫn đúng 0,92, từ chối đúng 0,85,
  P95 thời gian trả lời 14 giây, khôi phục từ backup 38 phút. OCR 60 văn bản hỏi nhiều nhất đã làm trong pilot.
- Mục tiêu của sponsor (bà Trần Thu Hà): 300 người dùng ở Khối Pháp chế và 3 khối nghiệp vụ, đủ 1.600 văn bản kể cả
  khoảng 340 bản scan còn lại, trước cuối quý 2/2027.
- Máy chủ pilot: 16 vCPU, 64 GB RAM, không GPU. Đo ở pilot: 5 người hỏi cùng lúc thì P95 là 14 giây; chưa ai đo 30 người.
- Ban An toàn thông tin (ông Lê Minh Quân) yêu cầu kiểm thử xâm nhập và rà soát phân quyền trước khi hệ thống nhận người
  dùng ngoài Khối Pháp chế. Lịch kiểm thử của Ban kín tới giữa tháng 3/2027.
- Khối Công nghệ (anh Phạm Đức Long) sẽ vận hành sau bàn giao; mua GPU cần quy trình mua sắm 8–10 tuần.
- Đội của bạn: hai kỹ sư tới hết quý 2/2027.

Viết `starter/rollout-plan.md` (~700–1.400 từ, bảng không tính), gồm:

1. **Các giai đoạn** (ít nhất 3, kể cả pilot đã xong): phạm vi mỗi giai đoạn (người dùng, văn bản, hạ tầng), thời lượng.
2. **Tiêu chí thoát** của mỗi giai đoạn còn lại: chỉ số, ngưỡng số, nguồn đo có thật (tín hiệu quillo, eval, diễn tập).
3. **Cổng quyết định:** ai quyết qua cổng, dựa trên tài liệu nào; tiêu chí trượt thì làm gì (kéo dài, lùi lại, đổi phạm
   vi).
4. **Thứ tự theo rủi ro:** việc nào rủi ro nhất làm sớm nhất và vì sao (năng lực máy với nhiều người, kiểm thử bảo mật,
   OCR, mua GPU…).
5. **Sẵn sàng vận hành:** backup và diễn tập khôi phục, giám sát, ai trực, bàn giao cho Khối Công nghệ.
6. **Lịch dạng khoảng:** P50 và P80 cho từng giai đoạn (theo quy tắc của bài basic 01 hay ước lượng có giải thích), giả
   định chính.
7. **Rủi ro** và phương án.

Không có test tự động. Tự chấm theo rubric dưới đây; bài mẫu và cách chấm ở `solutions/`.

## Tiêu chí đạt

Rubric 20 điểm, đạt khi ≥15 và không có lỗi loại trừ:

| Tiêu chí | Điểm |
| --- | --- |
| ≥3 giai đoạn, mỗi giai đoạn có phạm vi rõ (số người dùng, văn bản, hạ tầng) và thời lượng | 3 |
| Mỗi giai đoạn còn lại có tiêu chí thoát gồm chỉ số, ngưỡng số và nguồn đo có thật | 5 |
| Cổng quyết định: người quyết, tài liệu căn cứ, việc làm khi tiêu chí trượt | 3 |
| Việc rủi ro cao làm sớm, có lý do (bảo mật, năng lực máy, mua sắm có thời gian chờ dài) | 3 |
| Sẵn sàng vận hành: diễn tập khôi phục, giám sát, người trực, bàn giao có tiêu chí | 3 |
| Lịch dạng khoảng (P50/P80) kèm giả định, không hứa một ngày đơn | 2 |
| Rủi ro có dấu hiệu nhận biết và phương án | 1 |

Lỗi loại trừ: một tiêu chí thoát không đo được ("người dùng hài lòng", "hệ thống ổn định"); mở cho người ngoài Khối Pháp
chế trước khi Ban An toàn thông tin kiểm thử xong; cam kết một ngày duy nhất cho production mà không có khoảng.

## Gợi ý

### Gợi ý 1

Viết danh sách "điều pilot chưa chứng minh" trước. Mỗi giai đoạn sau pilot nên chứng minh đúng một vài điều trong danh
sách đó, và tiêu chí thoát là bằng chứng của chúng.

### Gợi ý 2

Việc có thời gian chờ dài nằm ngoài tay bạn (lịch kiểm thử của Ban An toàn thông tin, mua GPU) phải được khởi động ngay
cả khi chưa chắc cần tới. Tính xem nếu chờ tới lúc chắc mới bắt đầu thì production lùi bao lâu.
