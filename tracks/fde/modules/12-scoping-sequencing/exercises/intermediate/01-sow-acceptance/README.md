---
title: "SOW phần kỹ thuật và tiêu chí nghiệm thu đo được trên quillo"
level: intermediate
services: []
files:
  - path: starter/sow.md
    note: Bạn điền frontmatter và viết phần thân
  - path: tests/fixtures/pilot-brief.md
    note: Brief pilot do đội kinh doanh soạn (hư cấu)
  - path: rubric.yaml
    note: Rubric judge dùng (đăng nguyên văn bên dưới)
  - path: tests/test_sow_acceptance.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/12-scoping-sequencing/exercises/intermediate/01-sow-acceptance -q
---

## Mục tiêu

"Hệ thống trả lời chính xác và nhanh" không nghiệm thu được: tới ngày ký, sponsor nói chưa đủ chính xác, FDE nói đã
đủ, và không ai sai. Phần kỹ thuật của SOW biến lời khách thành tiêu chí có **chỉ số, ngưỡng số, cách đo và nguồn đo
có thật**, ghi rõ ai làm gì trước ngày nào, cái gì không làm, và điều gì xảy ra khi một chỉ số trượt. Bài này viết phần
đó cho pilot quillo ở một ngân hàng, với nguồn đo là những tín hiệu quillo thật sự có.

## Đề bài

`tests/fixtures/pilot-brief.md` là brief pilot hỏi đáp quy chế cho Khối Pháp chế, Ngân hàng TMCP Phương Nam: hạ tầng
ngân hàng cấp, mốc, người liên quan, và câu khách đã nói về "thế nào là được". Ngân hàng, con người và số liệu đều
**hư cấu**. Viết `starter/sow.md`.

**Frontmatter:**

| Trường | Kiểu | Quy tắc |
| --- | --- | --- |
| `in_scope` | danh sách chuỗi | ≥3 mục, mỗi mục ≥10 ký tự |
| `out_of_scope` | danh sách chuỗi | ≥2 mục, mỗi mục ≥10 ký tự |
| `customer_provides` | danh sách `{item, owner, due}` | ≥2 mục; `item`, `owner` là chuỗi ≥3 ký tự; `due` là ngày `YYYY-MM-DD` trong khoảng 15/12/2026–29/01/2027 |
| `acceptance` | danh sách | ≥5 tiêu chí, mỗi tiêu chí là mapping dưới đây |
| `acceptance[].id` | chuỗi | Duy nhất |
| `acceptance[].metric` | chuỗi ≥10 ký tự | Tên chỉ số theo cách khách hiểu, vd. "P95 thời gian trả lời /api/ask" |
| `acceptance[].method` | một trong `eval`, `scrape`, `probe`, `drill` | Bảng dưới |
| `acceptance[].signal` | một tín hiệu mà `method` đó đo được | Bảng dưới |
| `acceptance[].comparator` | `">="` hoặc `"<="` | Theo chiều của tín hiệu (bảng dưới) |
| `acceptance[].threshold` | số | Tỉ lệ: trong (0, 1]; thời gian: > 0; số đếm: ≥ 1 |

**Cách đo và tín hiệu.** Mọi tín hiệu là thứ quillo 1.1.0 có thật (`tracks/fde/product/README.md`, mục `/metrics`) hoặc
chỉ số eval của module 09 (bài basic 01):

| `method` | Nghĩa | `signal` cho phép | Đơn vị và `comparator` |
| --- | --- | --- | --- |
| `eval` | Chạy bộ câu hỏi có nhãn qua quillo, tính chỉ số như module 09 basic 01 | `citation_precision`, `clause_recall`, `correct_refusal_rate` (`>=`); `false_refusal_rate` (`<=`) | Tỉ lệ |
| `scrape` | Đọc `/metrics` theo chu kỳ trong một khoảng thời gian | `quillo_ask_seconds` (giây, `<=`); `quillo_model_up` (tỉ lệ lần scrape bằng 1, `>=`); `quillo_requests_total` (tỉ lệ, vd. phần request lỗi 5xx, `>=` hoặc `<=`); `quillo_documents`, `quillo_chunks` (số đếm, `>=`) | Như cột trước |
| `probe` | Gọi `/healthz` theo chu kỳ | `/healthz` (tỉ lệ lần trả 200, `>=`) | Tỉ lệ |
| `drill` | Diễn tập có kịch bản, bấm giờ | `ops/restore.sh`, `ops/backup.sh` (phút, `<=`) | Phút |

**Mỗi tín hiệu đo gì** (dùng để chọn tín hiệu cho một câu khách nói):

