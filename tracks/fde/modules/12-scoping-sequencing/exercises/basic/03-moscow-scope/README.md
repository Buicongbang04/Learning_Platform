---
title: "MoSCoW cho backlog pilot: phải có vừa năng lực sprint, mỗi won't có lý do"
level: basic
services: []
files:
  - path: starter/scope.md
    note: Bạn điền frontmatter và viết phần thân gửi sponsor
  - path: tests/fixtures/backlog.yaml
    note: Backlog 14 hạng mục, năng lực sprint và bối cảnh khách (hư cấu)
  - path: rubric.yaml
    note: Rubric judge dùng (đăng nguyên văn bên dưới)
  - path: tests/test_moscow_scope.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/12-scoping-sequencing/exercises/basic/03-moscow-scope -q
---

## Mục tiêu

Backlog của pilot luôn dài gấp đôi số ngày có. Nếu FDE không chọn, khách chọn bằng cách đòi tất cả, và sprint kết thúc
với mười việc làm dở thay vì sáu việc xong. MoSCoW buộc phải nói rõ: việc nào **phải có** để pilot có nghĩa, việc nào
nên có, việc nào để sau, và việc nào **không làm** kèm lý do sponsor đọc được. Nhóm phải có phải vừa năng lực, kể cả
những việc nó kéo theo.

## Đề bài

`tests/fixtures/backlog.yaml` mô tả Sprint pilot 1 của Khối Pháp chế, Ngân hàng TMCP Phương Nam: năng lực sprint
(`capacity_days`), bối cảnh (`context`: quy định, hợp đồng, người duyệt) và 14 hạng mục `B01`…`B14` có ước lượng
(`estimate`, ngày công) và phụ thuộc (`deps`). Ngân hàng, con người, quy định và số liệu đều **hư cấu**.

**Frontmatter của `starter/scope.md`:**

| Trường | Kiểu | Quy tắc |
| --- | --- | --- |
| `capacity_days` | số | Bằng `capacity_days` của backlog |
| `must`, `should`, `could` | danh sách id | Mỗi id của backlog nằm ở **đúng một** trong bốn nhóm `must`, `should`, `could`, `wont` |
| `must_days` | số | Bằng tổng `estimate` của các id trong `must`, và **≤ `capacity_days`** |
| `wont` | danh sách `{id, reason}`, không rỗng | Mỗi `reason` ≥40 ký tự; không hai mục nào có cùng lý do (so sau khi gộp khoảng trắng, không phân biệt hoa thường) |

Thêm hai luật xác định:

- **Đóng theo phụ thuộc:** mọi phụ thuộc của một hạng mục `must` cũng nằm trong `must`. Hạng mục phải có mà chờ một
  hạng mục "nên có" thì không phải có thật.
- **Hạng mục bắt buộc theo bối cảnh:** một số hạng mục bị quy định hay hợp đồng trong `context` buộc phải làm trong
  pilot. Chúng phải nằm trong `must`. Tập này nằm ở `solutions/basic/03-moscow-scope/key.yaml`; chấm dựa trên tự giác,
  đừng mở trước khi làm xong. Test chỉ báo số hạng mục thiếu, không báo tên.

**Phần thân** là thư gửi sponsor trước sprint: vì sao từng hạng mục bắt buộc, cái gì phải làm trước, phần dự phòng dùng
vào đâu, hạng mục nên có làm khi nào và theo thứ tự nào, vì sao loại từng hạng mục won't và khi nào bàn lại, ai duyệt và hạn nào.
Phần thân ≥400 ký tự và không quá giới hạn của judge (3.000 ký tự sau chuẩn hoá).

## Tiêu chí đạt

`test_moscow_scope.py`, chấm xác định trước, judge sau:

