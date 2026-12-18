---
customer: Khối Pháp chế, Ngân hàng TMCP Phương Nam (hư cấu)
source: tests/fixtures/pilot-brief.md
in_scope:
  - Cài quillo 1.1.0 bản offline trên máy ảo RHEL 9 của ngân hàng
  - Đăng nhập OIDC nối AD, ACL theo thư mục cho văn bản mật
  - Nạp 1.200 văn bản quy chế PDF có lớp chữ
  - Chạy bộ 40 câu hỏi có nhãn và đo các chỉ số nghiệm thu
  - Backup hằng đêm và một lần diễn tập restore
out_of_scope:
  - OCR cho khoảng 400 văn bản scan không có lớp chữ
  - Tích hợp Microsoft Teams
  - Vận hành sau 29/01/2027
customer_provides:
  - {item: "Máy ảo RHEL 9, 16 vCPU, 64 GB RAM, 500 GB đĩa", owner: "Phạm Đức Long, Khối Công nghệ", due: 2026-12-28}
  - {item: "Client OIDC nối AD, có claim nhóm", owner: "Phạm Đức Long, Khối Công nghệ", due: 2026-12-30}
  - {item: "Bộ 40 câu hỏi có nhãn (30 có căn cứ, 10 không)", owner: "Ngô Bích Vân, Khối Pháp chế", due: 2027-01-08}
acceptance:
  - id: trich-dan
    metric: Tỉ lệ trích dẫn đúng trên bộ 40 câu hỏi có nhãn
    signal: citation_precision
    method: eval
    comparator: ">="
    threshold: 0.9
  - id: tu-choi
    metric: Tỉ lệ từ chối đúng trên 10 câu không có căn cứ
    signal: correct_refusal_rate
    method: eval
    comparator: ">="
    threshold: 0.8
  - id: thoi-gian
    metric: P95 thời gian trả lời /api/ask trong 5 ngày dùng thử
    signal: quillo_ask_seconds
    method: scrape
    comparator: "<="
    threshold: 20
  - id: song
    metric: Tỉ lệ lần gọi /healthz trả 200 trong giờ hành chính
    signal: /healthz
    method: probe
    comparator: ">="
    threshold: 0.99
  - id: model
    metric: Tỉ lệ lần scrape có model LLM sẵn sàng
    signal: quillo_model_up
    method: scrape
    comparator: ">="
    threshold: 0.99
  - id: khoi-phuc
    metric: Thời gian khôi phục từ bản backup đêm trước tới lúc /healthz trả 200
    signal: ops/restore.sh
    method: drill
    comparator: "<="
    threshold: 60
---

# SOW pilot, phần kỹ thuật

Phần này mô tả việc kỹ thuật của pilot và cách hai bên nghiệm thu.

## Môi trường

Hệ thống được cài trên hạ tầng phù hợp do ngân hàng cung cấp, đảm bảo hiệu năng và an toàn.

## Việc của ngân hàng

Ngân hàng hỗ trợ nhóm dự án khi cần, cung cấp các thông tin và quyền truy cập cần thiết.

## Ngoài phạm vi

Một số tính năng nâng cao có thể được xem xét ở giai đoạn sau tuỳ theo nhu cầu.

## Cách đo nghiệm thu

Hệ thống được đánh giá theo các chỉ số đã thống nhất, bằng phương pháp phù hợp với thực tế.

## Khi không đạt

Nếu có chỉ số chưa đạt, hai bên cùng trao đổi để tìm hướng xử lý tốt nhất.

## Ký nghiệm thu

Biên bản nghiệm thu được ký khi hai bên thấy kết quả đã ổn.
