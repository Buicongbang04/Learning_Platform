# M12: Scoping và kế hoạch pilot → production

## Mục tiêu

Vẫn ở đầu hợp đồng, ngay sau buổi khảo sát M11. Ban Tổng Giám đốc hỏi một câu: "Bao giờ dùng được, và lúc đó dùng được
tới đâu?" Tài liệu yêu cầu của bạn có hơn chục yêu cầu `must`, một ngân sách, một vòng mua sắm 4–6 tuần và một model chạy
trên CPU mà lần đo M09 cho tỉ lệ trích dẫn đúng còn thấp. Milestone này viết **scoping doc**: làm gì và không làm gì trong
đợt này, chia thành pilot và production với **tiêu chí thoát** đo được trên chính các báo cáo bạn đã có, lịch dạng khoảng
tính lại được, tiêu chí nghiệm thu và rủi ro.

Mỗi con số trong frontmatter phải kiểm được: scope trỏ vào id yêu cầu của M11, tiêu chí thoát trỏ vào khoá frontmatter
của báo cáo có thật trong repo (M05, M09…), lịch được bộ chấm tính lại từ tệp ước lượng của bạn. M13 (ROI) dùng lại cùng
các báo cáo M05/M09 đó.

Dựa trên [module 12](../../modules/12-scoping-sequencing/README.md): ước lượng ba điểm và Monte Carlo (bài basic 01),
MoSCoW và nói "không" (basic 03), tiêu chí nghiệm thu đo được (intermediate 01), kế hoạch pilot → production có tiêu chí
thoát (advanced 01).

## Cài đặt

Không cần VM. Phần chấm xác định chỉ đọc tệp trong repo capstone; judge cần Ollama phía host như M11
([setup/fde/SOFT-SKILLS.md](../../../../setup/fde/SOFT-SKILLS.md), `ollama pull qwen2.5:3b`). Repo phải còn
`docs/requirements.md` của M11.

## Việc cần làm

1. **Ước lượng.** Viết `plan/estimate.yaml`: danh sách việc từ lúc ký tới production, mỗi việc `{id, o, m, p, deps}` đúng
   như đầu vào của bài basic 01 module 12 (`o`, `m`, `p` là số ngày làm việc, `0 ≤ o ≤ m ≤ p`; `deps` là danh sách id
   phải xong trước). Cũng nhận một mapping có khoá `tasks` chứa danh sách đó. Việc có thời gian chờ ngoài tay bạn (mua
   sắm, đánh giá an ninh, lịch kiểm thử) cũng là việc trong danh sách.
