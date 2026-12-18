---
title: "Change request giữa pilot: khách đòi thêm OCR"
level: intermediate
services: []
files:
  - path: starter/change-request.md
    note: Bạn điền frontmatter và viết phần thân
  - path: tests/fixtures/situation.md
    note: Email của sponsor và ghi chú của nhóm (hư cấu)
  - path: tests/fixtures/plan.yaml
    note: Kế hoạch còn lại, ước lượng việc OCR, seed và n
  - path: rubric.yaml
    note: Rubric judge dùng (đăng nguyên văn bên dưới)
  - path: tests/test_change_request.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/12-scoping-sequencing/exercises/intermediate/02-change-request -q
---

## Mục tiêu

Tuần thứ hai của pilot, sponsor viết: "tôi muốn hệ thống đọc được cả văn bản scan, để buổi nghiệm thu cho Ban Giám đốc
thấy đủ". Trả lời "được" là nhận một lời hứa không giữ được. Trả lời "không" là mất lòng người ký nghiệm thu. FDE trả lời
bằng một **change request**: yêu cầu là gì, lịch thay đổi bao nhiêu theo cùng một cách tính đã dùng cho kế hoạch, có
những phương án nào, đề xuất phương án nào, ai quyết và trước khi nào. Con số lịch trong tài liệu phải tái lập được: bộ
chấm chạy lại.

## Đề bài

Đọc `tests/fixtures/situation.md` (email của bà Trần Thu Hà, ghi chú của nhóm, điều khoản hợp đồng) và
`tests/fixtures/plan.yaml` (kế hoạch còn lại `tasks`, ước lượng OCR của nhóm `ocr_tasks`, mốc `deadline_days`, `seed`,
`n`). Tình huống, con người và số liệu đều **hư cấu**. Viết `starter/change-request.md`.

