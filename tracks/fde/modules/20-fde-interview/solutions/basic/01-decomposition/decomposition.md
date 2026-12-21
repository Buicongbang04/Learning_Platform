---
tasks:
  - {id: doc-hoa-don, parent: null, title: AI đọc hoá đơn nhà cung cấp}
  - {id: nguon, parent: doc-hoa-don, title: Lấy dữ liệu từ hoá đơn}
  - {id: nguon-xml, parent: nguon, title: Đọc tệp XML hoá đơn điện tử, estimate: [2, 4]}
  - {id: nguon-pdf, parent: nguon, title: Trích trường từ PDF và ảnh chụp, estimate: [5, 15]}
  - {id: nguon-mail, parent: nguon, title: Lấy tệp đính kèm từ hộp thư kế toán, estimate: [2, 3]}
  - {id: doi-chieu, parent: doc-hoa-don, title: Đối chiếu}
  - {id: doi-chieu-po, parent: doi-chieu, title: Khớp hoá đơn với đơn mua hàng, estimate: [4, 8]}
  - {id: doi-chieu-ncc, parent: doi-chieu, title: Khớp nhà cung cấp theo mã số thuế, estimate: [1, 2]}
  - {id: erp, parent: doc-hoa-don, title: Đưa vào ERP}
  - {id: erp-nhap, parent: erp, title: Tạo phiếu nhập nháp trong ERP, estimate: [3, 10]}
  - {id: erp-duyet, parent: erp, title: Màn duyệt cho kế toán, estimate: [4, 6]}
  - {id: do, parent: doc-hoa-don, title: Đo và nghiệm thu}
  - {id: do-nhan, parent: do, title: Bộ 300 hoá đơn có nhãn, estimate: [2, 3]}
  - {id: do-bao-cao, parent: do, title: Báo cáo độ chính xác theo từng trường, estimate: [1, 2]}
open_questions:
  - Trong 3.000 hoá đơn mỗi tháng, bao nhiêu là hoá đơn điện tử có tệp XML, bao nhiêu chỉ có PDF scan hay ảnh chụp?
  - ERP của anh chị có API tạo phiếu nhập không, hay chỉ nhận tệp Excel nhập tay?
  - Hoá đơn lệch với đơn mua hàng bao nhiêu thì kế toán vẫn cho qua, và hiện ai duyệt khoản lệch?
  - Hoá đơn có được gửi ra dịch vụ AI bên ngoài không, hay mọi thứ phải chạy trong máy chủ của công ty?
first_milestone: nguon-xml
---

# Chia việc: AI đọc hoá đơn nhà cung cấp

Lần giao đầu: đọc tệp XML hoá đơn điện tử và tạo phiếu nhập nháp. PDF scan và ảnh chụp để sau, vì phần đó cần mô hình và bộ
nhãn, còn XML theo mẫu của cơ quan thuế thì đọc chắc chắn mà không cần AI.

Mốc đầu là "Đọc tệp XML hoá đơn điện tử". Khi xong, kế toán trưởng nhận một bảng tính đặt cạnh nhau số tiền, mã số thuế và
ngày của toàn bộ hoá đơn XML tháng 11 với số kế toán đã nhập tay, và tự đếm được bao nhiêu dòng khớp.

Khoảng rộng nhất là trích trường từ PDF và ảnh chụp: 5 tới 15 ngày. Hai thứ thu hẹp nó: tỉ lệ ảnh chụp bằng điện thoại trong
tháng 11, và kết quả chạy thử một mô hình đọc tài liệu trên 50 tệp mẫu trong ngày thứ hai.

Câu hỏi đổi cây nhiều nhất là tỉ lệ XML. Nếu trên 80% hoá đơn có XML, nhánh PDF thu lại thành một màn nhập tay cho phần còn
lại. Nếu dưới 30%, nhánh PDF thành phần chính và mốc đầu chuyển sang bộ nhãn.

Trước khi bắt đầu, xin khách 300 hoá đơn tháng 11 (đủ cả XML, PDF và ảnh) kèm số kế toán đã nhập cho chính các hoá đơn đó,
và 50 đơn mua hàng tương ứng.

Rủi ro làm trễ mốc đầu: tệp XML của vài nhà cung cấp dùng phần mở rộng riêng hoặc sai bảng mã. Ngày đầu chạy bộ đọc trên toàn
bộ XML tháng 11 và đếm tệp lỗi theo nhà cung cấp, thay vì đợi tới buổi trình diễn mới biết.
