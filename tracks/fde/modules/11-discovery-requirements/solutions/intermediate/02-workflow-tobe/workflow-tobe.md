---
customer: Bệnh viện Đa khoa An Phú, Phòng Vật tư (hư cấu)
source: ../../basic/01-workflow-asis/tests/fixtures/interview-vattu.md
actors:
  - id: khoa
    name: Khoa lâm sàng
  - id: vattu
    name: Phòng Vật tư
  - id: thukho
    name: Thủ kho
  - id: ketoan
    name: Phòng Tài chính - Kế toán
  - id: pgd
    name: Phó Giám đốc phụ trách hậu cần
  - id: ncc
    name: Nhà cung cấp
changes:
  - asis: Hộ lý mang phiếu giấy xuống Phòng Vật tư sáng thứ Hai và thứ Năm
    tobe: Điều dưỡng lập phiếu trên cổng dự trù bất cứ lúc nào, trưởng khoa duyệt trên cổng
    line: L04
    quote: Khoa nào lỡ ngày đó thì phải đợi tới đợt sau
  - asis: Anh Tú gõ từng dòng phiếu vào Excel và tự tra mã HIS
    tobe: Cổng gợi ý mã HIS cho từng dòng, nhân viên Vật tư chỉ xác nhận hoặc sửa
    line: L08
    quote: Mỗi đợt khoảng 60 đến 80 phiếu, gõ mất gần hết buổi sáng
  - asis: Khoa không biết phiếu đang ở đâu và gọi điện hỏi
    tobe: Cổng gửi tin cho điều dưỡng trưởng mỗi khi phiếu đổi trạng thái, kể cả khi đang chờ mua
    line: L20
    quote: Tuần nào tôi cũng gọi điện xuống phòng Vật tư ba, bốn lần để hỏi
  - asis: Hồ sơ mua sắm nằm bên Kế toán 3 đến 5 ngày
    tobe: Đề nghị mua sắm chuyển điện tử, Kế toán có hạn 2 ngày làm việc và được nhắc tự động
    line: L15
    quote: Hồ sơ thường nằm bên Kế toán từ 3 đến 5 ngày
  - asis: Phó Giám đốc chỉ ký chiều thứ Tư
    tobe: Phó Giám đốc ký số trên cổng vào thứ Hai và thứ Năm
    line: L17
    quote: lỡ một tuần là chờ thêm bảy ngày
---

# Workflow to-be: cấp vật tư y tế cho khoa

```mermaid
flowchart LR
  subgraph khoa[Khoa lâm sàng]
    K1[Điều dưỡng lập phiếu trên cổng dự trù] --> K2[Trưởng khoa duyệt trên cổng]
    K3[Nhận vật tư, ký nhận trên phiếu xuất]
  end
  subgraph vattu[Phòng Vật tư]
    V1[Cổng gợi ý mã HIS, nhân viên xác nhận] --> V2{Kho đủ hàng?}
    V3[Trưởng phòng lập đề nghị mua sắm điện tử]
    V4[Gửi đơn đặt hàng qua email]
    V5[Cổng báo trạng thái cho khoa]
  end
  subgraph thukho[Thủ kho]
    T1[Soạn hàng, lập phiếu xuất trên HIS]
    T2[Nhận hàng cùng Hội đồng kiểm nhập, nhập kho HIS]
  end
  subgraph ketoan[Phòng Tài chính - Kế toán]
    A1[Kiểm dự toán trong 2 ngày làm việc]
  end
  subgraph pgd[Phó Giám đốc]
    G1[Ký số thứ Hai và thứ Năm]
  end
  subgraph ncc[Nhà cung cấp]
    N1[Giao hàng trong 5 đến 7 ngày]
  end
  K2 --> V1
  V2 -->|Đủ| T1 --> K3
  V2 -->|Thiếu| V3 --> A1 --> G1 --> V4 --> N1 --> T2 --> T1
  V2 -.-> V5
  G1 -.-> V5
```

Bảng thay đổi đầy đủ nằm ở frontmatter; phần này giải thích lý do.

Vấn đề lớn nhất của as-is là khoa không thấy trạng thái phiếu: chị Lan gọi điện xuống Phòng Vật tư ba, bốn lần mỗi tuần, và lần thiếu kim luồn khoa mất bốn ngày mới biết kho hết hàng.

Người phụ trách bước mới là chị Hằng, trưởng Phòng Vật tư: mỗi sáng chị xử lý các phiếu quá hạn trên cổng dự trù.

Điểm chờ ở Kế toán rút từ 3 đến 5 ngày xuống tối đa 2 ngày làm việc, nhờ hồ sơ điện tử và nhắc tự động khi gần hạn.

Giữ nguyên chữ ký người nhận trên phiếu xuất kho giấy, vì quy chế bệnh viện bắt buộc chữ ký đó cho mọi lần xuất kho.

Ở bước nhập phiếu, cổng tự đọc tên vật tư và gợi ý mã HIS, còn nhân viên Vật tư vẫn phải xác nhận từng mã trước khi đối chiếu tồn kho.

Rủi ro: Phó Giám đốc chưa đồng ý ký số hai lần mỗi tuần. Việc giảm rủi ro là chị Hằng đặt lịch gặp anh ấy trước pilot, mang theo số ngày chờ thực tế của tháng trước.

Chỉ số so sánh là số ngày từ lúc khoa gửi phiếu thiếu hàng tới lúc nhận vật tư, hiện khoảng 2 đến 3 tuần với vật tư trong hợp đồng khung.
