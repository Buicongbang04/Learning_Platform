---
title: Báo cáo sự cố quillo tại Bệnh viện Đa khoa An Phú
date: 2026-11-18
severity: SEV2
---

# Báo cáo sự cố: quillo không trả lời câu hỏi sau khi IT bệnh viện đổi proxy

Tình huống hư cấu, dùng làm fixture kiểm thử.

## Tóm tắt

Ngày 18/11/2026, trợ lý tài liệu quillo tại bệnh viện ngừng trả lời câu hỏi trong 2 giờ 15 phút. Có 46 nhân viên phòng Kế hoạch tổng hợp bị ảnh hưởng và 312 câu hỏi trả về lỗi 502 trong khoảng thời gian đó.

## Dòng thời gian

Mốc giờ ngày 18/11/2026:

- 08:05: IT bệnh viện thay proxy mới có TLS inspection.
- 08:20: Phát hiện sự cố: chị Hạnh gọi hotline báo lỗi 502.
- 09:10: Tìm ra nguyên nhân: worker không tin CA của proxy mới.
- 10:20: Dịch vụ phục hồi hoàn toàn sau khi thêm CA và khởi động lại worker.

## Nguyên nhân gốc

Proxy mới của bệnh viện chặn và ký lại kết nối TLS bằng CA nội bộ "AnPhu-Inspection-CA".

Container worker của quillo khởi động lại lúc 08:12 theo lịch, tải lại model embedding qua proxy và từ chối chứng chỉ do CA này ký, vì CA chưa có trong kho chứng chỉ của image. Worker dừng, nên api trả 502 cho mọi câu hỏi cần embedding.

## Bằng chứng

Log của worker lúc 08:12 ghi đúng dòng: `ssl.SSLCertVerificationError: certificate verify failed`. Lệnh
`openssl s_client` qua proxy cho thấy issuer là `CN=AnPhu-Inspection-CA`.

## Khắc phục và kiểm chứng

Chúng tôi chép tệp CA do IT cung cấp vào `/usr/local/share/ca-certificates/anphu.crt`, gắn vào container worker qua biến `SSL_CERT_FILE` trong `compose.yaml`, rồi khởi động lại worker lúc 10:12.

Kiểm chứng: `curl -s localhost:18080/healthz` trả 200 lúc 10:18, và 20 câu hỏi mẫu của phòng Kế hoạch tổng hợp đều có câu trả lời kèm trích dẫn lúc 10:20.

## Phòng ngừa

- Anh Tuấn (đội triển khai) thêm bước kiểm tra CA của proxy vào script preflight, hạn 25/11/2026.
- Chị Lan (IT bệnh viện) đưa đội triển khai vào danh sách nhận thông báo thay đổi mạng, hạn 30/11/2026.
