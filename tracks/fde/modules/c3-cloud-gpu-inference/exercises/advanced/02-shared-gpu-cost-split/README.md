---
title: "Chia chi phí một GPU dùng chung giữa nhiều tenant"
level: advanced
services: []
files:
  - path: starter/cost-split.md
    note: Cách chia và bảng ví dụ bạn viết
run: []
---

## Mục tiêu

Năm công ty con (capstone M15) dùng chung một cụm GPU. Phòng Tài chính hỏi: mỗi công ty trả bao nhiêu? Chia đều thì công ty
dùng ít trả cho công ty dùng nhiều; chia theo token thì ai trả phần GPU rảnh lúc đêm? Bài này viết cách chia công bằng và giải
thích được.

## Đề bài

Viết `starter/cost-split.md`:

1. Đơn vị đo mức dùng: token sinh ra, GPU-giây, hay số yêu cầu; chọn một, nói vì sao, và cách đo (log của server LLM, mỗi yêu
   cầu mang ID tenant).
2. Chia phần cố định (máy, khấu hao, vận hành, phần GPU rảnh) và phần biến đổi (điện theo tải, giờ cloud bật thêm lúc cao điểm).
3. Phần dành riêng: tenant đòi dung lượng đảm bảo (ví dụ giờ cao điểm) trả cho phần đó dù không dùng.
4. Bảng ví dụ một tháng với năm tenant, số liệu giả định ghi rõ, tổng các phần bằng tổng chi phí.
5. Cách xử lý tranh chấp: tenant không đồng ý số đo thì đối chiếu thế nào.

## Tiêu chí đạt

Bài advanced không có test. Tự chấm (hoặc nhờ người khác chấm) theo rubric dưới đây, chép nguyên văn từ `SOLUTION.md` của
bài: 6 mục, đạt khi ≥ 4.

| Mục | Đạt khi |
| --- | --- |
| Đơn vị đo | Chọn một đơn vị đo mức dùng, nói vì sao và đo ở đâu |
| Cố định và biến đổi | Tách phần cố định khỏi phần biến đổi, có cách chia riêng cho mỗi phần |
| Phần rảnh | Nói rõ ai trả phần GPU rảnh |
| Dung lượng đảm bảo | Tenant đòi dung lượng đảm bảo trả cho phần đó |
| Bảng khớp tổng | Bảng ví dụ năm tenant có tổng bằng tổng chi phí |
| Đối chiếu | Có cách để tenant tự kiểm số đo của mình |

## Gợi ý

### Gợi ý 1

GPU-giây công bằng hơn token khi các tenant dùng model hay độ dài prompt khác nhau: đọc prompt dài tốn GPU mà không sinh token.

### Gợi ý 2

Module 18 mục 5 (GPU dùng chung, cô lập tenant) và bài intermediate 01 của module 18 có số đo tải theo tenant.
