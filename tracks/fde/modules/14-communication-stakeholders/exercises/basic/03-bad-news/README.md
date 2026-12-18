---
title: "Email báo tin xấu: go-live phải lùi"
level: basic
services: []
files:
  - path: starter/email.md
    note: Bạn điền frontmatter và viết email
  - path: tests/fixtures/situation.md
    note: Kết quả kiểm thử, phương án, hạn quyết định (hư cấu)
  - path: tests/fixtures/facts.yaml
    note: Cùng số liệu, dạng máy đọc được
  - path: rubric.yaml
    note: Rubric judge dùng (đăng nguyên văn bên dưới)
  - path: tests/test_bad_news.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/14-communication-stakeholders/exercises/basic/03-bad-news -q
---

## Mục tiêu

Tin xấu không tự tốt lên khi để lâu. Sponsor đã báo ngày go-live với Ban Giám đốc; mỗi ngày bạn chần chừ là một ngày bà
ấy mất để xoay xở. Email báo tin xấu tốt nói ngay điều đã xảy ra và ngày mới, nhận phần lỗi của mình, đưa phương án có
số, và xin đúng một quyết định trước một hạn có thật. Bài này viết email đó, với các con số bộ chấm kiểm lại được.

## Đề bài

Đọc `tests/fixtures/situation.md` (và `facts.yaml`, cùng số liệu). Tình huống, người, công ty và số liệu đều **hư cấu**.
Viết `starter/email.md` gửi người cần quyết.

**Frontmatter:**

| Trường | Kiểu | Quy tắc |
| --- | --- | --- |
| `to` | chuỗi | Người nhận (không chấm riêng) |
| `options` | danh sách ≥2 mục `{id, go_live, extra_cost}` | Mỗi `id` là một phương án trong tình huống, không lặp; `go_live` (ngày `YYYY-MM-DD`) và `extra_cost` (số nguyên đồng) bằng đúng tình huống |
| `recommended` | chuỗi | `id` của phương án nhóm đề xuất, phải có trong `options`; phương án nào cũng được, miễn bạn bảo vệ được |
| `new_date` | ngày | Ngày go-live của phương án đề xuất |
| `impact` | `{delay_days, extra_cost, users}` | `delay_days` là số ngày lịch từ ngày go-live cũ tới `new_date`; `extra_cost` là chi phí phát sinh của phương án đề xuất; `users` là số người dùng phải chờ |
| `ask` | `{owner, by}` | `owner` là người có quyền chốt việc này theo tình huống (so bỏ dấu, chứa họ tên là đủ); `by` là ngày `YYYY-MM-DD` sau hôm nay và không muộn hơn hạn giữ lịch kiểm lại |

Tập người có quyền nằm ở `solutions/basic/03-bad-news/key.yaml`; nó suy ra được từ tình huống. Chấm dựa trên tự giác.

**Phần thân** là email: ngày mới ngay câu đầu, nguyên nhân, ảnh hưởng, các phương án, đề xuất và hạn quyết, việc nhóm đã
bắt đầu làm. ≥400 ký tự và không quá 3.000 ký tự sau chuẩn hoá. **Con số bắt buộc** (kiểm xác định, so trên phần thân đã
chuẩn hoá và gộp khoảng trắng): `new_date` viết dạng `DD/MM/YYYY`, và `delay_days` viết dạng `<số> ngày` (vd. "7 ngày").

## Tiêu chí đạt

`test_bad_news.py`, chấm xác định trước, judge sau:

- `test_options_match_situation`: ≥2 phương án, không lặp, ngày và chi phí đúng tình huống.
- `test_new_date_and_impact`: `recommended` có trong `options`; `new_date`, `impact` khớp phương án đề xuất và tình huống.
- `test_ask`: người quyết và hạn quyết.
- `test_body_states_date_and_delay`: phần thân nêu ngày mới và số ngày lùi theo cách viết trên.
- `test_email_judge`: phần thân chấm bằng LLM-judge local (`fdesoft.advise`, model mặc định `qwen2.5:3b`) theo rubric 6
  mục (`rubric.yaml`), ngưỡng 3, **chỉ để tham khảo**: đạt thì PASS, dưới ngưỡng thì XFAIL kèm báo cáo, máy chậm hay
  không có Ollama thì SKIP kèm lý do. Các test xác định ở trên quyết định bài đạt hay chưa.

Rubric, nguyên văn:

| Mục | Tiêu chí |
| --- | --- |
| `news_first` | Câu đầu tiên báo ngày go-live bị lùi và ngày go-live mới, không mở bằng lời rào đón. |
| `cause` | Nêu đúng hai lỗi được tìm thấy và nhận đó là lỗi của sản phẩm bên mình. |
| `impact` | Có số người dùng của bệnh viện phải chờ và số ngày phải chờ thêm, viết bằng con số. |
| `options` | Mỗi phương án có ngày go-live và chi phí phát sinh, viết bằng con số. |
| `ask` | Đề nghị người nhận chọn một phương án trước một ngày/tháng cụ thể và nói nhóm đề xuất phương án nào. |
| `next` | Nêu việc nhóm đã bắt đầu làm để giảm thiệt hại, có ngày/tháng cụ thể. |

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
uv run python -m fdesoft judge tracks/fde/modules/14-communication-stakeholders/exercises/basic/03-bad-news/starter/email.md tracks/fde/modules/14-communication-stakeholders/exercises/basic/03-bad-news/rubric.yaml
```

## Gợi ý

### Gợi ý 1

Viết câu đầu trước mọi thứ khác. Nếu người nhận chỉ đọc câu đó trên điện thoại, họ có biết ngày mới không?

### Gợi ý 2

Đặt mình vào chỗ người nhận: bà ấy phải báo lại cho ai, và cần những con số nào để báo? Phương án nhanh nhất chưa chắc là
phương án bạn nên đề xuất, và phương án nào cũng có cái giá.

### Gợi ý 3

Hạn quyết định nên là hạn có thật trong tình huống, không phải "sớm nhất có thể".
