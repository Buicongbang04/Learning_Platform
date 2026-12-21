---
sites:
  - {id: hq, users: 40, docs: 12000, peak_qps: 0.15, gpu: false, residency: false}
  - {id: bank, users: 60, docs: 30000, peak_qps: 0.25, gpu: false, residency: true}
  - {id: insure, users: 35, docs: 18000, peak_qps: 0.12, gpu: true, residency: true}
  - {id: retail, users: 25, docs: 6000, peak_qps: 0.06, gpu: false, residency: false}
  - {id: logistics, users: 15, docs: 4000, peak_qps: 0.04, gpu: false, residency: false}
capacity:
  tokens_per_s: 47.0
  tokens_per_answer: 250
  utilization: 0.6
  nodes: 8
placement:
  hq: hub
  bank: local
  insure: local
  retail: hub
  logistics: hub
tenancy: hybrid
updates:
  signing: bundle ký bằng minisign (Ed25519), khoá công khai cài sẵn ở mỗi site, installer từ chối bundle sai chữ ký
  canary: logistics
  rollout: [logistics, retail, hq, insure, bank]
  rollback: delivery/rollback.sh trả về bundle trước và bản sao lưu Postgres chụp trước nâng cấp; tài liệu nạp sau bản sao lưu được connector nạp lại từ file share
failure_modes:
  - {component: hub, failure: phòng máy trung tâm mất điện, impact: hq, retail, logistics không hỏi được, mitigation: UPS 30 phút và hai node hub ở hai rack; báo trước cho ba site}
  - {component: đường truyền site về hub, failure: WAN từ retail đứt, impact: retail không hỏi được trong lúc đứt, mitigation: đường dự phòng 4G của retail; trang trạng thái nói rõ}
  - {component: node LLM, failure: một node hub chết, impact: hub còn 2 node, độ trễ tăng khi cao điểm, mitigation: utilization 0,6 chừa chỗ; thay node trong 2 ngày theo hợp đồng phần cứng}
  - {component: kênh cập nhật, failure: bundle hỏng hay sai chữ ký, impact: site không nâng cấp được, mitigation: installer kiểm chữ ký và sha256 trước khi dừng bản cũ; bản cũ vẫn chạy}
  - {component: Postgres của bank, failure: ổ đầy, impact: bank không nạp được tài liệu mới, mitigation: cảnh báo ở 80%; runbook M14 dọn và mở rộng}
  - {component: phân quyền hub, failure: cấu hình tenant sai cho một công ty con, impact: người retail thấy tài liệu của hq, mitigation: test chéo tenant chạy sau mỗi lần cập nhật hub và mỗi đêm}
cost:
  node_cost: 180000000
  capex: 1440000000
  opex_per_year: 720000000
---

# Design doc M15: quillo cho 5 công ty con

Tập đoàn muốn đưa trợ lý hợp đồng (đang chạy ở Pháp chế tập đoàn) tới bốn công ty con. Hai công ty con (ngân hàng, bảo
hiểm) có quy định giữ dữ liệu tại chỗ; ba site còn lại dùng chung một trung tâm ở phòng máy của tập đoàn.

```mermaid
flowchart LR
    subgraph Hub[Phòng máy tập đoàn: 3 node]
        hq[hq: Pháp chế, 40 người]
        retail[retail: Bán lẻ, 25 người]
        logistics[logistics: Vận tải, 15 người]
    end
    bank[bank: Ngân hàng, 3 node tại chỗ]
    insure[insure: Bảo hiểm, 2 node tại chỗ]
    Release[(Kho phát hành ký số)] -->|USB hoặc SFTP nội bộ| Hub
    Release -->|USB| bank
    Release -->|USB| insure
```

## Số liệu và cách tính

Mỗi site đo `peak_qps` trong brief. Một câu trả lời 250 token; một node chạy `llm-small` 47 tokens/s (`reports/sizing.md`),
giữ tải 60%. Hub gánh 0,25 câu/giây, cần 3 node; bank 0,25 câu/giây, 3 node; insure 0,12 câu/giây, 2 node. Tổng 8 node,
1,44 tỷ đồng phần cứng (đơn giá node của brief). Vận hành và hỗ trợ theo M13 là 240 triệu đồng mỗi cụm mỗi năm (60 triệu vận
hành, 180 triệu hỗ trợ); ba cụm (hub, bank, insure) là 720 triệu đồng mỗi năm.

## Trade-off

Lưu trú: bank và insure chạy cục bộ vì quy định của Ngân hàng Nhà nước và Bộ Tài chính về dữ liệu khách hàng bắt dữ liệu
nằm trong hạ tầng của chính công ty đó; hợp đồng của họ không đi qua mạng tập đoàn.

Trung tâm: hq, retail và logistics dùng chung 3 node ở hub. Nếu mỗi site một cụm riêng thì cần 4 node thay vì 3, thêm 180
triệu đồng phần cứng và hai cụm nữa phải vận hành.

Cô lập: trên hub, mỗi công ty con là một tenant có kho tài liệu và nhóm SSO riêng; một bài test chéo tenant (người retail hỏi
về tài liệu hq phải nhận 0 trích dẫn) chạy mỗi đêm và sau mỗi lần cập nhật.

Dung lượng: 8 node dựa trên tải cao điểm 0,62 câu/giây và 250 token mỗi câu. Tải vượt quá thì người dùng chờ lâu hơn chứ không
lỗi; khi độ trễ p95 quá 15 giây trong một tuần, thêm một node cho site đó.

Phương án bỏ: một cụm GPU dùng chung cho cả 5 site. Ít node hơn, nhưng ngân hàng và bảo hiểm không được gửi hợp đồng ra ngoài,
nên vẫn phải có cụm tại chỗ; cụm GPU khi đó chỉ phục vụ 3 site nhỏ với 0,25 câu/giây, quá ít để đáng một GPU.

Rủi ro: hub là điểm hỏng chung của 3 site. Trưởng nhóm hạ tầng của tập đoàn theo dõi qua cảnh báo hằng ngày và diễn tập mất điện
mỗi quý.

## Cập nhật air-gapped

Ký số: mỗi bundle được ký bằng minisign (Ed25519); khoá công khai cài sẵn ở 5 site, installer kiểm chữ ký và sha256 trước khi
dừng bản đang chạy, sai thì dừng ngay.

Đường đi: không site nào ra internet. Bản phát hành đi từ kho phát hành của nhà cung cấp tới IT tập đoàn bằng SFTP nội bộ, rồi
tới bank và insure bằng USB do IT của chính họ nhận và kiểm.

Canary: logistics nhận bản mới đầu tiên vì có ít người dùng nhất (15 người) và nằm trên hub; theo dõi 3 ngày làm việc.

Đi tiếp: chỉ chuyển sang site sau khi eval M09 không giảm quá 2 điểm, 0 lỗi 5xx trong 3 ngày và không có phiếu báo lỗi mức
cao. Thứ tự: logistics, retail, hq, insure, bank.

Quay lui: `delivery/rollback.sh` trả bundle trước và bản sao lưu Postgres chụp trước nâng cấp, trong khoảng 15 phút.

Nạp lại: tài liệu nạp trong 3 ngày canary không có trong bản sao lưu, nên `make connector-once` quét lại file share của site và
nạp lại chúng; đếm số tài liệu so với file share trước khi báo xong.

Hoãn: một site được xin hoãn tối đa 30 ngày, có lý do bằng văn bản; quá 30 ngày hay có bản vá bảo mật thì phải cập nhật trong
tuần đó.