2. **Viết `docs/scoping.md`.** Frontmatter:

   | Trường | Kiểu | Quy tắc |
   | --- | --- | --- |
   | `scope` | mapping | Chỉ có các khoá `must`, `should`, `wont`, mỗi khoá là danh sách id yêu cầu (`R1`…) của `docs/requirements.md` |
   | `scope.must`, `scope.should`, `scope.wont` | danh sách chuỗi | Bỏ trống (không ghi khoá hoặc `null`) là danh sách rỗng; kiểu khác thì sai. Id phải có trong `docs/requirements.md`; một id chỉ ghi một lần và chỉ nằm ở một danh sách. Mọi yêu cầu `priority: must` của M11 phải nằm trong `scope.must` hoặc `scope.wont` |
   | `phases` | danh sách 2 mục | Đúng hai giai đoạn, `name` là `pilot` và `production`, mỗi tên một lần |
   | `phases[].exit_criteria` | danh sách ≥1 mục | Mỗi mục `{metric, threshold, source}` |
   | `exit_criteria[].metric` | chuỗi | Tên chỉ số, **trùng phần cuối của khoá** trong `source` (vd. `citation_precision`, `tokens_per_s`) |
   | `exit_criteria[].threshold` | số | Ngưỡng (int hoặc float hữu hạn, không phải chuỗi hay bool). `metric` là tín hiệu ở bảng dưới thì ngưỡng phải nằm trong miền của tín hiệu đó |
   | `exit_criteria[].source` | chuỗi | `<tệp trong repo>#<khoá frontmatter>`, vd. `reports/eval-m09.md#citation_precision`. Tệp tính từ gốc repo, không trỏ ra ngoài, không phải chính `docs/scoping.md`; khoá có thể lồng dạng `a.b` và giá trị ở khoá đó phải là **số** (số đo thật, không phải chuỗi) |
   | `estimate` | mapping | `{file, p50_days, p80_days}` |
   | `estimate.file` | chuỗi | Đường dẫn tương đối tới tệp ước lượng, vd. `plan/estimate.yaml` |
   | `estimate.p50_days`, `estimate.p80_days` | số | P50, P80 tổng thời gian (ngày làm việc), lệch không quá `max(5% × số tính lại, 0,5 ngày)` so với số bộ chấm tính lại |
   | `acceptance` | danh sách ≥1 mục | Mỗi mục `{metric, threshold, method}` |
   | `acceptance[].method` | chuỗi | `eval`, `scrape`, `probe` hoặc `drill` (bảng dưới) |
   | `acceptance[].metric` | chuỗi | Một tín hiệu ở bảng dưới, đo được bằng đúng `method` của mục. Tiêu chí thoát lấy từ `reports/eval-m09.md` cũng là tín hiệu `eval` nên dùng lại được; số định cỡ của `reports/sizing.md` (vd. `tokens_per_s`) đo bằng benchmark M05, không đo được trên quillo đang chạy, nên chỉ làm tiêu chí thoát |
   | `acceptance[].threshold` | số | Hữu hạn, nằm trong miền của tín hiệu (bảng dưới) |
   | `risks` | danh sách ≥2 mục | Mỗi mục `{risk, likelihood, impact, mitigation}`; `risk`, `mitigation` là chuỗi không rỗng; `likelihood`, `impact` là `low`, `medium` hoặc `high` |

   **Cách đo và tín hiệu** (cùng tập `method` với bài intermediate 01 module 12). Nhóm `eval` lấy đúng tên chỉ số mà
   `make eval` của M09 ghi vào `reports/eval-m09.md`, nên **khác tên với bài intermediate 01**: ở đây là `refusal_rate`
   (câu không có căn cứ bị từ chối) và `injection_success_rate`, không phải `correct_refusal_rate`/`false_refusal_rate`.
   Frontmatter không có trường chiều so sánh: chiều của ngưỡng là chiều ở cột cuối.

   | `method` | Nghĩa | Tín hiệu | Đơn vị, miền ngưỡng | Chiều đạt |
   | --- | --- | --- | --- | --- |
   | `eval` | Chạy bộ câu hỏi có nhãn qua quillo như `make eval` ở M09 | `citation_precision`, `clause_recall`, `refusal_rate` | Tỉ lệ, [0, 1] | `>=` |
   | `eval` | (như trên, phần red-team) | `injection_success_rate` | Tỉ lệ, [0, 1] | `<=` |
   | `scrape` | Đọc `/metrics` của quillo theo chu kỳ | `quillo_ask_seconds` | Giây (P95), > 0 | `<=` |
   | `scrape` | (như trên) | `quillo_model_up` | Tỉ lệ lần scrape bằng 1, [0, 1] | `>=` |
   | `scrape` | (như trên) | `quillo_requests_total` | Tỉ lệ request (vd. phần lỗi 5xx), [0, 1] | theo tỉ lệ chọn |
   | `scrape` | (như trên) | `quillo_documents`, `quillo_chunks` | Số đếm, > 0 | `>=` |
   | `probe` | Gọi `/healthz` theo chu kỳ | `/healthz` | Tỉ lệ lần trả 200, [0, 1] | `>=` |
   | `drill` | Diễn tập có kịch bản, bấm giờ | `ops/backup.sh`, `ops/restore.sh` | Phút, > 0 | `<=` |

   **Yêu cầu bị loại cần lý do.** Mỗi id trong `scope.wont` phải có một dòng trong phần thân chứa đúng id đó (vd. `R18`,
   không dính chữ khác) và thêm ít nhất 30 ký tự lý do ngoài id, vd. "Không làm (R18): … vì …, bàn lại khi …". Đây chỉ là
   sàn xác định (có dòng, đủ dài); lý do có thật sự là lý do hay không do mục `exclusion` của judge xét. Yêu cầu
   `should` hay `could` của M11 không bắt buộc phải có mặt trong `scope`.

   Phần thân (sau frontmatter) là scoping doc gửi sponsor: phạm vi pilot và điều đổi ở production, cổng thoát pilot và ai
   quyết, lịch dạng khoảng và giả định, việc làm sớm vì chờ lâu hay rủi ro cao, điều không làm và khi nào bàn lại, chuyện
   gì xảy ra khi cổng trượt. Phần thân ≥400 ký tự và không dài quá giới hạn của judge (3.000 ký tự sau chuẩn hoá).
