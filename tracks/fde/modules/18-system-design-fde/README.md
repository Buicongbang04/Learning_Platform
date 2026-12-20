# System Design II: thiết kế khi khách đặt ràng buộc

Module 17 dựng các khối cơ bản. Ở đây các khối đó gặp thực tế của FDE: khách quyết định dữ liệu nằm ở đâu, mạng có ra
internet không, ai vận hành, cập nhật đi đường nào, và bộ phận an ninh phải ký trước khi bất cứ thứ gì chạy. Câu system
design của vòng phỏng vấn FDE thường là đúng những câu này: "thiết kế trợ lý RAG cho ngân hàng không cho dữ liệu ra ngoài",
"triển khai sản phẩm vào tài khoản AWS của khách", "đưa bản cập nhật vào một mạng cách ly".

Ba bài basic: chọn mô hình triển khai cho sáu hồ sơ khách (tập chấp nhận + judge), kiểm bundle cập nhật air-gapped có chữ ký
ngưỡng (code), truy hồi có phân quyền (code). Hai bài intermediate: kế hoạch GPU dùng chung (code + tờ kế hoạch tính lại
được + judge), design doc RAG cho ngân hàng (tập chấp nhận + judge). Hai bài advanced: BYOC control plane/data plane và data
residency đa vùng (tự chấm theo rubric).

Sau module này bạn sẽ:

- Chọn giữa SaaS, bản riêng do nhà cung cấp vận hành, BYOC, on-prem và air-gapped từ ràng buộc của khách, và nói được cái giá
  của mỗi lựa chọn.
- Thiết kế kênh cập nhật cho site không có internet, chống sửa gói, hạ bản, đóng băng và ghép chữ ký.
- Đặt kiểm soát quyền đúng chỗ trong một hệ thống RAG.
- Lập kế hoạch GPU cho nhiều tenant dùng chung: thông lượng đo được, trần sử dụng, dự phòng, cô lập.
- Thiết kế cho quy định lưu trữ dữ liệu theo vùng mà vẫn có chức năng toàn cục.

## 0. Cài đặt

Bài code chỉ cần `uv` (`cryptography` có sẵn trong môi trường của repo). Bài basic 01 và intermediate 01, 02 có phần lập
luận chấm bằng Ollama với `qwen2.5:3b`, cài và kiểm như module 13 (`ollama pull qwen2.5:3b`; chi tiết ở
`setup/fde/SOFT-SKILLS.md`). Không có Ollama thì test judge skip, phần chấm xác định vẫn chạy.

## 1. Năm mô hình triển khai và ràng buộc quyết định

| Mô hình | Dữ liệu nằm ở | Ai vận hành | Đường cập nhật | Hợp khi |
| --- | --- | --- | --- | --- |
| SaaS (đa thuê bao) | Hạ tầng nhà cung cấp, chung | Nhà cung cấp | Liên tục | Khách nhỏ, không có quy định dữ liệu đặc biệt, cần nhanh |
| Bản riêng do nhà cung cấp vận hành | Hạ tầng nhà cung cấp, riêng, vùng khách chọn | Nhà cung cấp | Theo lịch với khách | Cần cô lập hay vùng cụ thể, không có đội vận hành |
| BYOC | Tài khoản cloud của khách | Nhà cung cấp, từ xa | Qua kênh điều khiển | Khách có cloud, muốn dữ liệu ở tài khoản mình, không muốn vận hành |
| On-prem | Trung tâm dữ liệu của khách | Khách, hoặc nhà cung cấp hỗ trợ | Kéo qua mạng được duyệt | Quy định dữ liệu không rời site, khách có đội vận hành |
| Air-gapped | Mạng cách ly của khách | Khách | Gói đã ký chuyển tay | Không có đường mạng nào ra ngoài |

