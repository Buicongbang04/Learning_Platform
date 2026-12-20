---
clarifications:
  - {fact: 40 phòng khám, khoảng 1.500 nhân viên, cao điểm 300 câu hỏi mỗi phút, turn: 1, quote: "khoảng 300 câu hỏi được gửi mỗi phút"}
  - {fact: Tài liệu quy trình 12.000 trang sửa mỗi tuần; hồ sơ bệnh nhân không được đưa vào, turn: 2, quote: "Tài liệu quy trình dài khoảng 12.000 trang"}
  - {fact: 8 phòng khám ở tỉnh chỉ có 4G, mất kết nối vài lần mỗi tuần, turn: 3, quote: "mất kết nối vài lần mỗi tuần, mỗi lần từ vài phút đến một giờ"}
  - {fact: Dữ liệu ở Việt Nam, có phòng máy nhỏ ở trụ sở Hà Nội, turn: 4, quote: "Chúng tôi có một phòng máy nhỏ tại trụ sở Hà Nội"}
  - {fact: Phòng IT 4 người quen Windows Server và máy ảo, chưa dùng Kubernetes, turn: 5, quote: "họ quen với Windows Server và máy ảo nhưng chưa từng sử dụng Kubernetes"}
  - {fact: Nhân viên quầy cần câu trả lời dưới 5 giây, turn: 6, quote: "Nhân viên quầy tiếp đón cần câu trả lời dưới 5 giây"}
  - {fact: Ngân sách phần cứng năm đầu 1,2 tỷ đồng, vận hành không quá 300 triệu mỗi năm, turn: 7, quote: "Ngân sách năm đầu cho phần cứng là 1,2 tỷ đồng"}
assumptions:
  - Câu trả lời trung bình 200 token, câu hỏi kèm ngữ cảnh khoảng 2.000 token.
  - Mỗi phòng khám có một máy tính để bàn chạy được ứng dụng nhẹ.
---

# Thiết kế: trợ lý tra quy trình cho chuỗi phòng khám

Khi 4G ở tỉnh đứt: máy quầy vẫn trả lời 50 câu hỏi thường gặp từ bản sao cục bộ đã duyệt, và nhân viên thấy dòng chữ "đang
ngoại tuyến, dữ liệu ngày 20/12"; câu hỏi khác được giữ lại và tự gửi khi mạng có lại.

Tải đỉnh: 300 câu hỏi mỗi phút là 5 câu mỗi giây vào 8–10 giờ sáng. Hai máy chủ GPU L40S ở trụ sở gánh phần sinh câu trả lời,
một gateway xếp hàng và trả lời ngay câu đã có trong bộ nhớ đệm.

Đặt ở đâu: mô hình 8B lượng tử hoá và kho vector pgvector chạy trong phòng máy trụ sở Hà Nội, vì dữ liệu phải ở Việt Nam và
đã có điện dự phòng; không dùng dịch vụ AI nước ngoài.

Cách triển khai: Docker Compose trong hai máy ảo Ubuntu trên nền máy ảo họ đang quản, GPU gắn thẳng vào máy ảo, sao lưu
bằng công cụ máy ảo quen thuộc. Loại Kubernetes vì 4 người IT chưa ai vận hành nó.

Quy trình vừa sửa: văn bản sửa xong được lưu vào thư mục chia sẻ ở trụ sở; mỗi đêm một job nạp lại các file đổi vào kho chỉ
mục, nên tối đa 24 giờ sau khi lưu, câu trả lời đã dựa trên bản mới.

Tiền và tốc độ: hai GPU L40S khoảng 900 triệu đồng giữ câu trả lời dưới 3 giây lúc đỉnh; một GPU tiết kiệm 450 triệu nhưng
lúc đỉnh lên khoảng 7 giây, vượt mức 5 giây của quầy, nên chọn hai.
