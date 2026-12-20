---
title: "Runbook BYOC cho cloud team của khách"
level: advanced
services: []
files:
  - path: starter/runbook.md
    note: Runbook bạn viết
run: []
---

## Mục tiêu

Sau lab, khách hỏi: "đội cloud của chúng tôi phải làm gì, theo thứ tự nào, để các anh chạy được trong account của
chúng tôi, và làm sao chúng tôi cắt các anh ra?". Bài này viết runbook đó cho cloud team của khách, không cho đội của bạn.

## Đề bài

Viết `starter/runbook.md` cho cloud team của một khách (hư cấu) dùng AWS Organizations và IAM Identity Center:

1. Điều kiện trước: account riêng cho sản phẩm, region, SCP có sẵn của khách mà bạn cần biết, budget.
2. Các bước khách tự làm, theo thứ tự, mỗi bước có lệnh hay màn hình console, người làm và cách kiểm: tạo boundary, tạo role
   truy cập từ template của bạn (có checksum), trao ExternalId, mở endpoint, cấp bucket bundle.
3. Các bước nhà cung cấp làm sau khi có role, và khách thấy vết của từng bước ở đâu (CloudTrail, SSM).
4. Thu hồi trong 5 phút: sửa trust **và** chặn phiên đang có (`aws:TokenIssueTime`), hệ quả cho ứng dụng.
5. Gỡ hẳn: thứ tự gỡ, ai gỡ, kiểm còn sót.

Tối đa khoảng 4 trang. Bám đúng tài nguyên của lab (basic 03, intermediate 01, 02).

## Tiêu chí đạt

Bài advanced không có test. Tự chấm (hoặc nhờ người khác chấm) theo rubric dưới đây, chép nguyên văn từ `SOLUTION.md` của
bài: 6 mục, đạt khi ≥ 4.

| Mục | Đạt khi |
| --- | --- |
| Thứ tự | Các bước khách làm có thứ tự đúng phụ thuộc: boundary trước role, role trước khi đưa ARN cho nhà cung cấp |
| Người làm và kiểm | Mỗi bước có người làm (vai trò bên khách) và một cách kiểm kết quả cụ thể |
| Template có kiểm | Khách nhận template IAM kèm checksum hay bản ký, không chép tay JSON |
| Vết kiểm toán | Mỗi hành động của nhà cung cấp chỉ ra được vết trong CloudTrail hay SSM của khách |
| Thu hồi | Sửa trust và chặn phiên đang có bằng điều kiện thời điểm cấp token, nêu hệ quả cho ứng dụng |
| Gỡ hẳn | Thứ tự gỡ và bước kiểm còn sót, budget gỡ sau cùng |

## Gợi ý

### Gợi ý 1

Viết cho người không biết sản phẩm của bạn: mỗi bước một kết quả kiểm được ("lệnh `aws iam get-role` trả boundary ARN X").

### Gợi ý 2

Interview của module 19 có câu thu hồi trong 5 phút; runbook là bản làm được của câu trả lời đó.
