---
title: "Data residency đa vùng cho một tập đoàn"
level: advanced
services: []
files:
  - path: starter/residency-design.md
    note: Khung design doc; bạn viết vào đây
run: []
---

## Mục tiêu

Một tập đoàn bảo hiểm (hư cấu) có công ty con ở Việt Nam, Singapore và Đức. Dữ liệu hợp đồng và hồ sơ khách hàng của mỗi nước
phải nằm ở nước đó (hoặc vùng được phép); ban điều hành muốn một trợ lý chung và báo cáo tổng hợp toàn tập đoàn. Bài này
thiết kế hệ thống đáp ứng quy định lưu trữ theo vùng mà vẫn có chức năng toàn cục.

## Đề bài

Viết `starter/residency-design.md`:

1. Bản đồ dữ liệu: tài liệu, embedding, log câu hỏi, metric, danh tính người dùng, model: loại nào bị ràng buộc vùng, loại
   nào không, và **vì sao embedding cũng là dữ liệu cá nhân**.
2. Kiến trúc mỗi vùng một "cell" độc lập, và những gì (nếu có) dùng chung.
3. Người dùng đi công tác sang nước khác hỏi trợ lý: yêu cầu đi đâu, dữ liệu nào được trả.
4. Báo cáo toàn tập đoàn: chỉ số tổng hợp nào được chuyển qua biên giới, ở mức tổng hợp nào.
5. Sao lưu và khôi phục khi một vùng mất: backup ở đâu mà vẫn đúng quy định.
6. Bằng chứng cho kiểm toán viên mỗi nước.

## Tiêu chí đạt

Bài advanced không có test. Tự chấm theo rubric trong `SOLUTION.md` của bài (6 mục, đạt khi ≥ 4): bản đồ dữ liệu đủ và đúng
(kể cả embedding và log); cell theo vùng không phụ thuộc chéo khi phục vụ; định tuyến theo vùng của **dữ liệu**, không theo
vị trí người dùng; chỉ dữ liệu tổng hợp đi qua biên giới; backup trong vùng hay vùng được phép; có bằng chứng kiểm toán cụ
thể.

## Gợi ý

### Gợi ý 1

Embedding của một hợp đồng cho phép khôi phục một phần nội dung, và câu hỏi người dùng thường chứa tên khách hàng. Cả hai
theo quy định của tài liệu gốc.

### Gợi ý 2

"Toàn cục" thường chỉ cần một danh mục nhỏ (tenant nào ở vùng nào) và các chỉ số đã tổng hợp.
