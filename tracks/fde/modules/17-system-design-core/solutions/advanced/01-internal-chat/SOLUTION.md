# Lời giải: chat nội bộ cho 10 triệu nhân viên

## Hướng làm

**Ước lượng** (công thức bài basic 01, `writes_per_user = 40`, 1 KB mỗi tin kể cả metadata, 7 năm, 3 bản sao):
4·10⁶ × 40 = 1,6·10⁸ tin/ngày ≈ 1.850 tin/s trung bình, cao điểm ×3 ≈ 5.600 tin/s ghi. Lưu trữ
1,6·10⁸ × 1 KB × 2.555 ngày × 3 ≈ 1,2 PB. Kết luận: ghi không phải vấn đề; lưu trữ 7 năm là vấn đề chính (phân tầng nóng
và lạnh), và fan-out nhóm lớn là vấn đề thứ hai.

**Kiến trúc:** gateway WebSocket giữ kết nối thiết bị (khoảng 2–4 triệu kết nối đồng thời, mỗi node ~100.000); dịch vụ tin
nhắn ghi tin vào log partition theo id cuộc trò chuyện (Kafka hoặc tương đương), số thứ tự tăng trong mỗi partition; dịch
vụ giao đọc log, tra danh sách thành viên, đẩy tới gateway đang giữ kết nối; thiết bị tắt kéo lại bằng "đã nhận tới số thứ
tự N" của từng cuộc trò chuyện. Lưu trữ nóng 90 ngày (Cassandra/ScyllaDB theo cuộc trò chuyện), lạnh trên object storage
nén, chỉ mục tìm kiếm riêng.

**Đào sâu:** gửi tin → dịch vụ tin nhắn gán số thứ tự trong cuộc trò chuyện → ghi log (ack cho người gửi khi log ghi bền) →
dịch vụ giao fan-out: nhóm nhỏ đẩy thẳng; nhóm lớn (> 500) giao "có tin mới" và để thiết bị kéo. Thiết bị khử trùng theo
`(cuộc trò chuyện, số thứ tự)`, nên giao at-least-once vẫn đúng.

**Hai trung tâm dữ liệu:** log và lưu trữ nóng nhân bản không đồng bộ sang trung tâm thứ hai (RPO vài giây), gateway ở cả
hai; mất một trung tâm thì DNS/GSLB chuyển kết nối, RTO cỡ phút. Nhân bản đồng bộ qua 1.200 km cộng ~12 ms mỗi lần ghi:
chấp nhận được cho chat, nhưng khách cần chọn có chịu mất vài giây tin khi thảm hoạ hay không.

## Rubric (6 mục, đạt khi ≥ 4)

| Mục | Đạt khi |
| --- | --- |
| Ước lượng dẫn tới quyết định | Có số tin/giây và dung lượng 7 năm, và ít nhất một quyết định được biện minh bằng con số đó |
| Thứ tự tin | Nêu cơ chế số thứ tự theo cuộc trò chuyện (không phải đồng hồ máy) |
| Fan-out nhóm lớn | Có cách riêng cho nhóm hàng nghìn người, với ngưỡng cụ thể |
| Thiết bị tắt | Kéo lại theo mốc đã nhận, khử trùng ở thiết bị; không mất, không trùng |
| Mất một trung tâm | Nêu RPO, RTO bằng con số và chọn đồng bộ hay không đồng bộ có lý do |
| Đánh đổi | Ít nhất hai đánh đổi gắn với khách này (tự vận hành, đội vận hành, quy định 7 năm) |

## Lỗi hay gặp

- Thứ tự bằng timestamp của server: hai server lệch đồng hồ đảo thứ tự tin.
- Giao từng tin nhóm 5.000 người qua cùng đường với chat 1-1: một tin làm nghẽn cả hàng đợi.
- Ước lượng xong không dùng con số cho quyết định nào.
