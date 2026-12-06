---
customer: Bệnh viện Đa khoa An Phú, Phòng Vật tư (hư cấu)
source: tests/fixtures/interview-vattu.md
actors:
  - name: Khoa lâm sàng (điều dưỡng trưởng, trưởng khoa, hộ lý)
  - name: Nhân viên Phòng Vật tư
  - name: Trưởng Phòng Vật tư
  - name: Thủ kho
  - name: Phòng Tài chính - Kế toán
  - name: Phó Giám đốc phụ trách hậu cần
  - name: Nhà cung cấp
  - name: Hội đồng kiểm nhập
systems:
  - name: Phiếu dự trù giấy
  - name: Điện thoại và Zalo
  - name: File Excel tổng hợp dự trù
  - name: Phân hệ kho của HIS
  - name: Giấy đề nghị mua sắm
  - name: Email
steps:
  - id: S1
    actor: Khoa lâm sàng (điều dưỡng trưởng, trưởng khoa, hộ lý)
    system: Phiếu dự trù giấy
    action: Điều dưỡng trưởng lập phiếu dự trù, trưởng khoa ký
    line: L02
    quote: Điều dưỡng trưởng khoa lập phiếu dự trù vật tư trên mẫu giấy của bệnh viện
  - id: S2
    actor: Khoa lâm sàng (điều dưỡng trưởng, trưởng khoa, hộ lý)
    system: Phiếu dự trù giấy
    action: Hộ lý mang phiếu xuống Phòng Vật tư sáng thứ Hai hoặc thứ Năm
    line: L04
    quote: Hộ lý của khoa mang phiếu giấy xuống phòng tôi vào sáng thứ Hai và sáng thứ Năm
  - id: S3
    actor: Khoa lâm sàng (điều dưỡng trưởng, trưởng khoa, hộ lý)
    system: Điện thoại và Zalo
    action: Yêu cầu gấp báo trước qua điện thoại hoặc Zalo, phiếu giấy gửi bổ sung sau
    line: L06
    quote: điều dưỡng gọi điện thoại hoặc nhắn Zalo cho anh Tú
  - id: S4
    actor: Nhân viên Phòng Vật tư
    system: File Excel tổng hợp dự trù
    action: Gõ từng dòng phiếu vào file Excel tổng hợp của tuần, tự tra và điền mã HIS
    line: L08
    quote: Tôi gõ từng dòng phiếu vào file Excel tổng hợp dự trù của tuần
  - id: S5
    actor: Nhân viên Phòng Vật tư
    system: Phân hệ kho của HIS
    action: Xuất số tồn từ HIS ra Excel, dò bằng mắt từng mã với file tổng hợp
    line: L10
    quote: Tôi tra số tồn trên phân hệ kho của phần mềm HIS
  - id: S6
    actor: Thủ kho
    system: Phân hệ kho của HIS
    action: Còn hàng thì soạn hàng, lập phiếu xuất kho trên HIS
    line: L13
    quote: Thủ kho soạn hàng, lập phiếu xuất kho trên HIS
  - id: S7
    actor: Trưởng Phòng Vật tư
    system: Giấy đề nghị mua sắm
    action: Thiếu hàng thì lập và ký giấy đề nghị mua sắm, gửi Kế toán
    line: L15
    quote: Thiếu thì tôi lập giấy đề nghị mua sắm, ký rồi gửi sang Phòng Tài chính - Kế toán
  - id: S8
    actor: Phòng Tài chính - Kế toán
    system: Giấy đề nghị mua sắm
    action: Kiểm tra còn dự toán
    line: L15
    quote: Hồ sơ thường nằm bên Kế toán từ 3 đến 5 ngày
  - id: S9
    actor: Phó Giám đốc phụ trách hậu cần
    system: Giấy đề nghị mua sắm
    action: Ký duyệt hồ sơ mua sắm vào chiều thứ Tư
    line: L17
    quote: Phó Giám đốc phụ trách hậu cần ký duyệt
  - id: S10
    actor: Trưởng Phòng Vật tư
    system: Email
    action: Gửi đơn đặt hàng cho nhà cung cấp (vật tư trong hợp đồng khung)
    line: L19
    quote: tôi gửi đơn đặt hàng qua email cho nhà cung cấp
  - id: S11
    actor: Nhà cung cấp
    system: Email
    action: Giao hàng trong 5 đến 7 ngày; ngoài hợp đồng khung thì chào hàng cạnh tranh 6 đến 8 tuần
    line: L19
    quote: họ giao trong 5 đến 7 ngày
  - id: S12
    actor: Hội đồng kiểm nhập
    system: Phiếu dự trù giấy
    action: Thủ kho cùng Hội đồng kiểm nhập kiểm hàng về
    line: L26
    quote: Thủ kho nhận hàng cùng Hội đồng kiểm nhập
  - id: S13
    actor: Thủ kho
    system: Phân hệ kho của HIS
    action: Nhập kho trên HIS rồi xuất cho khoa, người nhận ký phiếu giấy
    line: L26
    quote: Kiểm xong thì thủ kho nhập kho trên HIS, rồi mới xuất cho khoa như phiếu còn hàng
waits:
  - after: S2
    duration: tới 3–4 ngày (phiếu chỉ đi sáng thứ Hai và thứ Năm)
    line: L04
    quote: Khoa nào lỡ ngày đó thì phải đợi tới đợt sau
  - after: S5
    duration: số tồn chậm một ngày (bản xuất HIS chạy cuối ngày)
    line: L10
    quote: bản xuất chỉ chạy cuối ngày nên số tồn là của hôm trước
  - after: S8
    duration: 3–5 ngày
    line: L15
    quote: Hồ sơ thường nằm bên Kế toán từ 3 đến 5 ngày
  - after: S9
    duration: tới 7 ngày (chỉ ký chiều thứ Tư)
    line: L17
    quote: lỡ một tuần là chờ thêm bảy ngày
  - after: S10
    duration: 5–7 ngày (trong hợp đồng khung) hoặc 6–8 tuần (chào hàng cạnh tranh)
    line: L19
    quote: Vật tư ngoài hợp đồng khung thì phải làm chào hàng cạnh tranh theo Luật Đấu thầu, mất 6 đến 8 tuần
---

# Workflow as-is: cấp vật tư y tế cho khoa

Nguồn: transcript ngày 02/12/2026 (hư cấu). Đường đi khi thiếu hàng là đường dài nhất: S1 → S2 → S4 → S5 → S7 → S8 →
S9 → S10 → S11 → S12 → S13, cộng các điểm chờ là 2–3 tuần với vật tư trong hợp đồng khung.

Điểm bàn giao bằng giấy: khoa → Phòng Vật tư (S2), Vật tư → Kế toán (S7), Kế toán → Phó Giám đốc (S9). Không bước nào
báo lại cho khoa khi phiếu đang chờ mua (L24), nên khoa gọi điện hỏi ba, bốn lần mỗi tuần (L20).

Chưa rõ, cần hỏi thêm: số phiếu thất lạc mỗi tháng (L28 chỉ là ước lượng), thủ kho có dùng file Excel không, phiếu gấp
qua Zalo được xuất trước hay chờ phiếu giấy (L06 và L33 nói phải có phiếu giấy).
