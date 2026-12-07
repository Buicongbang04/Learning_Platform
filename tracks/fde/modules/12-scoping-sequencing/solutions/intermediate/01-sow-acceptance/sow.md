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

# SOW pilot, phần kỹ thuật: hỏi đáp quy chế cho Khối Pháp chế

Phần này mô tả việc kỹ thuật của pilot từ 04/01/2027 tới 29/01/2027, việc mỗi bên làm, và cách hai bên nghiệm thu.

## Môi trường

Hạ tầng: một máy ảo RHEL 9 với 16 vCPU, 64 GB RAM, 500 GB đĩa; máy thiếu GPU nên model chạy trên CPU.

Máy chủ không ra internet, nên mọi image và model đi vào bằng bundle offline của quillo.

Mọi con số thời gian trả lời trong tài liệu này đo trên đúng máy đó.

Lưu trữ dữ liệu: tài liệu quy chế và chỉ mục chỉ nằm trên máy ảo trong trung tâm dữ liệu của ngân hàng, chỉ 20 chuyên viên pháp chế đăng nhập qua AD đọc được.

Văn bản mật nằm trong một thư mục riêng, ACL chỉ cho nhóm AD của Ban Pháp chế.

## Việc của ngân hàng

Anh Phạm Đức Long bàn giao máy ảo trước 28/12/2026 và tạo client OIDC có claim nhóm trước 30/12/2026.

Chị Ngô Bích Vân gửi bộ 40 câu hỏi có nhãn trước 08/01/2027; mỗi ngày trễ đẩy buổi đo nghiệm thu lùi một ngày.

## Ngoài phạm vi

OCR cho khoảng 400 văn bản scan nằm ngoài pilot, vì quillo 1.1.0 chỉ đọc PDF có lớp chữ và OCR tốn thêm 8 ngày công.

Tích hợp Teams nằm ngoài pilot vì cần một quy trình duyệt ứng dụng nội bộ chưa bắt đầu.

## Cách đo nghiệm thu

Cách đo trích dẫn: chạy bộ 40 câu hỏi của chị Vân qua quillo ba lần vào ngày 27/01/2027, tính citation_precision của từng lần và lấy lần thấp nhất.

Ba chỉ số còn lại: P95 thời gian trả lời lấy từ histogram quillo_ask_seconds trên /metrics, scrape mỗi 60 giây trong 5 ngày dùng thử cuối; độ sẵn sàng đo bằng một lần gọi /healthz mỗi phút từ 8 tới 17 giờ các ngày làm việc của tuần cuối; thời gian khôi phục đo bằng ops/restore.sh từ bản backup đêm trước lên máy ảo thứ hai, bấm giờ tới khi /healthz trả 200 và số tài liệu khớp.

## Khi không đạt

Chỉ số dưới ngưỡng: nhóm có 5 ngày làm việc để sửa, rồi đo lại đúng chỉ số đó bằng cùng bộ câu hỏi hoặc cùng cách đo.

Lần đo lại vẫn dưới ngưỡng thì hai bên họp quyết định dừng pilot hay đổi phạm vi bằng một change request.

## Ký nghiệm thu

Chữ ký: bà Trần Thu Hà ký biên bản chậm nhất 3 ngày làm việc kể từ lúc nhóm gửi bảng số liệu.