```mermaid
flowchart TD
    A{Dữ liệu được phép rời<br/>hạ tầng của khách?} -->|có| B{Cần cô lập hay<br/>vùng cụ thể?}
    B -->|không| SaaS[SaaS]
    B -->|có| H[Bản riêng do<br/>nhà cung cấp vận hành]
    A -->|không| C{Khách có<br/>tài khoản cloud?}
    C -->|có, không muốn vận hành| BYOC[BYOC]
    C -->|không, hay muốn ở DC| D{Có đường mạng ra<br/>ngoài, dù hạn chế?}
    D -->|có| OP[On-prem]
    D -->|không| AG[Air-gapped]
```

Ba điều hay bị bỏ qua:

- **Năng lực vận hành của khách là ràng buộc.** Air-gapped an toàn nhất trên giấy, nhưng khách không ai trực thì hệ thống
  chết trong tháng đầu.
- **Mỗi mô hình về phía phải nhân chi phí hỗ trợ của nhà cung cấp.** 40 khách SaaS là một hệ thống; 40 khách on-prem là 40 hệ
  thống với 40 phiên bản khác nhau.
- **Mô hình có thể đổi theo thời gian.** Bắt đầu bằng bản riêng do nhà cung cấp vận hành để chứng minh giá trị, chuyển sang
  BYOC khi ban an ninh của khách đã quen sản phẩm.

## 2. Single-tenant hay multi-tenant

Trong một tổ chức (phòng ban của một ngân hàng) hay giữa nhiều khách, câu hỏi giống nhau: chia gì, cô lập gì.

- **Chia hạ tầng, cô lập bằng quyền** (multi-tenant): rẻ nhất, một bản để vận hành; rủi ro là lỗi quyền làm lộ dữ liệu chéo
  và "hàng xóm ồn ào" làm chậm tenant khác.
- **Mỗi tenant một bản** (single-tenant): cô lập mạnh, dễ thuyết phục ban an ninh; đắt (GPU là phần đắt nhất) và nhân số
  bản phải nâng cấp.
- **Lai** (hybrid): chung cho phần lớn, tách riêng tenant nhạy cảm hay quá lớn. Thường là câu trả lời thực tế.

Cô lập phải ở mọi tầng: dữ liệu (khoá tenant trong mọi truy vấn, chỉ mục riêng nếu cần), cache (khoá cache có tenant), tài
nguyên (hạn mức theo tenant), log (không trộn nội dung của tenant này vào log mà tenant khác xem được).

## 3. Kênh cập nhật cho site không có internet

Bundle offline (gói image, model, cấu hình, manifest) là cách duy nhất vào site air-gapped, và là bề mặt tấn công lớn nhất:
ai cầm USB đều có thể sửa nó. Bài basic 02 hiện thực phần lõi của The Update Framework (TUF):

| Tấn công | Chặn bằng |
| --- | --- |
| Sửa tệp trong gói | sha256 và kích thước của từng tệp trong manifest đã ký |
| Lộ một khoá ký | Chữ ký ngưỡng k trên n khoá, khoá giữ ở người và máy khác nhau |
| Hạ về bản cũ có lỗ hổng (rollback) | Phiên bản phải tăng hẳn so với bản đang cài |
| Cài một gói cũ đã quá hạn | Manifest có hạn dùng; installer từ chối gói quá hạn |
| Giữ khách ở bản cũ mãi (freeze) | Hệ thống **đang chạy** tự báo động khi manifest của bản đang cài quá hạn; hạn dùng một mình không phát hiện được |
| Ghép chữ ký của bản này vào manifest bản khác (mix-and-match) | Chữ ký trên đúng các byte của manifest |
| Thêm tệp lạ vào gói | Từ chối tệp không có trong manifest, tên đi ra ngoài thư mục |