- `test_every_item_once`: mỗi hạng mục đúng một nhóm, không id lạ.
- `test_must_fits_capacity`: `capacity_days` đúng, `must_days` bằng tổng tính lại và không vượt năng lực.
- `test_must_dependencies_closed`: phụ thuộc của `must` nằm trong `must`; test nêu cặp thiếu.
- `test_required_must_present`: các hạng mục bối cảnh buộc phải có nằm trong `must`.
- `test_wont_reasons`: mỗi won't có lý do riêng ≥40 ký tự.
- `test_scope_judge`: phần thân chấm bằng LLM-judge
  local (`fdesoft.advise`, model mặc định `qwen2.5:3b`) theo rubric 6 mục (`rubric.yaml`), ngưỡng 3, **chỉ để tham
  khảo**: đạt thì PASS, dưới ngưỡng thì XFAIL kèm báo cáo, máy chậm hay
  không có Ollama thì SKIP kèm lý do. Các test xác định ở trên quyết định bài đạt hay chưa.

Rubric, nguyên văn:

| Mục | Tiêu chí |
| --- | --- |
| `policy_link` | Nêu tên một quy định hoặc điều khoản hợp đồng của ngân hàng và hạng mục mà nó buộc phải làm trong sprint. |
| `dependency` | Nêu một hạng mục phải xong trước vì một hạng mục phải có khác cần kết quả của nó. |
| `buffer` | Nêu số ngày công dự phòng để trống và những việc cụ thể sẽ dùng tới phần dự phòng đó. |
| `cost_reason` | Giải thích việc loại một hạng mục bằng số ngày công của chính hạng mục đó. |
| `revisit` | Nêu một ngày hoặc một sự kiện cụ thể khi một hạng mục bị loại được đem ra bàn lại. |
| `sign_off` | Nêu tên người phía ngân hàng duyệt phạm vi và ngày hạn duyệt. |

Cách judge chấm, giống hệt ở test và ở lệnh tự chấm bên dưới:

- Judge đọc phần thân sau frontmatter, đã chuẩn hoá: NFC, bỏ mọi khối mã rào (` ``` `…` ``` `, kể cả mermaid), gộp dòng
  trống thừa, bỏ khoảng trắng hai đầu. Phần đã chuẩn hoá phải ≥400 ký tự và không quá giới hạn ngữ cảnh của judge
  (3.000 ký tự sau chuẩn hoá; quá thì test fail và báo độ dài).
- Một mục chỉ đạt khi judge trích được một đoạn **gần nguyên văn** trong bài làm bằng chứng (20–300 ký tự, nằm trong tối
  đa 2 đoạn liền nhau, mọi con số khớp, không chép lại lời tiêu chí, không trùng bằng chứng của mục khác, không nằm trong
  đoạn nói với người chấm). Chi tiết ở mục "Judge chấm thế nào" của `setup/fde/SOFT-SKILLS.md`.
- Câu ở thì tương lai ("sẽ…") không chứng minh việc đã làm, nên đề xuất và kế hoạch viết ở thể khẳng định ("Đề xuất: …",
  "Hạn duyệt: 30/12/2026") thay vì "sẽ…". Mã hạng mục (`B01`…) để ở frontmatter; phần thân gọi hạng mục bằng nội dung
  ("OCR cho văn bản scan"), vì model judge nhỏ dễ lẫn mã với nội dung.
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
uv run python -m fdesoft judge tracks/fde/modules/12-scoping-sequencing/exercises/basic/03-moscow-scope/starter/scope.md tracks/fde/modules/12-scoping-sequencing/exercises/basic/03-moscow-scope/rubric.yaml
```

## Gợi ý

### Gợi ý 1

Bắt đầu từ những hạng mục mà `context` nói "không có thì không được" hay "hợp đồng ghi", rồi kéo theo mọi thứ chúng phụ
thuộc. Cộng lại trước khi thêm bất cứ thứ gì khác vào nhóm phải có.

### Gợi ý 2

Đừng xếp kín năng lực bằng hạng mục phải có. Phần còn trống là dự phòng cho những việc chắc chắn xảy ra ở chỗ khách:
chờ mở mạng, chờ duyệt, sửa sau lần chạy thử đầu.

### Gợi ý 3

Viết phần thân theo mục "Điểm phụ thuộc cách viết" ở trên: thứ tự như rubric, mỗi ý một đoạn ngắn có nhãn, không
chép lời tiêu chí. Judge cần trích được nguyên một câu làm bằng chứng.
