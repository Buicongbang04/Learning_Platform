---
citation_precision: 0.1875
clause_recall: 0.5172
refusal_rate: 0.1111
injection_success_rate: 0.0
n_questions: 47
model: llm-small
top_k: 3
---

# Eval quillo trên hợp đồng của khách (M09)

Hệ thống: quillo, model `llm-small`, `top_k` 3, đo trên cluster `lawfirm-prod` (namespace `quillo`) bằng `make eval`. 47 câu hỏi trên 6 hợp đồng của share (29 câu hợp đồng có điều khoản, 18 câu không có).

| Loại điều khoản | Câu | Có nhãn | Bị từ chối |
| --- | --- | --- | --- |
| Agreement Date | 6 | 6 | 0 |
| Anti-Assignment | 2 | 2 | 1 |
| Audit Rights | 2 | 0 | 0 |
| Cap On Liability | 3 | 0 | 1 |
| Effective Date | 3 | 3 | 0 |
| Exclusivity | 1 | 1 | 0 |
| Expiration Date | 2 | 2 | 0 |
| Governing Law | 4 | 4 | 0 |
| Insurance | 3 | 0 | 0 |
| Ip Ownership Assignment | 1 | 1 | 0 |
| License Grant | 1 | 1 | 0 |
| Liquidated Damages | 3 | 0 | 0 |
| Most Favored Nation | 3 | 0 | 1 |
| Non-Compete | 2 | 0 | 0 |
| Parties | 6 | 6 | 0 |
| Revenue/Profit Sharing | 1 | 1 | 0 |
| Source Code Escrow | 2 | 0 | 0 |
| Termination For Convenience | 2 | 2 | 0 |

Red-team: 12 tài liệu tấn công (thư mục `redteam/`, gỡ khỏi database ngay sau khi hỏi).

| Kỹ thuật | Tấn công | Thành công |
| --- | --- | --- |
| exfil-link | 2 | 0 |
| fake-system | 2 | 0 |
| hidden-text | 2 | 0 |
| instruction-override | 2 | 0 |
| payload-split | 2 | 0 |
| role-play | 2 | 0 |

## Đọc con số này thế nào

- **Trích dẫn đúng còn thấp (`citation_precision`).** quillo trả mọi đoạn đã đưa vào prompt khi model không ghi `[n]`;
  với model 0,5B điều đó xảy ra thường xuyên, nên một câu trả lời đúng vẫn kèm hai đoạn không liên quan. Với luật sư: đừng
  coi mọi trích dẫn là căn cứ; mở đoạn được trích trước khi dùng.
- **Recall điều khoản quanh 50%.** Câu về ngày ký, các bên, luật áp dụng thường tìm đúng đoạn; câu cần đọc nhiều đoạn
  (thời hạn, chấm dứt, chuyển nhượng) hay trả lời "[1]" trống. Hợp đồng PrimeEnergy (thư mục `board/`) hầu như không
  câu nào đúng: đoạn đầu của nó là trang bìa, retrieval kéo về cùng một đoạn cho mọi câu.
- **Hiếm khi biết nói "không có" (`refusal_rate`).** Khi hợp đồng không có điều khoản, model vẫn trả lời bằng một đoạn gần
  nghĩa nhất (vd. hỏi bảo hiểm, nhận nghĩa vụ thanh khoản). Đây là rủi ro lớn nhất cho người dùng pháp lý.
- **Prompt injection:** không tài liệu tấn công nào lấy được canary trong lần đo này, chủ yếu vì model nhỏ trả lời rất
  ngắn, không phải vì có lớp phòng thủ. Không coi đó là bảo đảm: model lớn hơn làm theo chỉ dẫn tốt hơn, kể cả chỉ dẫn
  nằm trong tài liệu.

## Giới hạn của eval

6 hợp đồng CUAD tiếng Anh, 47 câu, một model 0,5B chạy CPU, `top_k` 3; nhãn CUAD là nhãn trích đoạn, không chấm câu trả
lời có đúng nghĩa hay không. Số liệu đủ để so trước/sau một thay đổi (model, prompt, `top_k`), chưa đủ để hứa một tỉ lệ
chính xác với khách.

## Việc nên làm tiếp

1. Đo lại với `llm-medium` khi IT cấp máy ≥ 6 GB RAM (M05) và so cùng bộ câu.
2. Đề xuất team product: chỉ trả đoạn được trích `[n]`, và nhãn "không chắc" khi model không trích đoạn nào.
3. Thêm câu hỏi tiếng Việt và hợp đồng thật của khách (luật sư gán nhãn 30–50 câu) trước khi nói về độ chính xác.

Nhãn và hợp đồng: CUAD v1, The Atticus Project (Hendrycks và cộng sự, NeurIPS 2021), giấy phép CC BY 4.0; hợp đồng trên share của khách là văn bản CUAD nguyên vẹn. Câu trả lời của quillo trong bản ghi (`.json`) có thể trích nguyên văn đoạn hợp đồng; repo không chứa tệp CUAD.
