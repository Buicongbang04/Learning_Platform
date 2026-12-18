# Lời giải: workflow as-is của Phòng Vật tư

## Hướng làm

Đi theo một tờ phiếu dự trù và ghi lại mỗi lần nó đổi tay hay đổi công cụ. Mỗi lần như vậy là một bước, và chỗ giữa hai
bước là nơi có thể phải chờ. Đọc riêng các lượt `Ghi chú FDE` (L11, L31): quan sát và artefact cho thấy điều khách
không kể. Anh Tú dò bằng mắt giữa hai cửa sổ; phiếu giấy không có mã vật tư, nên anh phải tự tra mã HIS.

Bài mẫu: `workflow-asis.md` (8 actor, 6 hệ thống, 13 bước, 5 điểm chờ).

## Tập chấp nhận (`key.yaml`)

**Actor bắt buộc (6)** và cách gọi chấp nhận. Mọi tên transcript dùng đều được, kể cả tên người hay viết tắt:

| Actor | Vì sao bắt buộc | Cách gọi chấp nhận |
| --- | --- | --- |
| Khoa lâm sàng | Lập phiếu, ký, nhận vật tư (L02, L13) | khoa, khoa lâm sàng, khoa Nội, khoa phòng, khoa sử dụng, điều dưỡng (trưởng), trưởng khoa, hộ lý |
| Phòng Vật tư | Nhập, đối chiếu, lập đề nghị mua, đặt hàng (L08, L15, L19) | phòng vật tư, vật tư, phòng VT, nhân viên/trưởng phòng vật tư, anh Tú, chị Hằng |
| Thủ kho | Xuất kho, nhận hàng, nhập kho (L13, L26) | thủ kho, kho, kho vật tư |
| Phòng Tài chính - Kế toán | Kiểm dự toán, 3–5 ngày (L15) | tài chính, kế toán, TCKT, TC-KT, TC/KT, phòng tài chính, phòng kế toán |
| Phó Giám đốc | Ký duyệt chiều thứ Tư (L17) | giám đốc, phó giám đốc, GĐ, PGĐ, BGĐ, ban giám đốc, lãnh đạo |
| Nhà cung cấp | Nhận đơn, giao hàng (L19) | nhà cung cấp, NCC, nhà thầu, nhà phân phối, công ty/đơn vị cung ứng, công ty/đơn vị cung cấp, hãng |

Hội đồng kiểm nhập (L26) đúng nhưng không bắt buộc: nó gồm người của các bộ phận đã có.

**Hệ thống bắt buộc (5):** giấy (phiếu dự trù, giấy đề nghị, phiếu xuất ký nhận), Excel tổng hợp, phân hệ kho của HIS,
email (đơn đặt hàng), điện thoại/Zalo (yêu cầu gấp, khoa gọi hỏi tình trạng). Kênh điện thoại hay bị bỏ sót vì nó
"không phải hệ thống". Nhưng ba, bốn cuộc gọi mỗi tuần (L20) chính là triệu chứng của việc thiếu trạng thái.

**Giai đoạn (7)** và lượt chấp nhận: lập phiếu (L02, L31); chuyển phiếu (L04, L06, L33); nhập Excel (L08, L28, L31);
đối chiếu tồn (L10, L11); duyệt mua (L15, L17, L22); đặt hàng (L19); nhận hàng và xuất cho khoa (L13, L26, L33).

**Lượt mô tả việc chờ:** L04 (phiếu chỉ đi thứ Hai, thứ Năm), L10 (số tồn chậm một ngày), L15 (Kế toán 3–5 ngày),
L17 (chỉ ký thứ Tư), L19 (giao 5–7 ngày, thầu 6–8 tuần), L20, L22 và L24 (khoa chờ mà không biết phiếu đang ở đâu;
L20 không nêu thời lượng nhưng mô tả đúng việc chờ nhìn từ phía khoa, nên được chấp nhận).

## Lỗi hay gặp

- Vẽ đường "còn hàng" mà bỏ nhánh "thiếu hàng", trong khi nhánh thiếu hàng mới là nơi mất nhiều tuần.
- Trích `quote` từ câu hỏi của người phỏng vấn ("Phiếu đó đến phòng mình bằng cách nào ạ?"). Câu hỏi không phải bằng chứng.
- Gộp "Phòng Vật tư" và "thủ kho" thành một actor: hai vai khác nhau, bàn giao giữa họ là một điểm có thể chờ.
- Ghi điểm chờ không có thời gian ("chờ duyệt"). Thời gian chờ theo lời khách là số liệu để sau này so to-be với as-is.
