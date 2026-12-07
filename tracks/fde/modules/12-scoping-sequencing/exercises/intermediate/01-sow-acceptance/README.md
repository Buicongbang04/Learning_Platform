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
| `customer_provides` | danh sách `{item, owner, due}` | ≥2 mục; `item`, `owner` là chuỗi; `due` là ngày `YYYY-MM-DD` trong khoảng 15/12/2026–29/01/2027 |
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

**Cam kết đã nói phải có tiêu chí.** Trong brief, khách đã nói ra một số con số. Mỗi cam kết đó phải có ít nhất một tiêu
chí nghiệm thu với đúng tín hiệu đo nó, đúng `comparator`, và ngưỡng **không lỏng hơn** điều khách nói. Ánh xạ cam kết →
tín hiệu nằm ở `solutions/intermediate/01-sow-acceptance/key.yaml`; chấm dựa trên tự giác, đừng mở trước khi làm xong.
Test chỉ báo số cam kết thiếu.

**Phần thân** là phần kỹ thuật của SOW: môi trường, dữ liệu nằm đâu và ai đọc được, việc của ngân hàng, ngoài phạm vi,
cách đo từng chỉ số, chuyện gì xảy ra khi một chỉ số trượt, ai ký và trong bao lâu. Phần thân ≥400 ký tự và không quá giới
hạn của judge (khoảng 5.700 ký tự với rubric này).

## Tiêu chí đạt

`test_sow_acceptance.py`, chấm xác định trước, judge sau:

- `test_scope_lists`, `test_customer_provides`: đủ mục, đúng kiểu, ngày hạn trong khoảng.
- `test_acceptance_fields`: ≥5 tiêu chí; `method`, `signal`, `comparator`, `threshold` hợp lệ theo bảng trên. Test nêu
  tiêu chí sai và lý do.
- `test_commitments_covered`: mọi cam kết khách đã nói có tiêu chí tương ứng, ngưỡng không lỏng hơn.
- `test_sow_judge`: phần thân đạt ít nhất 4 trên 7 mục của rubric (`rubric.yaml`), chấm bằng LLM-judge local
  (`fdesoft.judge`, model mặc định `qwen2.5:3b`). Không có Ollama hay model thì test skip kèm lệnh `ollama pull`; phần
  xác định vẫn chấm.

Rubric, nguyên văn:

| Mục | Tiêu chí |
| --- | --- |
| `environment` | Nêu cấu hình máy chủ pilot gồm số vCPU, dung lượng RAM và có GPU hay không. |
| `data_location` | Nêu nơi lưu tài liệu của ngân hàng trong pilot và nhóm người được đọc chúng. |
| `customer_task` | Nêu một việc phía ngân hàng phải làm, người làm và ngày hạn. |
| `exclusion` | Nêu một việc nằm ngoài phạm vi pilot kèm lý do loại nó. |
| `measurement` | Mô tả cách đo một chỉ số nghiệm thu, gồm dữ liệu hoặc công cụ đo và số lần đo hoặc thời gian đo. |
| `failure_path` | Nêu điều xảy ra khi một chỉ số không đạt ngưỡng, gồm số ngày để sửa và cách đo lại. |
| `signoff` | Nêu người ký biên bản nghiệm thu và số ngày làm việc để ký sau khi có kết quả đo. |

Cách judge chấm, giống hệt ở test và ở lệnh tự chấm bên dưới:

- Judge đọc phần thân sau frontmatter, đã chuẩn hoá: NFC, bỏ mọi khối mã rào (` ``` `…` ``` `, kể cả mermaid), gộp dòng
  trống thừa, bỏ khoảng trắng hai đầu. Phần đã chuẩn hoá phải ≥400 ký tự và không quá giới hạn ngữ cảnh của judge
  (khoảng 5.700 ký tự với rubric này; quá thì test fail và báo độ dài).
- Một mục chỉ đạt khi judge trích được một đoạn **gần nguyên văn** trong bài làm bằng chứng (20–600 ký tự, nằm trong tối
  đa 2 đoạn liền nhau, mọi con số khớp, không chép lại lời tiêu chí, không trùng bằng chứng của mục khác, không nằm trong
  đoạn nói với người chấm). Chi tiết ở mục "Judge chấm thế nào" của `setup/fde/SOFT-SKILLS.md`.
- Câu ở thì tương lai ("sẽ…") không chứng minh việc đã làm, nên đề xuất và kế hoạch viết ở thể khẳng định ("Đề xuất: …",
  "Hạn bàn giao: 28/12/2026") thay vì "sẽ…". Id tiêu chí (`trich-dan`…) để ở frontmatter; phần thân gọi chỉ số bằng nội
  dung ("tỉ lệ trích dẫn đúng"), vì model judge nhỏ dễ lẫn mã với nội dung.
- **Chấm lại khi trượt:** lần chấm đầu đạt thì đạt; trượt thì chấm thêm tối đa 2 lần và đạt khi 2 trên 3 lần đạt. Model
  nhỏ cho điểm dao động theo câu chữ; luật này bớt trượt oan nhưng không biến bài yếu thành đạt. Các lần chấm của một
  test có chung ngân sách 250 s; không đủ thời gian cho lần kế tiếp thì test fail và nói rõ.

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
kết quả. Viết mỗi ý một đoạn ngắn, theo thứ tự các mục rubric.
