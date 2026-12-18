# Bối cảnh đo tác động (hư cấu)

Tổng công ty Bảo hiểm Sao Mai, Ban Pháp chế. Công ty, người và số liệu đều hư cấu.

## Email của chị Đỗ Thu Trang, Trưởng Ban Pháp chế, 14/12/2026

> Anh chị bên triển khai ơi, dashboard của trợ lý đang ghi nhóm Hà Nội rà mỗi hợp đồng nhanh hơn gần 30% từ khi bật trợ
> lý. Tôi định dùng con số này trong báo cáo quý gửi Ban Tổng Giám đốc. Anh chị xem giúp con số đó đứng được không.

## Ghi chú của nhóm triển khai

- Ban có hai văn phòng rà soát: **Hà Nội** và **TP.HCM**. Hợp đồng chia cho văn phòng theo khu vực của khách hàng, không
  chia ngẫu nhiên.
- Trợ lý bật cho văn phòng Hà Nội từ **thứ Hai 02/11/2026**, tức tuần 7 trong log. TP.HCM chưa dùng trợ lý; dự kiến bật
  từ tháng 2/2027.
- Log `impact-log.csv` gồm 12 tuần (tuần 1 bắt đầu 21/09/2026), mỗi văn phòng 5 hợp đồng mỗi tuần, đã làm sạch (không
  có dòng ghi lỗi hay ngoại lai). Cột `period` là `before` cho tuần 1–6, `after` cho tuần 7–12.
- Tháng 11 và 12 hằng năm có nhiều hợp đồng đại lý **gia hạn theo mẫu**, ngắn hơn hợp đồng mới. Cả hai văn phòng đều
  nhận loại hợp đồng này.
- Văn phòng Hà Nội biết mình đang trong đợt đo của dự án; TP.HCM không được thông báo.
