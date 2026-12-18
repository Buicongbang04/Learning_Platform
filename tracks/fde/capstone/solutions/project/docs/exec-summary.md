---
npv: 211151603
payback_months: 15.63
decision_requested: >-
  Trước 15/01/2027, Ban Tổng Giám đốc chọn một trong hai: (1) duyệt pilot 8 tuần với 3 luật sư bấm giờ và ngưỡng trích
  dẫn đúng 0,8 trước khi mở cho toàn phòng; (2) dừng ở mức hiện tại, quillo chỉ dùng để tìm hợp đồng, không dùng câu
  trả lời.
---

# Tóm tắt cho Ban Tổng Giám đốc: trợ lý hợp đồng sau bàn giao

Gửi Ban Tổng Giám đốc, đồng gửi chị Ngọc Lan (Phòng Pháp chế) và anh Quang (An ninh thông tin). Một trang, đọc trong 3
phút.

Đã chạy ở khách: quillo nằm trong cluster k3s của tập đoàn, không gửi dữ liệu ra ngoài, đăng nhập bằng tài khoản Keycloak
của công ty, tự nạp 6 hợp đồng từ share pháp chế 15 phút một lần. Lần diễn tập khôi phục từ bản backup đưa đủ tài
liệu trở lại trong 15 giây, không mất hợp đồng nào.

Tiền: nếu phòng thật sự rà 180 hợp đồng mỗi tháng và mỗi hợp đồng nhanh hơn 30 phút, NPV ba năm ở 12% là 211 triệu và
hoàn vốn sau 15,6 tháng. Hai số 180 và 30 phút đều chưa đo: buổi khảo sát có lúc nói 50 đến 100 hợp đồng, và ở 100
hợp đồng mỗi tháng thì không bao giờ hoàn vốn.

Chưa tốt: chỉ 0,1875 trích dẫn là đúng điều khoản trong lần đo 47 câu hỏi, và hệ thống bỏ sót gần nửa điều khoản có
nhãn. Vì vậy luật sư vẫn phải mở hợp đồng gốc trước khi dùng bất kỳ câu trả lời nào.

Rủi ro còn mở: quota của namespace không chừa chỗ cho pod thứ hai, nên mỗi lần nâng cấp hay xoay secret quillo dừng
khoảng 30 giây. IT (anh Quang) theo dõi quota hằng tháng; nhóm triển khai đã gửi đề xuất sửa cho team sản phẩm.

Cần quyết định: duyệt pilot 8 tuần có bấm giờ trước ngày 15/01/2027. Nếu chưa quyết, quillo vẫn chạy nhưng chỉ dùng để
tìm hợp đồng, và báo cáo ROI giữ nguyên là giả định, không ai biết nó có hoàn vốn hay không.

Vận hành: người trực IT chạy backup hằng đêm và khôi phục theo docs/runbook.md; mọi thứ khác nằm trong README-ops.md.
Sự cố lạ thì thu support bundle gửi nhóm triển khai, không sửa tay trong cluster.
