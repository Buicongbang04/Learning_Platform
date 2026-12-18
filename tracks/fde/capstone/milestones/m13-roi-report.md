# M13: Báo cáo ROI từ số đo thật

## Mục tiêu

Scoping doc M12 đã qua tay sponsor. Phòng Tài chính hỏi tiếp: "Bỏ ra bao nhiêu, bao lâu lấy lại, ba năm được bao
nhiêu?" Bạn có trong tay hai loại số. Loại thứ nhất là **số đo thật** trong repo: chất lượng câu trả lời của quillo
(`reports/eval-m09.md`) và tốc độ model trên máy khách (`reports/sizing.md`). Loại thứ hai là **giả định**: khối lượng
hợp đồng (M11 còn để mở: lượt 1 nói 50–100, lượt 5 nói 180), số phút tiết kiệm, chi phí một giờ luật sư, giá phần cứng.

Milestone này viết **báo cáo ROI** mà mọi con số đều truy được: đầu vào nào là số đo thì trỏ vào khoá frontmatter của
báo cáo có thật, đầu vào nào là giả định thì ghi rõ là giả định và vì sao. Bộ chấm tính lại kết quả và bảng độ nhạy từ
chính đầu vào của bạn. Phần thân nói thật với CFO: số eval M09 thấp thì lợi ích chưa được chứng minh, kịch bản xấu ra
sao, cái gì chưa cộng vào.

Dựa trên [module 13](../../modules/13-business-roi/README.md): mô hình ROI (bài basic 01), one-pager cho CFO
(intermediate 02), phân tích độ nhạy (advanced 01), rủi ro khi tuyên bố "AI tiết kiệm X%" (advanced 02).

## Cài đặt

Không cần VM. Phần chấm xác định chỉ đọc tệp trong repo capstone; judge cần Ollama phía host như M11–M12
([setup/fde/SOFT-SKILLS.md](../../../../setup/fde/SOFT-SKILLS.md), `ollama pull qwen2.5:3b`). Repo phải còn
`reports/eval-m09.md` của M09 và `reports/sizing.md` của M05.

## Việc cần làm

Viết `reports/roi.md`. Frontmatter:

| Trường | Kiểu | Quy tắc |
| --- | --- | --- |
| `inputs` | mapping | **Đúng** 11 khoá thô ở bảng dưới, không thiếu, không thừa |
| `sources` | mapping | Đúng 11 khoá như `inputs`; mỗi giá trị là nguồn của đầu vào cùng tên (dạng ở dưới) |
| `from_m09` | mapping | Đúng hai khoá `citation_precision`, `clause_recall`; mỗi giá trị **bằng** khoá cùng tên trong frontmatter `reports/eval-m09.md` của repo |
| `from_m05` | mapping | Đúng hai khoá `model` (chuỗi), `tokens_per_s` (số); mỗi giá trị **bằng** khoá cùng tên trong frontmatter `reports/sizing.md` |
| `outputs` | mapping | Đúng 5 khoá `annual_benefit`, `annual_cost`, `annual_net`, `payback_months`, `npv` (cùng tên với bài basic 01 module 13; `npv` là NPV trên `inputs.years` năm, không đặt tên `npv_3y`). `payback_months` là `null` khi không bao giờ hoàn vốn |
| `sensitivity` | danh sách ≥2 dòng | Mỗi dòng đúng 5 khoá `{input, low, high, npv_low, npv_high}` (quy tắc ở dưới) |

**Đầu vào thô.** Tiền dùng một đơn vị bất kỳ (đồng, USD…), miễn mọi khoá tiền cùng đơn vị. "Số" là `int` hoặc `float`
hữu hạn, không phải `bool` hay chuỗi. Viết số dạng thường (`211151603`, `0.12`): PyYAML đọc `2.11e8` (không có dấu chấm
trước `e`) là chuỗi.

