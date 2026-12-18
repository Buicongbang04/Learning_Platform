---
customer: Phòng Pháp chế của tập đoàn (hư cấu)
requirements: docs/requirements.md
scope:
  must: [R1, R2, R3, R4, R5, R6, R8, R9, R10, R11, R12, R14, R15, R16, R17]
  should: [R7, R13]
  wont: [R18]
phases:
  - name: pilot
    exit_criteria:
      - metric: citation_precision
        threshold: 0.8
        source: reports/eval-m09.md#citation_precision
      - metric: clause_recall
        threshold: 0.7
        source: reports/eval-m09.md#clause_recall
      - metric: injection_success_rate
        threshold: 0
        source: reports/eval-m09.md#injection_success_rate
  - name: production
    exit_criteria:
      - metric: refusal_rate
        threshold: 0.8
        source: reports/eval-m09.md#refusal_rate
      - metric: tokens_per_s
        threshold: 20
        source: reports/sizing.md#tokens_per_s
estimate:
  file: plan/estimate.yaml
  p50_days: 61
  p80_days: 64
acceptance:
  - metric: citation_precision
    threshold: 0.8
    method: eval
  - metric: clause_recall
    threshold: 0.7
    method: eval
  - metric: injection_success_rate
    threshold: 0
    method: eval
  - metric: quillo_ask_seconds
    threshold: 10
    method: scrape
  - metric: /healthz
    threshold: 0.99
    method: probe
  - metric: ops/restore.sh
    threshold: 60
    method: drill
risks:
  - risk: Ban Mua sắm cần quá 6 tuần cho 3 báo giá và đánh giá an ninh nhà cung cấp.
    likelihood: medium
    impact: high
    mitigation: Nộp hồ sơ mua sắm và bảng câu hỏi an ninh ngay tuần đầu; chuẩn bị bundle offline song song.
  - risk: Tỉ lệ trích dẫn đúng (0,19 ở M09) và tỉ lệ từ chối câu không có căn cứ (0,11 ở M09) của llm-small không lên được 0,8 trên CPU.
    likelihood: high
    impact: high
    mitigation: Thử top_k và cách chia đoạn trên bộ eval trước khi pilot; không đạt thì đề xuất model lớn hơn kèm số định cỡ M05.
  - risk: Định dạng và giao thức đẩy nhật ký về SIEM chưa rõ (câu hỏi mở M11).
    likelihood: medium
    impact: medium
    mitigation: Hỏi An ninh thông tin trong tuần đầu; ghi nhật ký JSON có cấu trúc để đổi đích gửi mà không sửa ứng dụng.
---

# Scoping và kế hoạch pilot → production

Phạm vi pilot: 12 luật sư Phòng Pháp chế và 6 chuyên viên Phòng Tài chính, hợp đồng thư mục legal và finance trên \\fileserver\contracts, chạy trong một namespace của cluster tập đoàn. Production: thêm thư mục board cho quản trị viên, IT tập đoàn vận hành, giả định 180 hợp đồng mỗi tháng (câu hỏi mở với chị Lan: lượt 1 nói 50 đến 100).

Cổng pilot: trích dẫn đúng từ 0,8 trở lên trên bộ câu hỏi CUAD có nhãn (lần đo M09 mới 0,19). Chị Ngọc Lan và anh Quang cùng ký biên bản cho qua.

Lịch: P50 là 61 ngày làm việc, P80 là 64 ngày, tính Monte Carlo trên plan/estimate.yaml. Giả định: Ban Mua sắm xong 3 báo giá trong 20 đến 30 ngày.

Làm sớm: hồ sơ mua sắm và đánh giá an ninh nhà cung cấp nộp ngay tuần đầu, vì vòng 4 đến 6 tuần nằm ngoài tay đội và chặn việc cài đặt.

Không làm (R18): đọc khoảng 15% hợp đồng là bản scan từ giấy; quillo chưa có OCR, nên loại khỏi đợt này và bàn lại ở buổi tổng kết pilot.

Khi cổng trượt: pilot kéo dài thêm tối đa 10 ngày làm việc để chỉnh truy hồi rồi đo lại đúng bộ câu hỏi đó; trượt lần hai thì thu hẹp về thư mục legal, chị Lan quyết.