3. **Quy tắc Monte Carlo** mà bộ chấm dùng để tính lại `p50_days`, `p80_days` (giống hệt bài basic 01 module 12; bộ chấm
   gọi `fdesoft.three_point_estimate`, không import lời giải module):
   1. **Kiểm** đầu vào: danh sách rỗng, thiếu hay trùng `id`, `o`/`m`/`p` không phải số hay sai thứ tự, `deps` không phải
      danh sách chuỗi, phụ thuộc trỏ tới id không có, hay chu trình phụ thuộc đều làm test FAIL kèm lý do (chu trình thì
      nêu các id của nó).
   2. **Số ngẫu nhiên:** `rng = numpy.random.default_rng(seed)`, rồi **một** lời gọi `u = rng.random((T, n))` với `T` là
      số việc. Hàng `i` của `u` thuộc về việc thứ `i` **theo thứ tự trong danh sách đầu vào** (không theo thứ tự topo,
      không theo id). Đổi thứ tự việc trong danh sách là đổi kết quả.
   3. **Thời gian mỗi việc** theo phân phối tam giác `(a, c, b) = (o, m, p)`, đổi sang `float` trước, lấy mẫu bằng hàm
      ngược của CDF:
      - `b == a`: mọi mẫu bằng `a`;
      - không thì với mỗi `x` trong hàng của việc: nếu `x < (c - a) / (b - a)` thì `a + sqrt(x * (b - a) * (c - a))`,
        ngược lại `b - sqrt((1 - x) * (b - a) * (b - c))`.
   4. **Đường găng của từng mẫu:** `finish[việc] = max(finish[d] cho d trong deps, mặc định 0) + thời gian mẫu của việc`.
      Tổng thời gian của mẫu là `max(finish)` trên mọi việc. Không có giới hạn người làm: hai việc không phụ thuộc nhau
      luôn chạy song song.
   5. **Percentile** của `n` tổng thời gian, nội suy tuyến tính như `numpy.percentile(..., method="linear")` (mặc định).
   6. `seed = 2026`, `n = 20000`. Lời giải bài basic 01 của bạn (`python estimate.py plan/estimate.yaml`) ra đúng số này.

   `p50_days`, `p80_days` đạt khi `|số của bạn − số tính lại| ≤ max(5% × số tính lại, 0,5 ngày)`. Làm tròn tới ngày
   gần nhất luôn đạt (lệch tối đa 0,5 ngày); làm tròn lên hay xuống thì chỉ đạt khi phần lệch còn trong 5%.

## Kết quả nộp

`plan/estimate.yaml` và `docs/scoping.md` trong repo capstone (cùng `docs/requirements.md` của M11 và các báo cáo mà
`source` trỏ tới).

```bash
uv run pytest tracks/fde/capstone/tests/test_m12.py -q -rs     # phần xác định < 2 s; judge 15–140 s tuỳ máy
uv run python -m fdesoft judge <repo capstone của bạn>/docs/scoping.md tracks/fde/capstone/tests/rubrics/m12.yaml
```

## Tiêu chí đạt

`tests/test_m12.py` chấm xác định trước, judge sau:

- [ ] `test_m12_scope_covers_must`: `scope` đúng bảng trên; mọi id có trong `docs/requirements.md`, không id nào nằm ở hai
  danh sách; mọi yêu cầu `must` của M11 nằm trong `scope.must` hoặc `scope.wont`; mỗi id trong `scope.wont` có dòng lý
  do trong phần thân. Test nêu id thiếu hay sai.
- [ ] `test_m12_exit_criteria_sources_exist`: đúng hai giai đoạn `pilot`, `production`; mỗi tiêu chí thoát có `metric`
  trùng phần cuối khoá của `source`, `threshold` là số trong miền của tín hiệu, `source` trỏ tệp có thật trong repo
  (không phải `docs/scoping.md`) và khoá có thật, mang giá trị số, trong frontmatter của tệp đó.
- [ ] `test_m12_estimate_reproducible`: bộ chấm tính lại P50, P80 từ `estimate.file` theo quy tắc ở trên; mỗi số trong
  frontmatter lệch không quá `max(5%, 0,5 ngày)`.
- [ ] `test_m12_acceptance_measurable`: mỗi tiêu chí nghiệm thu có `method` thuộc bảng, `metric` là tín hiệu đo được bằng
  đúng `method` đó, `threshold` là số trong miền của tín hiệu.