| Khoá | Kiểu | Ý nghĩa |
| --- | --- | --- |
| `contracts_per_month` | số ≥ 0 | Số hợp đồng cần rà soát mỗi tháng |
| `minutes_saved_per_contract` | số ≥ 0 | Số phút luật sư tiết kiệm cho mỗi hợp đồng nhờ quillo |
| `hourly_cost` | số ≥ 0 | Chi phí đầy đủ của một giờ công |
| `errors_avoided_per_year` | số ≥ 0 | Số lỗi tránh được mỗi năm |
| `cost_per_error` | số ≥ 0 | Chi phí trung bình của một lỗi |
| `hardware_cost` | số ≥ 0 | Tiền phần cứng, chi một lần ở năm 0 |
| `hardware_life_years` | số nguyên 1–10 | Số năm khấu hao phần cứng |
| `operations_per_year` | số ≥ 0 | Vận hành mỗi năm |
| `support_per_year` | số ≥ 0 | Hỗ trợ mỗi năm |
| `discount_rate` | số, 0 ≤ r < 1 | Lãi suất chiết khấu năm (0,12 là 12%) |
| `years` | số nguyên, đúng **3** | Số năm của mô hình; phải ≤ `hardware_life_years` |

**Công thức.** Bộ chấm tính một khoá dẫn xuất rồi chuyển 9 khoá còn lại (trừ `contracts_per_month`,
`minutes_saved_per_contract`) nguyên vẹn sang hàm `fdesoft.roi`, cài đặt đúng công thức của
[bài basic 01 module 13](../../modules/13-business-roi/exercises/basic/01-roi/README.md):

```text
hours_saved_per_year = contracts_per_month × 12 × minutes_saved_per_contract / 60
running = operations_per_year + support_per_year
annual_benefit = hours_saved_per_year × hourly_cost + errors_avoided_per_year × cost_per_error
annual_cost = hardware_cost / hardware_life_years + running
annual_net = annual_benefit − annual_cost
cash = annual_benefit − running
payback_months = 12 × hardware_cost / cash khi cash > 0 (không có phần cứng thì 0), không thì null
npv = −hardware_cost + Σ_{t=1..years} cash / (1 + discount_rate)^t
```

Đầu vào sai theo quy tắc kiểm của bài basic 01 (khoá tiền âm, `discount_rate ≥ 1`, `hardware_life_years` không phải số
nguyên, `years > hardware_life_years`…) làm test FAIL kèm tên khoá. Lời giải `roi.py` của bạn ở bài basic 01 ra đúng số
này khi đưa vào khoá dẫn xuất.

**Nguồn của đầu vào** (`sources.<khoá>`), một trong hai dạng:

- `reports/<tên>.md#<khoá frontmatter>`, vd. `reports/sizing.md#tokens_per_s`: đầu vào lấy từ một số đo. Tệp phải là
  một báo cáo Markdown nằm thẳng trong `reports/` của repo (không thư mục con, không liên kết tới tệp ở chỗ khác, không
  phải chính `reports/roi.md`); khoá có thể lồng dạng `a.b`; giá trị ở khoá phải là số và lệch đầu vào không quá
  `max(0,5%, 0,5)` với khoá tiền, `max(0,5%, 0,01)` với khoá khác. Ghi chú hay tệp nháp ngoài `reports/` không tính là
  số đo.
- Chuỗi bắt đầu bằng `giả định:` rồi ít nhất 20 ký tự nói số đó từ đâu ra và sẽ đo ở đâu, vd. `"giả định: lượt 5 nói
  180, lượt 1 nói 50 đến 100; câu hỏi mở của M11"`. Số khách nói miệng, ước lượng của bạn hay số Phòng Tài chính đưa đều
  là giả định cho tới khi có tệp đo.

**Bảng độ nhạy.** Mỗi dòng đổi **đúng một** đầu vào thô, giữ nguyên mọi đầu vào khác:

- `input` là một khoá của `inputs` (khoá thô, không phải `hours_saved_per_year`), trừ `years` (cố định là 3), mỗi khoá
  tối đa một dòng.
