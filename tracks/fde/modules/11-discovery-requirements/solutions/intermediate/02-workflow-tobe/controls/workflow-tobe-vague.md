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

Bản đối chứng: cùng frontmatter và sơ đồ với bài mẫu, phần giải thích bị làm mơ hồ.

Quy trình mới sẽ tốt hơn quy trình cũ vì dùng công nghệ hiện đại.

Các bộ phận sẽ phối hợp với nhau hiệu quả hơn và giảm thời gian chờ.

Hệ thống sẽ giúp mọi người làm việc nhanh hơn. Cần trao đổi thêm với bệnh viện về chi tiết.
