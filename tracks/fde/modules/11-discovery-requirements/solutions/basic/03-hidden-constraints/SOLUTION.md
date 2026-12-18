# Lời giải: ràng buộc ẩn theo 5 nhóm

## Hướng làm

Đọc từng dòng với câu hỏi "dự án sẽ vấp ở đâu nếu không biết điều này". Ghi ràng buộc kèm hệ quả cụ thể lên lịch, thiết
kế hay chi phí. Ràng buộc không kèm hệ quả chỉ là ghi chép lại hồ sơ. Bài mẫu: `constraints.md` (13 ràng buộc, đủ 5
nhóm, 13 dòng nguồn khác nhau).

## Tập chấp nhận (`key.yaml`)

| Dòng | Ràng buộc | Nhóm chấp nhận | Vì sao |
| --- | --- | --- | --- |
| P02 | Tập đoàn mẹ đánh giá nhà cung cấp, 6 tuần | mua_sam, bao_mat, phap_ly | Ẩn nhất: không nằm trong lời nào của Phòng Bồi thường, nhưng chặn mọi thứ có dữ liệu thật |
| P03 | Kế hoạch chi duyệt tháng 11 | mua_sam | Production lỡ tháng 11 là lỡ cả năm |
| P04 | Trên 500 triệu chào giá 3 nhà cung cấp | mua_sam | |
| P05 | Đóng băng hạ tầng tới hết quý 2 | it | Không có VM mới cho pilot quý 2 |
| P06 | 9.000 hồ sơ/tháng, ảnh chụp điện thoại | du_lieu, it | Chất lượng ảnh và công suất |
| P07 | Dữ liệu cá nhân nhạy cảm (Nghị định 13/2023) | phap_ly, du_lieu, bao_mat | |
| P08 | Chưa được dùng dữ liệu để huấn luyện | phap_ly, du_lieu | Loại bỏ fine-tune trên dữ liệu khách |
| P09 | Bị nhắc vì trả lời chậm quá 15 ngày | phap_ly | Đây cũng là nhu cầu thật của dự án |
| P10 | Nhật ký truy cập giữ 5 năm | bao_mat, phap_ly, du_lieu, it | |
| P11 | Chẩn đoán cũ ghi tay, ICD-10 từ 2023 | du_lieu | Ảnh hưởng bộ đánh giá |
| P12 | Cao điểm tháng 7–8 | it, du_lieu | Không go-live hay đổi quy trình giữa cao điểm |
| E02 | VM Red Hat 8, không GPU | it, mua_sam | GPU phải mua thì thành chuyện mua sắm |
| E03 | Không internet, mở proxy 10 ngày | it, bao_mat | Cần bundle offline |
| E04 | Active Directory, đổi mật khẩu 90 ngày | bao_mat, it | |
| E05 | Danh mục phần mềm được phép, duyệt ngày 15 | bao_mat, it, mua_sam | |
| E06 | Log về SIEM, syslog | bao_mat, it | |
| E07 | NDA, VPN ghi hình | bao_mat, phap_ly, mua_sam | |
| E08 | Thử bằng dữ liệu đã che, 2 tuần | du_lieu, bao_mat, phap_ly | |
| E09 | 300 GB/tháng, giữ 3 năm rồi ra băng từ | du_lieu, it | |
| E10 | Chỉ được quyền đọc kho ảnh | it, du_lieu, bao_mat | |
| E11 | 2 người vận hành, cần tài liệu tiếng Việt | it | |

P01, E01 và E12 không chứa ràng buộc.

## Lỗi hay gặp

- Chỉ đọc email IT, bỏ qua hồ sơ khách. Ràng buộc mua sắm và pháp lý nằm gần hết ở hồ sơ.
- `impact` chép lại ràng buộc ("phải dùng AD") thay vì nói hệ quả ("phải tích hợp AD trước khi có người dùng thật").
- Gom mọi thứ vào `bao_mat`. Nhóm đúng là nhóm của **người sẽ chặn** dự án: Ban Mua sắm, Khối Công nghệ, Pháp chế, hay
  người giữ dữ liệu.