TUF đầy đủ tách vai trò (root, targets, snapshot, timestamp) với khoá và ngưỡng riêng, và có quy trình xoay khoá root; với
site air-gapped, hạn dùng của manifest phải đủ dài cho chu kỳ chuyển gói của khách (vài tuần). Hạn dùng chỉ chặn việc cài gói
cũ; muốn phát hiện freeze, sản phẩm đang chạy phải đọc `expires` của manifest đã cài và báo động (dashboard, email cho người
vận hành) khi quá hạn mà chưa có gói mới. Ngoài kỹ thuật, kênh cập nhật còn là **quy trình** của khách: ai mang gói vào, ai quét mã độc, hội đồng thay đổi nào
duyệt.

## 4. RAG có phân quyền

Ba chỗ có thể áp quyền, chỉ một chỗ đúng:

- **Lọc trước khi xếp hạng** (pre-filter, trong truy vấn): kho chỉ xếp hạng tài liệu người hỏi được xem. Đúng cả về bảo mật lẫn
  recall.
- **Lọc sau top-k** (post-filter): lấy k gần nhất rồi bỏ tài liệu cấm. Khi tài liệu gần nhất thuộc nhóm khác, người dùng nhận
  ít hơn k kết quả hay không có gì (bài basic 03 dựng đúng tình huống này).
- **Lọc sau khi sinh câu trả lời**: sai. Nội dung cấm đã vào prompt; tên tài liệu, số lượng kết quả, thậm chí câu trả lời tóm
  tắt đều lộ.