**Cách tính lịch.** Mọi con số P50/P80/P90 dùng **đúng quy tắc Monte Carlo của bài basic 01** (`01-estimate`, mục "Quy
tắc Monte Carlo"): phân phối tam giác, `seed` = 2026, `n` = 20000, hàng số ngẫu nhiên theo thứ tự việc trong danh sách
`tasks` bạn ghi. Cách làm: ghi danh sách việc của một phương án ra một tệp YAML rồi chạy `estimate.py` bạn đã viết ở bài
basic 01:

```bash
uv run python tracks/fde/modules/12-scoping-sequencing/exercises/basic/01-estimate/starter/estimate.py phuong-an.yaml
```

Bộ chấm không nhập `estimate.py` của bạn. Nó tính lại bằng `fdesoft.three_point_estimate` (cài đặt chung của bộ chấm,
cùng quy tắc, milestone m12 cũng dùng), trên **chính danh sách `tasks` trong bài của bạn**. Đổi thứ tự việc trong danh
sách là đổi con số; ghi số nào thì phải đúng với thứ tự đó. Danh sách không ước lượng được (chu trình, phụ thuộc lạ, `o`,
`m`, `p` không phải số hay sai thứ tự) thì test fail và nêu phương án cùng lý do. Khi số lệch, test chỉ báo phương án và
độ lệch, không in con số đúng.

**Frontmatter:**

| Trường | Kiểu | Quy tắc |
| --- | --- | --- |
| `request` | `{by, date, summary}` | `by` là người yêu cầu; `date` là ngày yêu cầu `YYYY-MM-DD`, bằng `as_of` của `plan.yaml`; `summary` ≥20 ký tự |
| `deadline_days` | số | Bằng `deadline_days` của `plan.yaml` |
| `baseline` | `{p50, p80, p90}` | Của `tasks` trong `plan.yaml`, đúng thứ tự trong tệp; lệch ≤0,05 so với số bộ chấm tính lại |
| `options` | danh sách ≥2, `name` không trùng | Mỗi phương án như dưới |
| `options[].tasks` | danh sách việc `{id, o, m, p, deps}` | **Toàn bộ** việc còn lại của phương án đó (không chỉ phần thêm); mỗi việc có `id` và `o`, `m`, `p` là số |
| `options[].removed` | danh sách `{id, reason}`, tuỳ chọn | `id` là một việc của `tasks` trong `plan.yaml` và không còn trong `options[].tasks`; `reason` ≥20 ký tự (không tính khoảng trắng hai đầu) |
| `options[].p50`, `p80`, `p90` | số | Của `options[].tasks`, lệch ≤0,05 |
| `options[].meets_deadline` | bool | `true` khi và chỉ khi P80 (bộ chấm tính) ≤ `deadline_days` |
| `recommended` | chuỗi | Tên một phương án |
| `decision` | `{owner, due}` | `owner` là người có quyền duyệt thay đổi phạm vi theo hợp đồng; `due` sau `request.date` và không quá 7 ngày |

**Luật nhất quán của phương án:**

- Mọi việc của `plan.yaml` (`tasks`) có mặt trong phương án, trừ việc ghi trong `removed`.
- Việc nào có id trùng với `tasks` hay `ocr_tasks` của `plan.yaml` thì giữ nguyên `o`, `m`, `p` của nhóm, và giữ mọi
  phụ thuộc đã có (được thêm phụ thuộc, không được bỏ). Việc mới (id khác) thì bạn tự ước lượng và giải thích ở phần thân.
- Ít nhất một phương án làm OCR đầy đủ (có `ocr-nap`). Phương án nào có `ocr-nap` thì phải có `ocr-eval`, và `dung-thu`
  phải phụ thuộc (trực tiếp hay gián tiếp) `ocr-eval`, theo yêu cầu của chị Vân trong ghi chú.

Tập người có quyền duyệt nằm ở `solutions/intermediate/02-change-request/key.yaml`; nó suy ra được từ điều khoản trong
`situation.md`. Chấm dựa trên tự giác.

**Phần thân** gửi sponsor: yêu cầu và quy mô vấn đề, tác động lên lịch bằng P80, phương án và cái được cái mất, điều con
số không tính tới, đề xuất, ai quyết và trước khi nào, mặc định khi không có quyết định. Phần thân ≥400 ký tự và không quá
giới hạn của judge (3.000 ký tự sau chuẩn hoá).

## Tiêu chí đạt

`test_change_request.py`, chấm xác định trước, judge sau:

- `test_request_and_deadline`: người yêu cầu, ngày, tóm tắt, `deadline_days`.
- `test_baseline_recomputed`: `baseline` khớp số bộ chấm tính lại trên `plan.yaml`.
- `test_option_tasks_consistent`: luật nhất quán ở trên; test nêu phương án và việc sai.
- `test_option_estimates_recomputed`: P50/P80/P90 của mỗi phương án khớp số bộ chấm chạy lại trên `tasks` của chính
  phương án đó; `meets_deadline` đúng.
- `test_decision_request`: `recommended` là một phương án; `decision.owner` có quyền duyệt; hạn hợp lệ.
- `test_change_request_judge`: phần thân chấm bằng LLM-judge
  local (`fdesoft.advise`, model mặc định `qwen2.5:3b`) theo rubric 6 mục (`rubric.yaml`), ngưỡng 3, **chỉ để tham
  khảo**: đạt thì PASS, dưới ngưỡng thì XFAIL kèm báo cáo, máy chậm hay
  không có Ollama thì SKIP kèm lý do. Các test xác định ở trên quyết định bài đạt hay chưa.

Rubric, nguyên văn:

| Mục | Tiêu chí |
| --- | --- |
| `trigger` | Nêu người yêu cầu thay đổi, ngày yêu cầu và một con số cho thấy vấn đề lớn cỡ nào. |
| `impact` | Nêu P80 của kế hoạch hiện tại và P80 khi làm OCR đầy đủ, bằng số ngày làm việc. |
| `tradeoff` | Nêu cái khách mất đi nếu chọn một phương án giữ được mốc nghiệm thu. |
| `estimate_limit` | Nêu một điều mà con số P80 không tính tới và hệ quả của điều đó lên kế hoạch. |
| `recommendation` | Nêu phương án đề xuất kèm lý do bằng một con số hoặc một rủi ro cụ thể. |
| `decision` | Nêu người cần quyết định, hạn chót quyết định và điều xảy ra nếu quá hạn mà chưa có quyết định. |

Cách judge chấm, giống hệt ở test và ở lệnh tự chấm bên dưới:

- Judge đọc phần thân sau frontmatter, đã chuẩn hoá: NFC, bỏ mọi khối mã rào (` ``` `…` ``` `, kể cả mermaid), gộp dòng
  trống thừa, bỏ khoảng trắng hai đầu. Phần đã chuẩn hoá phải ≥400 ký tự và không quá giới hạn ngữ cảnh của judge
  (3.000 ký tự sau chuẩn hoá; quá thì test fail và báo độ dài).
- Một mục chỉ đạt khi judge trích được một đoạn **gần nguyên văn** trong bài làm bằng chứng (20–300 ký tự, nằm trong tối
  đa 2 đoạn liền nhau, mọi con số khớp, không chép lại lời tiêu chí, không trùng bằng chứng của mục khác, không nằm trong
  đoạn nói với người chấm). Chi tiết ở mục "Judge chấm thế nào" của `setup/fde/SOFT-SKILLS.md`.
- Câu ở thì tương lai ("sẽ…") không chứng minh việc đã làm, nên đề xuất và kế hoạch viết ở thể khẳng định ("Đề xuất: …",
  "Hạn quyết định: 15/01/2027") thay vì "sẽ…". Id việc (`ocr-nap`…) để ở frontmatter; phần thân gọi việc bằng nội dung
  ("nạp 400 văn bản scan"), vì model judge nhỏ dễ lẫn mã với nội dung.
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
uv run python -m fdesoft judge tracks/fde/modules/12-scoping-sequencing/exercises/intermediate/02-change-request/starter/change-request.md tracks/fde/modules/12-scoping-sequencing/exercises/intermediate/02-change-request/rubric.yaml
```

## Gợi ý

### Gợi ý 1

Tính `baseline` trước. Nếu P80 của kế hoạch hiện tại đã sát mốc, mọi việc thêm vào đường găng đều làm lỡ mốc; việc thêm
vào một nhánh có dư thời gian thì có thể không đổi P80.

### Gợi ý 2

Phương án không chỉ là "làm" hay "không làm". Thử thu nhỏ yêu cầu sao cho phần lớn giá trị đến sớm, và hỏi: con số P80
đó giả định điều gì về số người làm?

### Gợi ý 3

Một change request không có hạn quyết định và mặc định khi quá hạn thì sẽ nằm trong hộp thư của sponsor tới tận buổi
nghiệm thu. Viết phần thân theo mục "Điểm phụ thuộc cách viết" ở trên.
