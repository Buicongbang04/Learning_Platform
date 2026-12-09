---
title: "Tờ trình một trang cho CFO: số phải tính lại được"
level: intermediate
services: []
files:
  - path: starter/cfo-onepager.md
    note: Bạn điền frontmatter và viết phần thân gửi CFO
  - path: tests/fixtures/situation.md
    note: Kết quả đo, báo giá, quy định của Phòng Tài chính (hư cấu)
  - path: tests/fixtures/facts.yaml
    note: Cùng số liệu, dạng máy đọc được
  - path: rubric.yaml
    note: Rubric judge dùng (đăng nguyên văn bên dưới)
  - path: tests/test_cfo_onepager.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/13-business-roi/exercises/intermediate/02-cfo-onepager -q
---

## Mục tiêu

CFO đọc một trang và hỏi ba câu: bỏ ra bao nhiêu, bao lâu lấy lại, và nếu các anh chị đoán sai thì sao. Tờ trình tốt trả
lời cả ba bằng con số mà phòng tài chính tự tính lại được từ giả định ghi trong tờ trình. Bài này viết tờ trình xin duyệt
máy chủ cho trợ lý rà soát hợp đồng; bộ chấm chạy lại **đúng công thức ROI của bài basic 01** trên `inputs` của chính tờ
trình.

## Đề bài

Đọc `tests/fixtures/situation.md` (và `facts.yaml`, cùng số liệu). Công ty, người, báo giá và số liệu đều **hư cấu**.
Viết `starter/cfo-onepager.md`.

**Cách tính.** Mọi con số tiền dùng công thức của bài basic 01 (`01-roi`, mục "Công thức"). Ghi `inputs` ra một tệp YAML
rồi chạy `roi.py` bạn đã viết:

```bash
uv run python tracks/fde/modules/13-business-roi/exercises/basic/01-roi/starter/roi.py inputs.yaml
```

Bộ chấm không nhập `roi.py` của bạn. Nó tính lại bằng `fdesoft.roi` (cài đặt chung của bộ chấm, cùng công thức, milestone
m13 cũng dùng) trên **chính `inputs` trong bài của bạn**. `inputs` không tính được (thiếu hay thừa khoá, sai kiểu,
`years > hardware_life_years`…) thì test fail và nêu lý do. Khi số lệch, test chỉ báo trường và độ lệch, không in con số
đúng.

**Frontmatter:**

| Trường | Kiểu | Quy tắc |
| --- | --- | --- |
| `inputs` | mapping 10 khoá của bài basic 01 | `hourly_cost`, `cost_per_error`, `hardware_cost`, `hardware_life_years`, `operations_per_year`, `support_per_year`, `discount_rate`, `years` bằng đúng `facts.yaml`. `hours_saved_per_year` = `contracts_per_year × phút / 60` với số phút nằm trong khoảng đo được (`ci_low`…`ci_high`), lệch ≤0,5%. `errors_avoided_per_year` trong khoảng `low`…`high` |
| `outputs` | `{annual_benefit, annual_cost, annual_net, payback_months, npv}` | Bằng công thức chạy trên `inputs`, lệch ≤0,5% (tối thiểu 1 đồng); `payback_months` là `null` khi không hoàn vốn |
| `downside` | `{hours_saved_per_year, errors_avoided_per_year, npv, payback_months}` | Trường hợp xấu: giờ tiết kiệm theo `ci_low` (lệch ≤0,5%), lỗi tránh được bằng `low`; `npv`, `payback_months` bằng công thức chạy trên `inputs` với hai khoá đó thay vào, lệch ≤0,5% |
| `decision` | `{owner, due, amount}` | `owner` là người có quyền duyệt khoản chi này theo quy định trong `situation.md`; `due` là ngày `YYYY-MM-DD` sau `as_of` và không muộn hơn buổi duyệt gần nhất (`approval_meeting`); `amount` bằng `inputs.hardware_cost` |

Tập người có quyền duyệt nằm ở `solutions/intermediate/02-cfo-onepager/key.yaml`; nó suy ra được từ quy định trong
`situation.md`. Chấm dựa trên tự giác.

