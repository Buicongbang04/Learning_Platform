---
customer: Tổng công ty Bảo hiểm Hướng Dương, Phòng Bồi thường (hư cấu)
sources: [tests/fixtures/ho-so-khach.md, tests/fixtures/email-it.md]
constraints:
  - group: mua_sam
    statement: Nhà cung cấp mới phải qua đánh giá rủi ro bên thứ ba của tập đoàn mẹ, khoảng 6 tuần.
    line: P02
    quote: mọi nhà cung cấp công nghệ mới phải qua đánh giá rủi ro bên thứ ba của tập đoàn
    impact: Không thể bắt đầu pilot có dữ liệu thật trước tuần thứ 6; phải nộp hồ sơ đánh giá ngay tuần đầu.
  - group: mua_sam
    statement: Khoản mua trên 500 triệu đồng phải chào giá ba nhà cung cấp qua Ban Mua sắm.
    line: P04
    quote: Khoản mua trên 500 triệu đồng phải chào giá ít nhất ba nhà cung cấp qua Ban Mua sắm
    impact: Chia giai đoạn để pilot dưới 500 triệu, hoặc tính thêm vài tuần chào giá vào lịch.
  - group: mua_sam
    statement: Kế hoạch chi công nghệ năm sau duyệt tháng 11; ngoài kế hoạch cần Tổng Giám đốc ký.
    line: P03
    quote: kế hoạch chi công nghệ năm sau được duyệt vào tháng 11
    impact: Giai đoạn production phải có mặt trong kế hoạch chi trước tháng 11, nếu không sẽ trễ cả năm.
  - group: it
    statement: Đóng băng thay đổi hạ tầng tới hết quý 2 vì nâng cấp hệ thống hợp đồng.
    line: P05
    quote: đóng băng mọi thay đổi hạ tầng trong thời gian đó
    impact: Không xin được VM mới trước quý 3; pilot quý 2 chỉ chạy được trên hạ tầng đã có hoặc phải lùi lịch.
  - group: it
    statement: Chỉ có VM Red Hat 8 trên VMware, không máy vật lý, chưa có GPU.
    line: E02
    quote: cụm hiện chưa có GPU
    impact: Model phải chạy được bằng CPU, hoặc phải đưa việc mua GPU vào quy trình mua sắm ngay từ đầu.
  - group: it
    statement: VM không ra internet; mở thêm địa chỉ qua proxy mất khoảng 10 ngày làm việc.
    line: E03
    quote: mỗi yêu cầu mở thêm một địa chỉ mất khoảng 10 ngày làm việc
    impact: Cài đặt phải dùng bundle offline có sẵn model và mọi gói phụ thuộc.
  - group: bao_mat
    statement: Đăng nhập qua Active Directory của công ty, không tài khoản cục bộ.
    line: E04
    quote: Mọi tài khoản đăng nhập phải đi qua Active Directory của công ty
    impact: Sản phẩm phải tích hợp AD/LDAP hoặc SSO trước khi người dùng thật đăng nhập.
  - group: bao_mat
    statement: Log ứng dụng phải đẩy về SIEM theo syslog.
    line: E06
    quote: Log ứng dụng phải đẩy về hệ thống SIEM của Ban An toàn thông tin theo định dạng syslog
    impact: Cần cấu hình xuất log syslog và thống nhất định dạng với Ban An toàn thông tin trước go-live.
  - group: phap_ly
    statement: Chưa có điều khoản cho phép dùng dữ liệu khách để huấn luyện mô hình.
    line: P08
    quote: chưa có điều khoản cho phép dùng để huấn luyện mô hình
    impact: Chỉ dùng model có sẵn, không fine-tune trên hồ sơ khách; hỏi Pháp chế trước khi đề xuất fine-tune.
  - group: phap_ly
    statement: Bệnh án và hoá đơn viện phí là dữ liệu cá nhân nhạy cảm theo Nghị định 13/2023/NĐ-CP.
    line: P07
    quote: dữ liệu cá nhân nhạy cảm theo Nghị định 13/2023/NĐ-CP
    impact: Cần đánh giá tác động xử lý dữ liệu cá nhân và phân quyền theo vai trò ngay trong pilot.
  - group: du_lieu
    statement: Môi trường thử chỉ được dùng dữ liệu đã che thông tin cá nhân, chuẩn bị mất khoảng 2 tuần.
    line: E08
    quote: muốn thử thì dùng bản đã che thông tin cá nhân, bên em cần khoảng 2 tuần để chuẩn bị
    impact: Xin bộ dữ liệu che ngay tuần đầu; độ chính xác đo trên dữ liệu che có thể khác dữ liệu thật.
  - group: du_lieu
    statement: Hồ sơ trước 2023 ghi chẩn đoán bằng tay, chưa có mã ICD-10.
    line: P11
    quote: chỉ từ năm 2023 hệ thống bồi thường mới lưu mã ICD-10
    impact: Không dùng hồ sơ cũ làm nhãn đánh giá; bộ đánh giá lấy từ hồ sơ 2023 trở đi.
  - group: du_lieu
    statement: Kho ảnh chỉ sao lưu hằng tuần, hệ thống mới chỉ được quyền đọc.
    line: E10
    quote: nếu hệ thống của các anh đọc thẳng từ đó thì chỉ được quyền đọc
    impact: Kết quả trích xuất phải ghi vào kho riêng, không ghi đè hay đổi tên tệp trên file server.
---

# Ràng buộc ẩn trước buổi khảo sát Phòng Bồi thường

Ba ràng buộc ảnh hưởng lịch nhiều nhất, phải xử lý trong tuần đầu: đánh giá nhà cung cấp của tập đoàn mẹ (6 tuần),
đóng băng hạ tầng tới hết quý 2, và dữ liệu thử đã che (2 tuần). Cả ba đều không ai trong buổi họp sẽ tự nói ra.

Cần hỏi lại trong buổi khảo sát: ai ký đánh giá rủi ro bên thứ ba, VM pilot có xin được trước đợt đóng băng không,
và Pháp chế có định sửa hợp đồng mẫu để cho phép huấn luyện mô hình không.
