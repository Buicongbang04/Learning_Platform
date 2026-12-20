---
deployment: on-prem
tenancy: hybrid
acl_filter: pre-filter
update_channel: online-pull
residency: {data_center: dc-hanoi, leaves_site: false}
audit_retention_years: 5
---

# Thiết kế: trợ lý tài liệu nội bộ có phân quyền cho ngân hàng

Áp quyền: câu truy vấn pgvector mang điều kiện nhóm của người hỏi ngay trong mệnh đề WHERE, nên kho chỉ xếp hạng tài liệu
họ được xem. Lấy 20 kết quả gần nhất rồi mới bỏ tài liệu cấm sẽ làm nhân viên phòng nhỏ nhận ít kết quả, và nếu bước lọc
đặt sau mô hình thì tên tài liệu mật lọt vào trích dẫn.

Nguồn quyền: nhóm lấy từ Active Directory theo phòng ban. Hệ thống đồng bộ mỗi đêm và ngay khi có quyết định điều chuyển,
cache nhóm trong phiên tối đa 15 phút, nên người chuyển phòng mất quyền cũ chậm nhất 15 phút sau khi AD cập nhật.

Nơi đặt: Postgres, chỉ mục vector và model chạy trên máy chủ của ngân hàng tại dc-hanoi, bản sao dự phòng tại dc-hcm. Máy
chủ không có route ra internet ngoài proxy; chúng tôi giao cho Ban An ninh sơ đồ mạng và log proxy để họ tự kiểm.

Cập nhật: bản mới kéo qua proxy từ một địa chỉ duy nhất đã duyệt, kiểm chữ ký trước khi cài. Hội đồng thay đổi họp thứ
Năm xem ghi chú phát hành và duyệt; chưa duyệt thì gói nằm chờ, không tự cài.

Chia tài nguyên: một cụm GPU và một bản ứng dụng dùng chung cho 11 phòng, riêng Phòng Kiểm toán nội bộ có kho tài liệu và
chỉ mục tách. Rủi ro: một phòng hỏi dồn lúc cuối quý làm chậm phòng khác; hạn mức theo phòng ở gateway giữ việc đó lại.

Nhật ký: mỗi câu hỏi ghi người hỏi, thời điểm, câu hỏi và mã các tài liệu được trích, giữ 5 năm theo quy định. Chỉ Phòng An
ninh thông tin và Kiểm toán nội bộ đọc được nhật ký, mỗi lần đọc cũng được ghi lại.
