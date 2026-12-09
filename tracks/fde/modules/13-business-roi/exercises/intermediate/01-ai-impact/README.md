---
title: "Đo AI impact có nhóm đối chứng: difference-in-differences"
level: intermediate
services: []
files:
  - path: starter/impact.md
    note: Bạn điền frontmatter và viết phần thân gửi khách
  - path: tests/fixtures/impact-log.csv
    note: Log 12 tuần của hai văn phòng (hư cấu)
  - path: tests/fixtures/situation.md
    note: Email của khách và ghi chú của nhóm (hư cấu)
  - path: rubric.yaml
    note: Rubric judge dùng (đăng nguyên văn bên dưới)
  - path: tests/test_ai_impact.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/13-business-roi/exercises/intermediate/01-ai-impact -q
---

## Mục tiêu

Dashboard nói "nhanh hơn 30% từ khi bật trợ lý". Khách muốn đưa con số đó lên Ban Tổng Giám đốc. Nếu nó sai, người mất
uy tín đầu tiên là người đưa nó ra, và người thứ hai là FDE đã không nói gì. Bài này tách phần nhanh lên do trợ lý khỏi
phần nhanh lên do mùa vụ, bằng một văn phòng chưa dùng trợ lý làm đối chứng, rồi viết lại kết luận thành câu khách dùng
được.

## Đề bài

Đọc `tests/fixtures/situation.md` và `tests/fixtures/impact-log.csv` (cột `contract_id`, `team` = `ha-noi` hoặc
`tp-hcm`, `period` = `before` hoặc `after`, `week` 1–12, `minutes`). Công ty, người và số liệu đều **hư cấu**. Log đã
làm sạch: dùng **mọi dòng**, không loại gì. Tính bằng công cụ bạn quen (pandas, DuckDB, Python thuần), rồi viết
`starter/impact.md`.

**Frontmatter** (đơn vị phút; "trung bình" là trung bình cộng của `minutes`):

| Trường | Kiểu | Quy tắc |
| --- | --- | --- |
| `treated`, `control` | chuỗi | Giá trị cột `team` của văn phòng dùng trợ lý và văn phòng đối chứng |
| `start_week` | số nguyên | Tuần đầu tiên văn phòng dùng trợ lý có trợ lý |
| `n` | `{treated_before, treated_after, control_before, control_after}` | Số dòng của từng ô (văn phòng × `period`), đúng tuyệt đối |
| `means` | cùng 4 khoá | Trung bình của từng ô, lệch ≤0,05 |
| `naive_change` | số | `means.treated_after − means.treated_before`, lệch ≤0,05 (âm là nhanh hơn) |
| `control_change` | số | `means.control_after − means.control_before`, lệch ≤0,05 |
| `did` | số | `naive_change − control_change`, lệch ≤0,05 |
| `did_pct` | số | `100 × did / means.treated_before`, lệch ≤0,1 |
| `pre_gap` | `{early, late}` | Trung bình của `treated` trừ trung bình của `control`, tính trên các dòng tuần 1–3 (`early`) và tuần 4–6 (`late`), lệch ≤0,05 |
| `naive_overstates` | bool | `true` khi và chỉ khi `naive_change < did` (so trước/sau đơn thuần cho mức giảm lớn hơn DiD) |

Bộ chấm tính lại từng con số từ log. Khi lệch, test chỉ báo trường và độ lệch, không in con số đúng.

**Phần thân** gửi chị Trang (Trưởng Ban Pháp chế): thiết kế đo, con số trên dashboard, ước lượng DiD, vì sao hai con số
khác nhau, hai văn phòng có đi song song trước khi bật trợ lý không, điều gì khác có thể làm lệch kết quả và cách kiểm,
câu chị có thể dùng trong báo cáo kèm giới hạn. Phần thân ≥400 ký tự và không quá giới hạn của judge (khoảng 5.600 ký tự
với rubric này).

## Tiêu chí đạt

`test_ai_impact.py`, chấm xác định trước, judge sau:

- `test_groups_and_counts`: `treated`, `control`, `start_week`, `n`.
- `test_means_recomputed`, `test_did_recomputed`, `test_pre_gap_recomputed`: số khớp số bộ chấm tính lại từ log.
- `test_naive_flag`: `naive_overstates` đúng định nghĩa.
- `test_impact_judge`: phần thân chấm bằng LLM-judge
  local (`fdesoft.advise`, model mặc định `qwen2.5:3b`) theo rubric 6 mục (`rubric.yaml`), ngưỡng 3, **chỉ để tham
  khảo**: đạt thì PASS, dưới ngưỡng thì XFAIL kèm báo cáo, máy chậm hay
  không có Ollama thì SKIP kèm lý do. Các test xác định ở trên quyết định bài đạt hay chưa.

Rubric, nguyên văn:

| Mục | Tiêu chí |
| --- | --- |
| `naive` | Nêu số phút và phần trăm thời gian rà soát giảm ở văn phòng dùng trợ lý nếu chỉ lấy sau trừ trước. |
| `did` | Nêu mức giảm còn lại sau khi trừ thay đổi của văn phòng đối chứng, bằng phút trên một hợp đồng. |
| `season` | Giải thích vì sao con số so trước với sau lớn hơn, bằng một thay đổi xảy ra ở cả hai văn phòng. |
| `parallel` | So khoảng chênh giữa hai văn phòng ở các tuần đầu với các tuần ngay trước khi có trợ lý. |
| `threat` | Nêu một nguyên nhân khác ngoài trợ lý có thể làm sai con số và cách kiểm tra nguyên nhân đó. |
| `claim` | Đưa ra một câu khách có thể dùng để báo cáo kết quả, kèm giới hạn của con số đó. |

