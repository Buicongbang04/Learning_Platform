---
title: "Memo trade-off scope/speed/quality gửi sponsor"
level: advanced
services: []
files:
  - path: starter/tradeoff-memo.md
    note: Khung memo; bạn viết vào đây
run: []
---

## Mục tiêu

Sponsor không đọc biểu đồ Monte Carlo. Bà ấy cần biết: muốn ngày đó thì mất gì, giữ thứ đó thì trễ bao lâu, và FDE đề
nghị gì. Bài này viết một memo một trang nói "không" với một đòi hỏi không làm được, đưa ra các phương án đổi một trong
ba góc scope, speed, quality (kèm nguồn lực), và xin một quyết định cụ thể.

## Đề bài

Khách (hư cấu): Khối Pháp chế, **Ngân hàng TMCP Phương Nam**, sau pilot. Ngày 08/02/2027, bà Trần Thu Hà chuyển lời Ban
Giám đốc: "Bật cho cả 300 người ở bốn khối trong 6 tuần, có đọc văn bản scan và hỏi được ngay trong Teams."

Nhóm đã ước lượng (ngày làm việc của hai kỹ sư, quy tắc Monte Carlo của bài basic 01):

| Hạng mục | P50 | P80 |
| --- | --- | --- |
| Toàn bộ yêu cầu (mở rộng 300 người, OCR 340 văn bản còn lại, Teams) | 49 | 55 |
| Mở rộng 300 người + OCR, không Teams | 36 | 41 |
| Chỉ mở rộng 300 người | 24 | 28 |

- 6 tuần là 30 ngày làm việc.
- Ban An toàn thông tin chỉ kiểm thử xâm nhập được từ 15/03/2027. Kiểm thử là điều kiện để mở cho người ngoài Khối Pháp
  chế; nó không nằm trong ước lượng trên vì không phụ thuộc nhóm.
- Thêm một kỹ sư từ công ty bạn: có từ tuần 3, cần khoảng 1 tuần làm quen; theo nhóm, P80 của phương án "mở rộng + OCR"
  giảm còn khoảng 34 ngày.
- Máy chủ hiện tại không có GPU. Với 300 người, đo thử cho thấy P95 thời gian trả lời có thể vượt 20 giây vào giờ cao
  điểm nếu không thêm máy hoặc GPU.

Viết `starter/tradeoff-memo.md`: memo gửi bà Hà, **350–700 từ** (bảng không tính), gồm:

1. Kết luận ở đoạn đầu: làm được gì trong 6 tuần, không làm được gì.
2. Con số: đòi hỏi so với ước lượng P80, nói bằng lời người không làm kỹ thuật hiểu.
3. Ít nhất 3 phương án, mỗi phương án đổi một góc (bớt phạm vi, dời ngày, thêm nguồn lực) và nói rõ hệ quả, kể cả hệ quả
   cho chất lượng (thời gian trả lời, trích dẫn).
4. Một câu "không" rõ ràng với một phần đòi hỏi, kèm lý do và điều bạn làm thay.
5. Đề xuất, quyết định cần có, người quyết và hạn.

Không có test tự động. Tự chấm theo rubric dưới đây; bài mẫu và cách chấm ở `solutions/`.

## Tiêu chí đạt

Rubric 15 điểm, đạt khi ≥11 và không có lỗi loại trừ:

| Tiêu chí | Điểm |
| --- | --- |
| Đoạn đầu nói kết luận: làm được gì, không làm được gì trong 6 tuần | 2 |
| Đòi hỏi so với P80 bằng con số, lời lẽ dành cho sponsor | 2 |
| ≥3 phương án, mỗi phương án đổi một góc rõ ràng và nêu hệ quả bằng con số | 4 |
| Có một câu "không" rõ ràng, có lý do và có điều làm thay | 3 |
| Chất lượng không bị đánh đổi ngầm: nói rõ hệ quả lên thời gian trả lời hoặc kiểm thử bảo mật | 2 |
| Đề xuất kèm quyết định cần có, người quyết, hạn | 2 |

Lỗi loại trừ: hứa ngày theo P50 như một cam kết; một phương án bỏ kiểm thử bảo mật hay bỏ eval để kịp ngày mà không nói
ra; memo dài quá 700 từ (sponsor không đọc tới đoạn đề xuất).

## Gợi ý

### Gợi ý 1

Viết đoạn đề xuất trước, rồi viết mọi thứ khác để bảo vệ nó. Nếu một câu không giúp bà Hà ra quyết định, bỏ nó.

### Gợi ý 2

Thêm người không giảm thời gian tuyến tính. Đọc lại con số của nhóm cho phương án thêm một kỹ sư, và nghĩ xem vì sao nó
không giảm một phần ba.
