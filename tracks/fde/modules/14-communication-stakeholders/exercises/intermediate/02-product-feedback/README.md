---
title: "Product feedback từ 30 ticket: gom, xếp ưu tiên, đề xuất có bằng chứng"
level: intermediate
services: []
files:
  - path: starter/feedback.md
    note: Bạn điền frontmatter và viết đề xuất cho nhóm sản phẩm
  - path: tests/fixtures/tickets.json
    note: 30 ticket hỗ trợ của quillo từ bốn khách (hư cấu)
  - path: rubric.yaml
    note: Rubric judge dùng (đăng nguyên văn bên dưới)
  - path: tests/test_product_feedback.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/14-communication-stakeholders/exercises/intermediate/02-product-feedback -q
---

## Mục tiêu

FDE là người duy nhất trong công ty nhìn thấy sản phẩm hỏng ở bốn khách cùng lúc. Nếu chỉ chuyển tiếp từng ticket, nhóm
sản phẩm nhận 30 lời phàn nàn rời rạc và sửa cái ồn nhất. Nếu gom đúng, đếm đúng và nói rõ thiệt hại, họ nhận một vấn đề
có bằng chứng và một đề xuất đo được. Bài này làm việc đó trên 30 ticket quý 4 của quillo, rồi viết đề xuất cho vấn đề
xếp số 1, kèm cách báo lại cho khách.

## Đề bài

`tests/fixtures/tickets.json` gồm 30 ticket `T01`…`T30`, mỗi ticket có `date`, `site` (khách hàng), `role` (người gửi) và
`text`. Bốn khách, người và nội dung đều **hư cấu**.

Mỗi ticket có một **chủ đề gốc** (nguyên nhân phía sản phẩm), do người soạn bài gán và để ở
`solutions/intermediate/02-product-feedback/labels.yaml`. Một số ticket chỉ có một mình trong chủ đề của nó. Chấm dựa
trên tự giác: đừng mở tệp đó trước khi làm xong.

**Frontmatter** của `starter/feedback.md`:

| Trường | Kiểu | Quy tắc |
| --- | --- | --- |
| `issues` | danh sách ≥3 mục, **xếp theo ưu tiên** (mục đầu là vấn đề số 1) | Mỗi mục `{title, tickets, sites, proposal}` |
| `title` | chuỗi | Không rỗng; nên tả hiện tượng người dùng thấy |
| `tickets` | danh sách ≥2 mã | Mã có trong `tickets.json`; một ticket chỉ thuộc một vấn đề; các vấn đề cộng lại phủ ≥18 ticket |
| `sites` | số nguyên | Số khách hàng (`site`) khác nhau trong `tickets` của vấn đề |
| `proposal` | chuỗi ≥20 ký tự | Thay đổi bạn đề xuất cho sản phẩm |

**Độ thuần chủ đề:** trong mỗi vấn đề, ít nhất 80% số ticket có cùng một chủ đề gốc; hai vấn đề không được có cùng chủ
đề gốc chiếm đa số (gộp chúng lại).

**Vấn đề số 1** phải nằm trong tập vấn đề bảo vệ được để xếp đầu. Tập này dựng theo ba câu hỏi: bao nhiêu khách bị ảnh
hưởng; vấn đề chặn hẳn công việc mà không có cách vòng trong sản phẩm, hay có cách vòng, hay chỉ gây phiền; có khách nào
báo hiệu sẽ bỏ sản phẩm không. Một tín hiệu mất khách rõ ràng có thể đưa một vấn đề ít khách hơn lên đầu. Tập chấp nhận (theo chủ đề gốc) nằm trong cùng tệp `labels.yaml`, khoá
`top_priority`.

**Phần thân** là đề xuất gửi nhóm sản phẩm cho vấn đề số 1: người dùng gặp gì, bằng chứng, thiệt hại, đề xuất và cách đo,
vì sao nó đứng trên vấn đề số 2, và cách báo lại cho khách. ≥400 ký tự, không quá 3.000 ký tự sau chuẩn hoá.

## Tiêu chí đạt

`test_product_feedback.py`, chấm xác định trước, judge sau:

- `test_issue_shape`: ≥3 vấn đề, mỗi vấn đề ≥2 ticket, có `title`, `proposal` ≥20 ký tự.
- `test_tickets_real_and_unique`: mã ticket có thật, không ticket nào ở hai vấn đề, phủ ≥18 ticket.
- `test_sites_counted`: `sites` đúng số khách khác nhau.
- `test_topic_purity`: mỗi vấn đề ≥80% cùng một chủ đề gốc, không hai vấn đề cùng chủ đề.
- `test_top_priority_defensible`: chủ đề gốc của vấn đề số 1 nằm trong tập chấp nhận.
- `test_feedback_judge`: phần thân chấm bằng LLM-judge local (`fdesoft.advise`, model mặc định `qwen2.5:3b`) theo rubric
  6 mục (`rubric.yaml`), ngưỡng 3, **chỉ để tham khảo**: đạt thì PASS, dưới ngưỡng thì XFAIL kèm báo cáo, máy chậm hay
  không có Ollama thì SKIP kèm lý do. Các test xác định ở trên quyết định bài đạt hay chưa.