| `signal` | Đo |
| --- | --- |
| `citation_precision` | Trong các trích dẫn hệ thống đưa ra (câu không bị từ chối), phần trỏ đúng đoạn văn bản có nhãn |
| `clause_recall` | Trong các câu hỏi có căn cứ, phần hệ thống tìm ra đúng đoạn có nhãn |
| `correct_refusal_rate` | Trong các câu hỏi **không** có căn cứ, phần hệ thống từ chối trả lời |
| `false_refusal_rate` | Trong các câu hỏi **có** căn cứ, phần hệ thống từ chối nhầm |
| `quillo_ask_seconds` | Thời gian trả lời một câu hỏi (histogram, lấy percentile như P95) |
| `quillo_model_up` | Model LLM hay embedding có đang trả lời không |
| `quillo_requests_total` | Số request theo route và mã trạng thái (tính tỉ lệ lỗi) |
| `quillo_documents`, `quillo_chunks` | Số tài liệu, số đoạn đã nạp |
| `/healthz` | Cả hệ thống (database, LLM, embedding) có trả lời không, nhìn từ bên ngoài |
| `ops/backup.sh`, `ops/restore.sh` | Thời gian sao lưu, khôi phục từ bản sao lưu |

**Cam kết đã nói phải có tiêu chí.** Một cam kết là một câu trong mục "Điều khách đã nói" của brief có **ngưỡng bằng
số** về chất lượng, tốc độ, độ sẵn sàng hay khôi phục (câu mô tả bộ câu hỏi không phải cam kết). Mỗi cam kết phải có ít
nhất một tiêu chí nghiệm thu thoả cả ba điều:

- `signal` là tín hiệu đo đúng điều câu đó nói, theo bảng trên. Câu nói về "hệ thống sống" thì `/healthz` hay
  `quillo_model_up` đều được nhận; các câu khác có đúng một tín hiệu khớp nghĩa.
- `comparator` theo chiều của tín hiệu (bảng cách đo ở trên).
- `threshold` **không lỏng hơn** con số khách nói, đổi về cùng đơn vị (9 trên 10 là 0,9; phút giữ nguyên phút).

Ánh xạ cam kết → tín hiệu nằm ở `solutions/intermediate/01-sow-acceptance/key.yaml`; chấm dựa trên tự giác, đừng mở trước
khi làm xong. Test chỉ báo số cam kết thiếu.

**Phần thân** là phần kỹ thuật của SOW: môi trường, dữ liệu nằm đâu và ai đọc được, việc của ngân hàng, ngoài phạm vi,
cách đo từng chỉ số, chuyện gì xảy ra khi một chỉ số trượt, ai ký và trong bao lâu. Phần thân ≥400 ký tự và không quá giới
hạn của judge (3.000 ký tự sau chuẩn hoá).

## Tiêu chí đạt

`test_sow_acceptance.py`, chấm xác định trước, judge sau:

- `test_scope_lists`, `test_customer_provides`: đủ mục, đúng kiểu, ngày hạn trong khoảng.
- `test_acceptance_fields`: ≥5 tiêu chí; `method`, `signal`, `comparator`, `threshold` hợp lệ theo bảng trên. Test nêu
  tiêu chí sai và lý do.
- `test_commitments_covered`: mọi cam kết khách đã nói có tiêu chí tương ứng, ngưỡng không lỏng hơn.
- `test_sow_judge`: phần thân chấm bằng LLM-judge
  local (`fdesoft.advise`, model mặc định `qwen2.5:3b`) theo rubric 6 mục (`rubric.yaml`), ngưỡng 3, **chỉ để tham
  khảo**: đạt thì PASS, dưới ngưỡng thì XFAIL kèm báo cáo, máy chậm hay
  không có Ollama thì SKIP kèm lý do. Các test xác định ở trên quyết định bài đạt hay chưa.

Rubric, nguyên văn:

| Mục | Tiêu chí |
| --- | --- |
| `environment` | Nêu cấu hình máy chủ pilot gồm số vCPU, dung lượng RAM và có GPU hay không. |
| `customer_task` | Nêu một việc phía ngân hàng phải làm, người làm và ngày hạn. |
| `exclusion` | Nêu một việc nằm ngoài phạm vi pilot kèm lý do loại nó. |
| `measurement` | Mô tả cách đo một chỉ số nghiệm thu, gồm dữ liệu hoặc công cụ đo và số lần đo hoặc thời gian đo. |
| `failure_path` | Nêu điều xảy ra khi một chỉ số không đạt ngưỡng, gồm số ngày để sửa và cách đo lại. |
| `signoff` | Nêu người ký biên bản nghiệm thu và số ngày làm việc để ký sau khi có kết quả đo. |

Cách judge chấm, giống hệt ở test và ở lệnh tự chấm bên dưới:

