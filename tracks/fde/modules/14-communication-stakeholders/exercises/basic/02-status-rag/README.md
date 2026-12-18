---
title: "Status update có màu RAG tính được từ nhật ký dự án"
level: basic
services: []
files:
  - path: starter/status.md
    note: Bạn điền frontmatter và viết bản tin gửi sponsor
  - path: tests/fixtures/events.json
    note: Nhật ký dự án (hư cấu)
  - path: rubric.yaml
    note: Rubric judge dùng (đăng nguyên văn bên dưới)
  - path: tests/test_status_rag.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/14-communication-stakeholders/exercises/basic/02-status-rag -q
---

## Mục tiêu

Màu RAG (Red/Amber/Green) trong status update chỉ có ích khi hai người đọc cùng một nhật ký ra cùng một màu. Nếu màu do
cảm giác của người viết ("tuần này hơi căng, để vàng thôi"), sponsor sẽ học cách bỏ qua nó, và tới lúc dự án đỏ thật thì
không ai tin. Bài này tính màu theo quy tắc viết sẵn từ nhật ký dự án, rồi viết bản tin tuần cho sponsor: màu đứng đầu,
nguyên nhân cụ thể, và một đề nghị có hạn.

## Đề bài

`tests/fixtures/events.json` là nhật ký dự án trợ lý tra cứu hợp đồng ở Bệnh viện Đa khoa An Phước, xuất ngày 23/11/2026.
Dự án, người và số liệu đều **hư cấu**. Ngày báo cáo là `as_of` (20/11/2026). `budget_plan` là kế hoạch chi cộng dồn;
`events` là các sự kiện theo ngày, mỗi sự kiện có `kind`:

| `kind` | Trường | Nghĩa |
| --- | --- | --- |
| `milestone_planned`, `milestone_moved` | `ref`, `due` | Đặt hoặc dời hạn của mốc `M..` |
| `milestone_done` | `ref` | Mốc xong vào ngày `date` |
| `blocker_opened`, `blocker_resolved` | `ref` | Mở hoặc gỡ vướng mắc `B..` |
| `risk_opened` | `ref`, `severity`, `owner` (có thể thiếu hay `null`) | Mở rủi ro `R..` |
| `risk_severity`, `risk_owner`, `risk_closed` | `ref`, … | Đổi mức, giao người, đóng rủi ro |
| `cost` | `amount` | Khoản đã chi (đồng) |

**Quy tắc màu** (bộ chấm tính đúng như sau):

1. Chỉ tính sự kiện có `date` ≤ `as_of`. Trạng thái của mỗi mốc, vướng mắc, rủi ro là trạng thái sau sự kiện cuối cùng
   của nó tới `as_of` (hạn của mốc là `due` mới nhất; mức và người phụ trách của rủi ro là giá trị mới nhất).
2. **Tiến độ** (`schedule`): mốc chưa xong tới `as_of` mà đã quá hạn (`as_of − due` > 0 ngày) là một **driver**: quá hơn
   7 ngày thì đỏ, 1–7 ngày thì vàng. Vướng mắc còn mở là driver vàng.
3. **Rủi ro** (`risk`): chỉ rủi ro còn mở có mức `high` mới là driver: đỏ khi chưa có người phụ trách hoặc đã mở hơn
   14 ngày (tính từ ngày `risk_opened`), còn lại vàng. Rủi ro mức khác không đổi màu.
4. **Ngân sách** (`budget`): `spent` là tổng `cost` tới `as_of`; `planned` là `cumulative` của mốc kế hoạch muộn nhất có
   `date` ≤ `as_of`. Đỏ khi `spent` > 1,10 × `planned`; vàng khi `spent` > `planned`; còn lại xanh.
5. Màu một chiều là màu xấu nhất trong các driver của nó (không có driver thì `green`). `overall` là màu xấu nhất của ba
   chiều.

**Frontmatter** của `starter/status.md`:

| Trường | Kiểu | Quy tắc |
| --- | --- | --- |
| `as_of` | ngày | Bằng `as_of` của nhật ký |
| `overall` | `green`/`amber`/`red` | Theo quy tắc 5 |
| `schedule`, `risk` | `{rag, drivers}` | `rag` theo quy tắc 2–3 và 5; `drivers` là danh sách **đúng** các mã (`M..`, `B..`, `R..`) là driver, thứ tự tuỳ ý |
| `budget` | `{rag, spent, planned}` | Số nguyên đồng theo quy tắc 4 |

**Phần thân** là bản tin tuần gửi bà Trần Thị Hạnh (sponsor, Phó Giám đốc): màu và lý do, việc đã xong, rủi ro và vướng
mắc đang mở, ngân sách, đề nghị, việc tuần tới. Phần thân phải có một dòng `Trạng thái: <Xanh|Vàng|Đỏ>` (kiểm xác định,
so bỏ dấu, không phân biệt hoa thường, cho phép in đậm như `**Trạng thái:** Đỏ`, đầu dòng có thể là `#`, `-` hay `>`) khớp `overall`; ≥400 ký tự và không
quá 3.000 ký tự sau chuẩn hoá. Việc đã xảy ra lấy từ nhật ký, đừng bịa; người xử lý, hạn và đề nghị là kế hoạch bạn đặt
(nhóm triển khai có anh Nam; phía bệnh viện có anh Huy và chị Lan như trong nhật ký).

## Tiêu chí đạt

`test_status_rag.py`, chấm xác định trước, judge sau:

- `test_as_of`, `test_dimension[schedule]`, `test_dimension[risk]`, `test_budget`, `test_overall`: frontmatter khớp màu,
  driver và số tiền bộ chấm tính theo quy tắc trên.
- `test_body_states_overall`: phần thân có dòng `Trạng thái:` đúng màu `overall`.
- `test_status_judge`: phần thân chấm bằng LLM-judge local (`fdesoft.advise`, model mặc định `qwen2.5:3b`) theo rubric 6
  mục (`rubric.yaml`), ngưỡng 3, **chỉ để tham khảo**: đạt thì PASS, dưới ngưỡng thì XFAIL kèm báo cáo, máy chậm hay
  không có Ollama thì SKIP kèm lý do. Các test xác định ở trên quyết định bài đạt hay chưa.

Rubric, nguyên văn:

| Mục | Tiêu chí |
| --- | --- |
| `headline` | Câu đầu tiên có màu tổng, tên một mốc hoặc việc bị trễ và số ngày trễ bằng con số. |
| `progress` | Kể tên việc đã xong trong kỳ, mỗi việc có một ngày/tháng cụ thể. |
| `risks` | Mỗi rủi ro hoặc vướng mắc đang mở có tên riêng của một người xử lý và một ngày/tháng cụ thể. |
| `budget` | Có số tiền đã chi và số tiền theo kế hoạch, cả hai viết bằng con số. |
| `ask` | Đề nghị người nhận làm một việc cụ thể trước một ngày/tháng cụ thể. |
| `next` | Việc của tuần tới có tên riêng của người làm và ngày/tháng cụ thể. |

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
uv run python -m fdesoft judge tracks/fde/modules/14-communication-stakeholders/exercises/basic/02-status-rag/starter/status.md tracks/fde/modules/14-communication-stakeholders/exercises/basic/02-status-rag/rubric.yaml
```

## Gợi ý

### Gợi ý 1

Dựng lại trạng thái từng mã tới `as_of` trước khi tô màu: hạn hiện tại, đã xong chưa, mức và người phụ trách mới nhất.
Nhật ký xuất sau ngày báo cáo, nên có những dòng bạn chưa được biết vào ngày đó.

### Gợi ý 2

Sponsor đọc câu đầu rồi quyết có đọc tiếp không. Câu đó nên trả lời "có gì sai, sai bao nhiêu" chứ không phải "tuần qua
nhóm đã làm gì".

### Gợi ý 3

Một đề nghị tốt là việc chỉ người nhận làm được, có hạn, và nói điều gì xảy ra nếu lỡ hạn.