- `low < high` là hai giá trị thử của đầu vào đó, và giá trị gốc trong `inputs` nằm trong `[low, high]` (được bằng một
  đầu). Cả hai giá trị phải hợp lệ theo quy tắc kiểm ở trên.
- `npv_low`, `npv_high` là `npv` tính lại khi đầu vào đó bằng `low`, `high`, lệch không quá 0,5%.
- Không có kiểm thứ tự riêng: vì giá trị gốc nằm trong `[low, high]` và `npv_low`, `npv_high` phải khớp số tính lại, với
  đầu vào mà NPV đơn điệu thì thứ tự tự đúng (tăng `contracts_per_month`, `minutes_saved_per_contract`, `hourly_cost`,
  `errors_avoided_per_year`, `cost_per_error` thì `npv_low ≤ npv ≤ npv_high`; tăng `hardware_cost`,
  `operations_per_year`, `support_per_year`, và `discount_rate` khi `cash > 0`, thì `npv_high ≤ npv ≤ npv_low`).
- Ít nhất một dòng thoả cả ba điều: `input` là một trong 9 khoá vừa kể (không tính `hardware_life_years`, vì NPV không
  phụ thuộc nó); nguồn của khoá đó là `giả định:`; NPV tính lại ở `low` và ở `high` khác nhau (lệch hơn 0,5). Số chưa đo
  là số cần biết NPV nhạy tới đâu.

Số tiền (`annual_benefit`, `annual_cost`, `annual_net`, `npv`, `npv_low`, `npv_high`) đạt khi `|số của bạn − số tính
lại| ≤ max(0,5% × |số tính lại|, 0,5)`; `payback_months` đạt khi lệch ≤ `max(0,5% × số tính lại, 0,01)`, và phải là
`null` đúng khi bộ chấm tính ra không hoàn vốn. Làm tròn tiền tới đơn vị gần nhất và tháng tới 2 chữ số thập phân luôn
đạt, kể cả khi NPV sát 0. M14 chép `npv`, `payback_months` sang exec summary, nên `payback_months` có thể là `null` ở
cả hai nơi.

**Phần thân** (sau frontmatter) là báo cáo gửi sponsor và Phòng Tài chính: giả định nào, số eval nói gì về lợi ích, NPV và
hoàn vốn, kịch bản xấu, lợi ích nào chưa cộng, đo lại khi nào. Phần thân ≥400 ký tự và không dài quá giới hạn của judge
(3.000 ký tự sau chuẩn hoá).

## Kết quả nộp

`reports/roi.md` trong repo capstone (cùng `reports/eval-m09.md`, `reports/sizing.md` và các tệp mà `sources` trỏ tới).

```bash
uv run pytest tracks/fde/capstone/tests/test_m13.py -q -rs     # phần xác định < 2 s; judge 15–140 s tuỳ máy
uv run python -m fdesoft judge <repo capstone của bạn>/reports/roi.md tracks/fde/capstone/tests/rubrics/m13.yaml
```

## Tiêu chí đạt

`tests/test_m13.py` chấm xác định trước, judge sau:

- [ ] `test_m13_inputs_traceable`: `inputs` đúng 11 khoá, `years` là 3; mỗi khoá có nguồn trong `sources` đúng một trong
  hai dạng ở trên; `from_m09`, `from_m05` đúng kiểu và bằng đúng giá trị trong `reports/eval-m09.md`, `reports/sizing.md` của repo.
- [ ] `test_m13_outputs_recomputed`: 5 khoá của `outputs` khớp số bộ chấm tính lại từ `inputs` (sai số ở trên).
- [ ] `test_m13_sensitivity_consistent`: ≥2 dòng; không có `years`; mỗi dòng tính lại khớp khi chỉ đổi đúng đầu vào đó;
  có dòng cho một giả định mà NPV thật sự đổi.