Cách judge chấm, giống hệt ở test và ở lệnh tự chấm bên dưới:

- Judge đọc phần thân sau frontmatter, đã chuẩn hoá: NFC, bỏ mọi khối mã rào (` ``` `…` ``` `, kể cả mermaid), gộp dòng
  trống thừa, bỏ khoảng trắng hai đầu. Phần đã chuẩn hoá phải ≥400 ký tự và không quá giới hạn ngữ cảnh của judge
  (3.000 ký tự sau chuẩn hoá; quá thì test fail và báo độ dài).
- Một mục chỉ đạt khi judge trích được một đoạn **gần nguyên văn** trong bài làm bằng chứng (20–300 ký tự, nằm trong tối
  đa 2 đoạn liền nhau, mọi con số khớp, không chép lại lời tiêu chí, không trùng bằng chứng của mục khác, không nằm trong
  đoạn nói với người chấm). Chi tiết ở mục "Judge chấm thế nào" của `setup/fde/SOFT-SKILLS.md`.
- Câu ở thì tương lai ("sẽ…") không chứng minh việc đã làm, nên đề xuất và kế hoạch viết ở thể khẳng định ("Cách kiểm:
  đo tiếp 6 tuần…") thay vì "sẽ…". Mã trong log (`ha-noi`, `HD-2026-2…`) để ở frontmatter; phần thân gọi bằng tên
  ("văn phòng Hà Nội"), vì model judge nhỏ dễ lẫn mã với nội dung.
- **Điểm phụ thuộc cách viết (đã đo):** model judge nhỏ tìm bằng chứng tốt hơn hẳn khi phần thân đi **theo thứ tự các
  mục rubric**, mỗi ý một đoạn ngắn (dưới 300 ký tự) **mở đầu bằng một nhãn** nói đúng nội dung đoạn ("Sau khi trừ văn
  phòng đối chứng: …", "Một nguồn sai lệch khác: …"). Khi dựng bài mẫu bài này, chỉ đổi nhãn một đoạn đã đưa điểm từ 6
  lên 7 trên 7 mục, và cùng một bản đã rơi từ 7/7 xuống 3/7 sau khi Ollama nạp lại model trong lúc máy bận; lịch sử đầy
  đủ ở `SOLUTION.md`. Mục đầu tiên của rubric hay bị model trả rỗng. Câu làm bằng chứng cũng **không được dùng lại lời
  của tiêu chí**: hơn nửa số từ trùng với tiêu chí, hoặc 6 từ liền nhau giống tiêu chí, thì mục bị ép trượt dù đúng nội
  dung (nhãn "Các tuần trước khi có trợ lý:" chung 6 từ với tiêu chí `parallel`). Nói cùng ý bằng chi tiết của bạn (tên
  văn phòng, con số, tuần).
- **Judge chỉ để tham khảo, không chặn bài.** Lần chấm đầu đạt thì test PASS; trượt thì chấm thêm tối đa 2 lần, đạt
  khi 2 trên 3 lần đạt. Vẫn dưới ngưỡng thì test **XFAIL** kèm báo cáo: phán quyết từng mục, lý do của mục trượt, điểm
  từng lần (xem bằng `pytest -rx`). Một lời gọi quá 110 s, Ollama lỗi giữa chừng hay hết ngân sách 140 s của test thì
  test **SKIP** kèm lý do. Model nhỏ chạy trên CPU cho điểm dao động theo câu chữ và theo tải của máy (đo ngày
  08/12/2026: cùng một bài mẫu 7/7 ở năm lần chấm, rồi 3/7 sau khi Ollama nạp lại model trong lúc máy bận), nên chỉ các
  test xác định quyết định bài. Với `SOLUTION=1`, bài mẫu phải đạt ngưỡng + 2 và bản đối chứng phải trượt, chặt như
  trước.

Tự chấm (in từng lần chấm, kết luận theo cùng luật):

```bash
uv run python -m fdesoft judge tracks/fde/modules/13-business-roi/exercises/intermediate/01-ai-impact/starter/impact.md tracks/fde/modules/13-business-roi/exercises/intermediate/01-ai-impact/rubric.yaml
```

## Gợi ý

### Gợi ý 1

Vẽ bảng 2 × 2 (văn phòng × trước/sau) trước khi viết chữ nào. Mọi con số của frontmatter là phép trừ trên bốn ô đó.

### Gợi ý 2

Văn phòng không dùng trợ lý cũng nhanh lên. Đọc lại ghi chú về tháng 11 và 12 trong `situation.md`, rồi hỏi: dashboard
đang tính phần nhanh lên đó cho ai?

### Gợi ý 3

Ghi chú cuối của `situation.md` nói về một khác biệt giữa hai văn phòng ngoài trợ lý. Phần thân nên nói nó làm lệch con
số theo hướng nào và đo thêm gì để biết.