- Judge đọc phần thân sau frontmatter, đã chuẩn hoá: NFC, bỏ mọi khối mã rào (` ``` `…` ``` `, kể cả mermaid), gộp dòng
  trống thừa, bỏ khoảng trắng hai đầu. Phần đã chuẩn hoá phải ≥400 ký tự và không quá giới hạn ngữ cảnh của judge
  (3.000 ký tự sau chuẩn hoá; quá thì test fail và báo độ dài).
- Một mục chỉ đạt khi judge trích được một đoạn **gần nguyên văn** trong bài làm bằng chứng (20–300 ký tự, nằm trong tối
  đa 2 đoạn liền nhau, mọi con số khớp, không chép lại lời tiêu chí, không trùng bằng chứng của mục khác, không nằm trong
  đoạn nói với người chấm). Chi tiết ở mục "Judge chấm thế nào" của `setup/fde/SOFT-SKILLS.md`.
- Câu ở thì tương lai ("sẽ…") không chứng minh việc đã làm, nên đề xuất và kế hoạch viết ở thể khẳng định ("Đề xuất: …",
  "Hạn bàn giao: 28/12/2026") thay vì "sẽ…". Id tiêu chí (`trich-dan`…) để ở frontmatter; phần thân gọi chỉ số bằng nội
  dung ("tỉ lệ trích dẫn đúng"), vì model judge nhỏ dễ lẫn mã với nội dung.
- **Điểm phụ thuộc cách viết (đã đo):** model judge nhỏ tìm bằng chứng tốt hơn hẳn khi phần thân đi **theo thứ tự các
  mục rubric**, mỗi ý một đoạn ngắn **mở đầu bằng một nhãn** ("Người duyệt: …", "Khi nào bàn lại: …"). Khi dựng bài mẫu
  module 12, cùng nội dung xếp khác thứ tự rubric chỉ được 3–5/7, xếp đúng thứ tự và có nhãn được 7/7; ở module 11, chỉ
  đổi câu mở đầu của một bài mẫu đã làm điểm dao động 2–6/7. Câu làm bằng chứng cũng **không được dùng lại lời của tiêu
  chí**: hơn nửa số từ trùng với tiêu chí, hoặc 6 từ liền nhau giống tiêu chí, thì mục bị ép trượt dù đúng nội dung. Nói
  cùng ý bằng chi tiết của bạn (tên người, con số, tên việc).
- **Judge chỉ để tham khảo, không chặn bài.** Lần chấm đầu đạt thì test PASS; trượt thì chấm thêm tối đa 2 lần, đạt
  khi 2 trên 3 lần đạt. Vẫn dưới ngưỡng thì test **XFAIL** kèm báo cáo: phán quyết từng mục, lý do của mục trượt, điểm
  từng lần (xem bằng `pytest -rx`). Một lời gọi quá 110 s, Ollama lỗi giữa chừng hay hết ngân sách 140 s của test thì
  test **SKIP** kèm lý do. Model nhỏ chạy trên CPU cho điểm dao động theo câu chữ và theo tải của máy (đo ngày
  08/12/2026: cùng một bài mẫu 7/7 ở năm lần chấm, rồi 3/7 sau khi Ollama nạp lại model trong lúc máy bận), nên chỉ các
  test xác định quyết định bài. Với `SOLUTION=1`, bài mẫu phải đạt ngưỡng + 2 và bản đối chứng phải trượt, chặt như
  trước.

Tự chấm (in từng lần chấm, kết luận theo cùng luật):

```bash
uv run python -m fdesoft judge tracks/fde/modules/12-scoping-sequencing/exercises/intermediate/01-sow-acceptance/starter/sow.md tracks/fde/modules/12-scoping-sequencing/exercises/intermediate/01-sow-acceptance/rubric.yaml
```

## Gợi ý

### Gợi ý 1

Đọc từng câu trong mục "Điều khách đã nói" của brief và hỏi: con số nào, đo trên tín hiệu nào của quillo, theo chiều
nào. "Hệ thống phải sống" đo bằng cái gì gọi được từ bên ngoài, mỗi phút một lần?

### Gợi ý 2

Ngưỡng của bạn có thể chặt hơn lời khách, không được lỏng hơn. Nhưng chặt hơn là tự đặt bẫy cho mình: tiêu chí nào
không có trong lời khách thì hỏi lại khách trước khi ghi vào SOW.

### Gợi ý 3

Một tiêu chí nghiệm thu chưa xong khi chưa nói được nó đo trên dữ liệu nào, bao nhiêu lần, ai chạy, và lấy lần nào làm
kết quả. Viết phần thân theo mục "Điểm phụ thuộc cách viết" ở trên.