Rubric, nguyên văn:

| Mục | Tiêu chí |
| --- | --- |
| `problem` | Mở đầu bằng điều người dùng gặp phải ở vấn đề số 1, chưa nói tới giải pháp. |
| `evidence` | Có số ticket, số khách hàng bị ảnh hưởng và mã của ít nhất hai ticket. |
| `impact` | Nêu một thiệt hại cụ thể mà khách chịu nếu không sửa, có con số. |
| `proposal` | Nêu thay đổi trong sản phẩm và một chỉ số đo được để biết thay đổi đó có hiệu quả. |
| `ranking` | Giải thích vì sao vấn đề số 1 đứng trên vấn đề số 2 bằng dữ kiện từ ticket. |
| `loop` | Nêu cách báo lại cho các khách đã gửi ticket và thời điểm báo. |

Cách judge chấm, giống hệt ở test và ở lệnh tự chấm bên dưới:

- Judge đọc phần thân sau frontmatter, đã chuẩn hoá: NFC, bỏ mọi khối mã rào (` ``` `…` ``` `, kể cả mermaid), gộp dòng
  trống thừa, bỏ khoảng trắng hai đầu. Phần đã chuẩn hoá phải ≥400 ký tự và không quá giới hạn ngữ cảnh của judge
  (3.000 ký tự sau chuẩn hoá; quá thì test fail và báo độ dài).
- Một mục chỉ đạt khi judge trích được một đoạn **gần nguyên văn** trong bài làm bằng chứng (20–300 ký tự, nằm trong tối
  đa 2 đoạn liền nhau, mọi con số khớp, không chép lại lời tiêu chí, không trùng bằng chứng của mục khác, không nằm trong
  đoạn nói với người chấm). Chi tiết ở mục "Judge chấm thế nào" của `setup/fde/SOFT-SKILLS.md`.
- **Điểm phụ thuộc cách viết (đã đo ở module 12–14):** model judge nhỏ tìm bằng chứng tốt hơn hẳn khi phần thân đi
  **theo thứ tự các mục rubric**, mỗi ý một đoạn ngắn 1–2 câu **mở đầu bằng một nhãn** ("Đã xong: …", "Đề xuất: …").
  Đoạn dài làm lời gọi dài và bằng chứng quá 300 ký tự bị ép trượt. Câu làm bằng chứng **không được dùng lại lời của
  tiêu chí** (hơn nửa số từ trùng, hoặc 6 từ liền nhau giống tiêu chí, thì mục bị ép trượt dù đúng nội dung): nói cùng ý
  bằng chi tiết của bạn (tên người, con số, ngày).
- **Judge chỉ để tham khảo, không chặn bài.** Lần chấm đầu đạt thì test PASS; trượt thì chấm thêm tối đa 2 lần, đạt
  khi 2 trên 3 lần đạt. Vẫn dưới ngưỡng thì test **XFAIL** kèm báo cáo: phán quyết từng mục, lý do của mục trượt, điểm
  từng lần (xem bằng `pytest -rx`). Một lời gọi quá 110 s, Ollama lỗi giữa chừng hay hết ngân sách 140 s của test thì
  test **SKIP** kèm lý do. Model nhỏ cho điểm dao động theo câu chữ và theo tải của máy, nên chỉ các test xác định
  quyết định bài. Với `SOLUTION=1`, bài mẫu phải đạt ngưỡng + 2 và bản đối chứng phải trượt.

Tự chấm (in từng lần chấm, kết luận theo cùng luật):

```bash
uv run python -m fdesoft judge tracks/fde/modules/14-communication-stakeholders/exercises/intermediate/02-product-feedback/starter/feedback.md tracks/fde/modules/14-communication-stakeholders/exercises/intermediate/02-product-feedback/rubric.yaml
```

## Gợi ý

### Gợi ý 1

Gom theo nguyên nhân phía sản phẩm, không theo câu chữ của người gửi. Hai ticket cùng viết "không tìm thấy thông tin" có
thể có hai nguyên nhân khác nhau; đọc hết câu.

### Gợi ý 2

Vấn đề ồn nhất (nhiều ticket nhất, người gửi chức vụ cao nhất) chưa chắc là vấn đề số 1. Hỏi: ai đang bị chặn hẳn, và họ
đang trả giá bằng gì để vòng qua?

### Gợi ý 3

Đóng vòng với khách là một việc có người làm và có ngày, không phải câu "sẽ cập nhật khi có thông tin".
