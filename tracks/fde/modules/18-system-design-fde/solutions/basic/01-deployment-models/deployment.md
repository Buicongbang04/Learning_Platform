---
choices:
  anh-duong: saas
  phuong-nam: on-prem
  vien-nghien-cuu: air-gapped
  sao-viet: byoc
  an-phuoc: single-tenant-hosted
  thep-bac-bo: on-prem
---

# Chọn mô hình triển khai cho sáu khách

Văn phòng luật Ánh Dương: SaaS. Không có người IT nào và cần dùng từ tuần sau, nên mọi phương án bắt văn phòng tự giữ máy
chủ hay tài khoản cloud đều không chạy được; hợp đồng thương mại thường không có quy định buộc tách hạ tầng.

Ngân hàng Phương Nam: on-prem. Dữ liệu khách hàng không được rời trung tâm dữ liệu của ngân hàng nên SaaS, bản riêng do
nhà cung cấp giữ và BYOC đều bị loại; proxy có danh sách trắng cho phép kéo bản cập nhật nên không cần cách ly hoàn toàn,
và 30 người thạo Kubernetes tự vận hành được.

Viện nghiên cứu kỹ thuật đặc biệt: air-gapped. Mạng cách ly vật lý, không có đường nào ra ngoài, nên chỉ đưa bản cài và
bản cập nhật vào bằng gói đã ký qua phương tiện được viện kiểm tra.

Chuỗi bán lẻ Sao Việt: BYOC. Ban an ninh muốn dữ liệu nằm trong tài khoản AWS của Sao Việt, loại SaaS và bản riêng trên hạ
tầng nhà cung cấp; họ không muốn tuyển người vận hành, loại on-prem. Nhà cung cấp vận hành từ xa qua role được cấp trong
tài khoản của họ.

Tập đoàn y tế An Phước: bản riêng do nhà cung cấp vận hành tại Việt Nam. Dữ liệu bệnh nhân không được nằm chung hạ tầng với
khách khác nên SaaS dùng chung bị loại; không có tài khoản cloud thì không có chỗ cho BYOC; 3 người IT không đủ để tự chạy
on-prem.

Nhà máy Thép Bắc Bộ: on-prem trên cụm VMware của nhà máy. Hệ thống phải chạy khi mất 4G nên mọi phương án đặt ứng dụng
ngoài nhà máy đều loại; đường 4G chập chờn vẫn dùng được để kéo cập nhật khi có mạng, còn không thì chuyển bundle bằng tay.