**Phần thân** là tờ trình một trang gửi CFO: đề nghị ở đoạn đầu, lợi ích và cách tính, hoàn vốn và NPV, trường hợp xấu,
chi phí chạy, giả định quan trọng nhất và cách theo dõi, người duyệt và hạn. Phần thân ≥400 ký tự và không quá giới hạn
của judge (3.000 ký tự sau chuẩn hoá); một trang thật thường dưới 2.500 ký tự.

**Con số bắt buộc trong phần thân** (kiểm xác định, so trên phần thân đã chuẩn hoá và gộp khoảng trắng, theo đúng cách
viết sau, lấy từ frontmatter của chính bài):

- tiền đầu tư `inputs.hardware_cost` và NPV `outputs.npv`: số triệu đồng làm tròn tới đơn vị, giá trị tuyệt đối, dấu
  chấm ngăn hàng nghìn, theo sau là chữ "triệu" (620.000.000 viết "620 triệu"; NPV âm 1.259.725.310 viết "1.260 triệu",
  phần thân tự nói là âm);
- hoàn vốn `outputs.payback_months`: một chữ số thập phân, dấu phẩy, theo sau là " tháng" (18,33 viết "18,3 tháng");
  `null` thì phải có cụm "không hoàn vốn";
- hạn duyệt `decision.due` dạng `DD/MM/YYYY`.

## Tiêu chí đạt

`test_cfo_onepager.py`, chấm xác định trước, judge sau:

- `test_inputs_from_facts`: `inputs` lấy đúng số liệu, giờ tiết kiệm và lỗi tránh được nằm trong khoảng đo được.
- `test_outputs_recomputed`: `outputs` khớp công thức chạy lại trên `inputs`.
- `test_downside_recomputed`: trường hợp xấu dùng đúng cận dưới và khớp công thức.
- `test_decision`: người duyệt, hạn, khoản tiền.
- `test_body_states_key_numbers`: phần thân nêu đủ bốn con số bắt buộc ở trên; test nêu con số còn thiếu (theo tên
  trường), không in giá trị.
- `test_cfo_onepager_judge`: phần thân chấm bằng LLM-judge
  local (`fdesoft.advise`, model mặc định `qwen2.5:3b`) theo rubric 6 mục (`rubric.yaml`), ngưỡng 3, **chỉ để tham
  khảo**: đạt thì PASS, dưới ngưỡng thì XFAIL kèm báo cáo, máy chậm hay
  không có Ollama thì SKIP kèm lý do. Các test xác định ở trên quyết định bài đạt hay chưa.

Rubric, nguyên văn:

| Mục | Tiêu chí |
| --- | --- |
| `ask` | Đoạn đầu nêu số tiền cụ thể xin duyệt và thứ được mua bằng số tiền đó. |
| `benefit` | Nêu lợi ích mỗi năm bằng tiền, kèm phép tính ra số giờ tiết kiệm từ số hợp đồng và số phút mỗi hợp đồng. |
| `return` | Nêu số tháng hoàn vốn, giá trị NPV bằng tiền và tỉ lệ phần trăm chiết khấu đã dùng. |
| `downside` | Nêu NPV hoặc số tháng hoàn vốn khi số phút tiết kiệm ở mức thấp nhất đo được, kèm số phút đó. |
| `assumption` | Nêu một giả định có con số mà nếu sai thì NPV giảm mạnh, và ai theo dõi giả định đó vào lúc nào. |
| `decision` | Nêu tên người duyệt, ngày duyệt cụ thể và hậu quả cụ thể nếu lỡ ngày đó. |

Cách judge chấm, giống hệt ở test và ở lệnh tự chấm bên dưới:

- Judge đọc phần thân sau frontmatter, đã chuẩn hoá: NFC, bỏ mọi khối mã rào (` ``` `…` ``` `, kể cả mermaid), gộp dòng
  trống thừa, bỏ khoảng trắng hai đầu. Phần đã chuẩn hoá phải ≥400 ký tự và không quá giới hạn ngữ cảnh của judge
  (3.000 ký tự sau chuẩn hoá; quá thì test fail và báo độ dài).