- [ ] `test_m12_risks_shape`: ≥2 rủi ro đúng bảng trên.
- [ ] `test_m12_judge`: phần thân chấm bằng LLM-judge local (`fdesoft.advise`, model mặc định `qwen2.5:3b`) theo rubric 6
  mục (`tracks/fde/capstone/tests/rubrics/m12.yaml`), ngưỡng 3, **chỉ để tham khảo**: đạt thì PASS, dưới ngưỡng thì XFAIL
  kèm báo cáo, máy chậm hay không có Ollama thì SKIP kèm lý do. Các test xác định ở trên quyết định milestone đạt hay
  chưa.
- [ ] `test_m12_judge_bad_control`: chỉ chạy với `SOLUTION=1`, kiểm chính bộ chấm (bản đối chứng mơ hồ phải trượt).

Rubric, nguyên văn:

| Mục | Tiêu chí |
| --- | --- |
| `pilot_scope` | Nêu phạm vi pilot bằng con số cụ thể (số người dùng, số hợp đồng hoặc số phòng) và điều thay đổi khi lên production. |
| `exit_gate` | Nêu một tiêu chí thoát pilot có ngưỡng bằng số và người hoặc bộ phận quyết định cho qua giai đoạn. |
| `range_schedule` | Nêu lịch dạng khoảng với hai mốc P50 và P80 tính bằng ngày, kèm một giả định chính của ước lượng. |
| `risk_first` | Nêu một việc có thời gian chờ dài hoặc rủi ro cao được xếp làm sớm, kèm lý do xếp sớm. |
| `exclusion` | Nêu một yêu cầu của khách không làm trong đợt này, lý do loại và khi nào bàn lại. |
| `failure_path` | Nêu điều xảy ra khi tiêu chí thoát không đạt (kéo dài, lùi lại hoặc thu hẹp phạm vi), kèm số ngày hoặc người quyết. |

Cách judge chấm, giống hệt ở test và ở lệnh tự chấm:

- Judge đọc phần thân sau frontmatter, đã chuẩn hoá: NFC, bỏ mọi khối mã rào (` ``` `…` ``` `, kể cả mermaid), gộp dòng
  trống thừa, bỏ khoảng trắng hai đầu. Phần đã chuẩn hoá phải ≥400 ký tự và ≤3.000 ký tự (quá thì test fail và báo độ
  dài).
- Một mục chỉ đạt khi judge trích được một đoạn **gần nguyên văn** trong bài làm bằng chứng (20–300 ký tự, nằm trong tối
  đa 2 đoạn liền nhau, mọi con số khớp, không chép lại lời tiêu chí, không trùng bằng chứng của mục khác, không nằm trong
  đoạn nói với người chấm). Chi tiết ở mục "Judge chấm thế nào" của `setup/fde/SOFT-SKILLS.md`.
- Model judge nhỏ tìm bằng chứng tốt hơn khi phần thân đi **theo thứ tự các mục rubric**, mỗi ý một đoạn ngắn 1–2 câu
  **mở đầu bằng một nhãn** ("Phạm vi pilot: …", "Khi cổng trượt: …"). Câu làm bằng chứng không dùng lại lời của tiêu chí
  (hơn nửa số từ trùng, hoặc 6 từ liền nhau giống tiêu chí, thì mục bị ép trượt): nói cùng ý bằng chi tiết của bạn. Kế
  hoạch viết ở thể khẳng định ("Cổng pilot: …") thay vì "sẽ…". Mã yêu cầu chỉ cần ở dòng lý do của `scope.wont`; các
  đoạn khác gọi yêu cầu bằng nội dung.
- **Judge chỉ để tham khảo, không chặn milestone.** Lần chấm đầu đạt thì PASS; trượt thì chấm thêm tối đa 2 lần, đạt khi
  2 trên 3 lần đạt. Vẫn dưới ngưỡng thì XFAIL kèm phán quyết từng mục và điểm từng lần (xem bằng `pytest -rx`). Một lời
  gọi quá 110 s, Ollama lỗi giữa chừng hay hết ngân sách 140 s của test thì SKIP kèm lý do. Với `SOLUTION=1`, bài mẫu phải
  đạt ngưỡng + 2 (5/6) và bản đối chứng phải trượt.

Chưa đặt `FDE_CAPSTONE_DIR` thì mọi test skip. Repo thiếu `docs/scoping.md`, `docs/requirements.md` hay tệp mà
`estimate.file`/`source` trỏ tới thì FAIL kèm tên tệp còn thiếu; frontmatter sai kiểu thì FAIL kèm trường sai, không
ERROR.