- [ ] `test_m13_judge`: phần thân chấm bằng LLM-judge local (`fdesoft.advise`, model mặc định `qwen2.5:3b`) theo rubric 6
  mục (`tracks/fde/capstone/tests/rubrics/m13.yaml`), ngưỡng 3, **chỉ để tham khảo**: đạt thì PASS, dưới ngưỡng thì XFAIL
  kèm báo cáo, máy chậm hay không có Ollama thì SKIP kèm lý do. Các test xác định ở trên quyết định milestone đạt hay
  chưa.
- [ ] `test_m13_judge_bad_control`: chỉ chạy với `SOLUTION=1`, kiểm chính bộ chấm (bản đối chứng phóng đại phải trượt).

Rubric, nguyên văn:

| Mục | Tiêu chí |
| --- | --- |
| `assumption` | Nêu một giả định chính về khối lượng hợp đồng hoặc số phút tiết kiệm, kèm nguồn và chỗ số đó chưa chắc. |
| `eval_limits` | Nêu một con số chất lượng đo ở M09 (trích dẫn đúng hoặc độ phủ điều khoản) và điều con số đó làm yếu đi trong phần lợi ích. |
| `headline` | Nêu NPV và thời gian hoàn vốn bằng con số, kèm lãi suất chiết khấu hoặc số năm của mô hình. |
| `downside` | Nêu một kịch bản xấu bằng con số đầu vào cụ thể và NPV hoặc hoàn vốn trong kịch bản đó. |
| `not_counted` | Nêu một lợi ích không được cộng vào con số, kèm lý do chưa tính. |
| `remeasure` | Nêu khi nào và bằng cách nào đo lại số giả định, kèm người hoặc bộ phận chịu trách nhiệm. |

Cách judge chấm, giống hệt ở test và ở lệnh tự chấm:

- Judge đọc phần thân sau frontmatter, đã chuẩn hoá: NFC, bỏ mọi khối mã rào (` ``` `…` ``` `, kể cả mermaid), gộp dòng
  trống thừa, bỏ khoảng trắng hai đầu. Phần đã chuẩn hoá phải ≥400 ký tự và ≤3.000 ký tự (quá thì test fail và báo độ
  dài).
- Một mục chỉ đạt khi judge trích được một đoạn **gần nguyên văn** trong bài làm bằng chứng (20–300 ký tự, nằm trong tối
  đa 2 đoạn liền nhau, mọi con số khớp, không chép lại lời tiêu chí, không trùng bằng chứng của mục khác, không nằm trong
  đoạn nói với người chấm). Chi tiết ở mục "Judge chấm thế nào" của `setup/fde/SOFT-SKILLS.md`.
- Model judge nhỏ tìm bằng chứng tốt hơn khi phần thân đi **theo thứ tự các mục rubric**, mỗi ý một đoạn ngắn 1–2 câu
  **mở đầu bằng một nhãn** ("Giả định khối lượng: …", "Trường hợp xấu: …"). Câu làm bằng chứng không dùng lại lời của
  tiêu chí (hơn nửa số từ trùng, hoặc 6 từ liền nhau giống tiêu chí, thì mục bị ép trượt): nói cùng ý bằng số và chi tiết
  của bạn.
- **Judge chỉ để tham khảo, không chặn milestone.** Lần chấm đầu đạt thì PASS; trượt thì chấm thêm tối đa 2 lần, đạt khi
  2 trên 3 lần đạt. Vẫn dưới ngưỡng thì XFAIL kèm phán quyết từng mục và điểm từng lần (xem bằng `pytest -rx`). Một lời
  gọi quá 110 s, Ollama lỗi giữa chừng hay hết ngân sách 140 s của test thì SKIP kèm lý do. Với `SOLUTION=1`, bài mẫu phải
  đạt ngưỡng + 2 (5/6) và bản đối chứng phải trượt.

Chưa đặt `FDE_CAPSTONE_DIR` thì mọi test skip. Repo thiếu `reports/roi.md`, `reports/eval-m09.md`, `reports/sizing.md`
hay tệp mà `sources` trỏ tới thì FAIL kèm tên tệp còn thiếu; frontmatter sai kiểu thì FAIL kèm trường sai, không ERROR.