- Một mục chỉ đạt khi judge trích được một đoạn **gần nguyên văn** trong bài làm bằng chứng (20–300 ký tự, nằm trong tối
  đa 2 đoạn liền nhau, mọi con số khớp, không chép lại lời tiêu chí, không trùng bằng chứng của mục khác, không nằm trong
  đoạn nói với người chấm). Chi tiết ở mục "Judge chấm thế nào" của `setup/fde/SOFT-SKILLS.md`.
- Câu ở thì tương lai ("sẽ…") không chứng minh việc đã làm, nên đề nghị và kế hoạch viết ở thể khẳng định ("Đề nghị:
  duyệt …", "Hạn: <ngày>") thay vì "sẽ…". Tên khoá (`hours_saved_per_year`…) để ở frontmatter; phần thân nói bằng
  lời ("giờ công tiết kiệm mỗi năm"), vì model judge nhỏ dễ lẫn mã với nội dung.
- **Điểm phụ thuộc cách viết (đã đo):** model judge nhỏ tìm bằng chứng tốt hơn hẳn khi phần thân đi **theo thứ tự các
  mục rubric**, mỗi ý một đoạn ngắn **mở đầu bằng một nhãn** ("Đề nghị: …", "Trường hợp xấu: …"). Khi dựng bài mẫu bài
  này, đoạn cuối gộp người duyệt với hậu quả thành một đoạn dài làm model lặp mãi mục cuối tới hết thời gian; tách thành
  hai đoạn có nhãn ("Người duyệt và hạn: …", "Nếu lỡ buổi họp đó: …") thì hết. Model chép nguyên đoạn làm bằng chứng,
  nên đoạn dài làm lời gọi dài (bài mẫu có đoạn 3–4 dòng mất 90–110 s mỗi lần chấm trên máy bận) và bằng chứng quá 300
  ký tự bị ép trượt: mỗi đoạn nên 1–2 câu. Ở module 12, cùng nội dung xếp khác thứ tự rubric chỉ được 3–5/7, xếp đúng
  thứ tự và có nhãn được 7/7. Câu làm bằng chứng cũng **không được dùng lại lời của tiêu chí**: hơn nửa số từ trùng với
  tiêu chí, hoặc 6 từ liền nhau giống tiêu chí, thì mục bị ép trượt dù đúng nội dung. Nói cùng ý bằng chi tiết của bạn
  (tên người, con số, ngày).
- **Judge chỉ để tham khảo, không chặn bài.** Lần chấm đầu đạt thì test PASS; trượt thì chấm thêm tối đa 2 lần, đạt
  khi 2 trên 3 lần đạt. Vẫn dưới ngưỡng thì test **XFAIL** kèm báo cáo: phán quyết từng mục, lý do của mục trượt, điểm
  từng lần (xem bằng `pytest -rx`). Một lời gọi quá 110 s, Ollama lỗi giữa chừng hay hết ngân sách 140 s của test thì
  test **SKIP** kèm lý do. Model nhỏ chạy trên CPU cho điểm dao động theo câu chữ và theo tải của máy (đo ngày
  08/12/2026: cùng một bài mẫu 7/7 ở năm lần chấm, rồi 3/7 sau khi Ollama nạp lại model trong lúc máy bận), nên chỉ các
  test xác định quyết định bài. Với `SOLUTION=1`, bài mẫu phải đạt ngưỡng + 2 và bản đối chứng phải trượt, chặt như
  trước.

Tự chấm (in từng lần chấm, kết luận theo cùng luật):

```bash
uv run python -m fdesoft judge tracks/fde/modules/13-business-roi/exercises/intermediate/02-cfo-onepager/starter/cfo-onepager.md tracks/fde/modules/13-business-roi/exercises/intermediate/02-cfo-onepager/rubric.yaml
```

## Gợi ý

### Gợi ý 1

Tính `downside` trước khi viết chữ nào. Nếu trường hợp xấu cho NPV âm, tờ trình phải nói điều đó ở trang này, không để
CFO tự tìm ra.

### Gợi ý 2

Từ trường hợp xấu và trường hợp giữa, tìm số phút tiết kiệm mỗi hợp đồng mà tại đó NPV 3 năm bằng 0. Con số đó cho CFO
một ngưỡng để theo dõi sau khi duyệt.

### Gợi ý 3

Đọc kỹ các mốc ngày trong `situation.md`. "Không duyệt" không có nghĩa là mọi thứ giữ nguyên.