Với chỉ mục ANN (HNSW, IVF), bộ lọc chọn lọc mạnh làm index trả về ít hơn k; cần tham số tìm rộng hơn, quét lặp, hay chia
chỉ mục theo nhóm quyền. Quyền đến từ nguồn sự thật của khách (AD, hệ thống tài liệu), có độ trễ đồng bộ phải nói rõ ("người
chuyển phòng mất quyền cũ sau tối đa 15 phút"), và mọi câu hỏi có nhật ký ai hỏi, trích tài liệu nào.

## 5. GPU inference dùng chung

```mermaid
flowchart LR
    U1[Tenant A] --> G[Gateway<br/>hạn mức token theo tenant]
    U2[Tenant B] --> G
    U3[Tenant C] --> G
    G --> Q[Hàng đợi<br/>ưu tiên theo tenant]
    Q --> S1[GPU 1]
    Q --> S2[GPU 2]
    Q --> S3[GPU 3]
    Q -.khi một GPU hỏng.-> S4[GPU dự phòng]
```

Giải phẫu độ trễ (prefill, decode, TTFT), vì sao cần headroom (hàng đợi) và cách cộng GPU dự phòng N+1 đã có ở
[AE 21 mục 4: Ước lượng capacity và độ trễ](../../../ai-engineer/modules/21-ai-system-design/README.md). Bài intermediate 01
dùng đúng công thức đó (thông lượng prefill và decode **đo được**, trần sử dụng, dự phòng) và thêm phần riêng của FDE: **nhiều
tenant của cùng một khách dùng chung cụm GPU**.

Cô lập tenant là phần khách sẽ hỏi:

- Hạn mức token theo tenant ở gateway, để tenant lớn vượt hạn mức thì chính nó xếp hàng.
- Hàng đợi có ưu tiên (OTP, giao dịch trước; tác vụ nền sau) và giới hạn độ dài ngữ cảnh theo tenant (một prompt 100k token
  chiếm GPU rất lâu).
- Số liệu theo tenant (giây GPU, p95 độ trễ) để chia chi phí và để có con số khi hai phòng ban tranh cãi.
- Khi nào tách hẳn: tenant có quy định cô lập riêng, hay tải lớn tới mức hạn mức làm nó luôn chậm.

Không có những thứ đó, tenant lớn nhất quyết định độ trễ của mọi tenant.

## 6. Data residency

Quy định lưu trữ dữ liệu theo vùng áp lên **mọi thứ suy ra từ dữ liệu**, không chỉ tài liệu gốc: chunk, embedding (khôi phục
được một phần nội dung), log câu hỏi (thường chứa tên khách hàng), bộ nhớ đệm câu trả lời, bản sao lưu. Model nền (trọng số tải về từ nhà phát hành) và metric số đã tổng hợp thường không bị
ràng buộc; nhưng trọng số **fine-tune trên dữ liệu của khách** (kể cả adapter LoRA) là dữ liệu suy ra, có thể làm lộ dữ liệu
huấn luyện, và theo quy định của dữ liệu gốc.

Kiến trúc chuẩn là **cell theo vùng**: mỗi vùng một bản đầy đủ, không gọi chéo khi phục vụ; phần toàn cục chỉ là danh mục
định tuyến (tenant nào ở vùng nào) và chỉ số tổng hợp. Định tuyến theo vùng của **dữ liệu**, không theo vị trí người dùng.
Bằng chứng cho kiểm toán (sơ đồ luồng dữ liệu, chính sách chặn ghi ra ngoài vùng, kết quả quét định kỳ) quan trọng không kém
kiến trúc: khách phải chứng minh với cơ quan quản lý, không chỉ tin nhà cung cấp.

## 7. Người phỏng vấn chấm gì ở mức senior

| Tín hiệu | Mức junior | Mức senior |
| --- | --- | --- |
| Ràng buộc | Thiết kế rồi mới hỏi | Hỏi dữ liệu ở đâu, ai vận hành, mạng thế nào trước khi vẽ |
| Con số | Không ước lượng, hoặc ước lượng không dùng | Ước lượng và dùng con số để loại phương án |
| Đánh đổi | "Phương án này tốt hơn" | "Phương án này rẻ hơn X nhưng mất Y; với khách này Y không quan trọng vì Z" |
| Vận hành | Dừng ở sơ đồ | Nói cập nhật, quay lui, giám sát, ai trực, chuyện gì xảy ra khi hỏng |
| Bảo mật | Một hộp "auth" | Quyền ở từng tầng, chữ ký, nhật ký, bằng chứng cho khách |
| Giao tiếp | Nói với bảng | Nói với "khách": giải thích bằng hậu quả, xác nhận lại hiểu đúng chưa |

Module 20 (vòng phỏng vấn FDE) dùng lại bảng này trong buổi phỏng vấn system design giả.

## 8. Tài liệu tham khảo

- Lộ trình vai trò: [roadmap.sh: Forward Deployed Engineer](https://roadmap.sh/forward-deployed-engineer).
- [The Update Framework (TUF) specification](https://theupdateframework.github.io/specification/latest/); Justin Samuel và
  cộng sự, [Survivable Key Compromise in Software Update Systems](https://theupdateframework.io/papers/survivable-key-compromise-ccs2010.pdf)
  (CCS 2010).
- [cryptography: Ed25519 signing](https://cryptography.io/en/latest/hazmat/primitives/asymmetric/ed25519/).
- [pgvector README](https://github.com/pgvector/pgvector) (filtering, iterative index scans).
- [AWS Well-Architected SaaS Lens](https://docs.aws.amazon.com/wellarchitected/latest/saas-lens/saas-lens.html) (silo, pool,
  bridge: single và multi-tenant).
- [AWS: Cross-account access using IAM roles with external ID](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_create_for-user_externalid.html).
- [vLLM documentation: Performance and tuning](https://docs.vllm.ai/) và [llama.cpp server README](https://github.com/ggml-org/llama.cpp/tree/master/tools/server)
  (prefill, decode, batch).
- [AWS Well-Architected: Cell-based architecture](https://docs.aws.amazon.com/wellarchitected/latest/reducing-scope-of-impact-with-cell-based-architecture/reducing-scope-of-impact-with-cell-based-architecture.html).
- Track này: [module 17 System Design I](../17-system-design-core/README.md); module 02 (đóng gói và bundle offline), module
  03 (air-gapped và proxy), module 05 (GPU ở hiện trường), module 09 (production và niềm tin).
