---
title: "Nhu cầu, giải pháp hay ràng buộc: 12 câu nói của khách"
level: basic
services: []
files:
  - path: starter/needs.md
    note: Bạn điền nhãn, viết lại nhu cầu và phần thân
  - path: tests/fixtures/statements.md
    note: 12 câu nói trong buổi khảo sát (hư cấu)
  - path: rubric.yaml
    note: Rubric judge dùng (đăng nguyên văn bên dưới)
  - path: tests/test_need_vs_solution.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/11-discovery-requirements/exercises/basic/02-need-vs-solution -q
---

## Mục tiêu

Khách hiếm khi nói "chúng tôi cần biết hồ sơ nào sắp trễ hạn". Họ nói "làm cho tôi cái dashboard". Câu thứ hai là một
**giải pháp** khách tự nghĩ ra, và làm đúng nó có thể vẫn không giải quyết được gì. FDE phải nghe ra ba loại câu khác
nhau: nhu cầu (điều khách cần đạt), giải pháp (cách khách nghĩ là sẽ đạt), ràng buộc (điều giới hạn mọi cách làm). Với
mỗi giải pháp, FDE phải nói lại được nhu cầu phía sau nó trước khi ước lượng bất cứ thứ gì.

## Đề bài

`tests/fixtures/statements.md` là 12 câu nói (mã `C01`…`C12`) trong buổi khảo sát Phòng Bồi thường của một công ty bảo
hiểm. Tình huống, công ty, con người và số liệu đều **hư cấu**.

**Ba nhãn:**

| Nhãn | Định nghĩa | Dấu hiệu |
| --- | --- | --- |
| `need` | Một kết quả, một vấn đề hay một con số về công việc mà khách cần thay đổi; không nói cách làm | "không biết…", "mất 25 phút…", "8% hồ sơ bị trả về…" |
| `solution` | Một cách làm cụ thể (công cụ, tính năng, sản phẩm, quy tắc tự động) khách đề xuất, chưa nói vì sao | "làm cho tôi…", "cần một chatbot…", "muốn hệ thống tự…" |
| `constraint` | Một điều kiện bên ngoài giới hạn mọi cách làm: quy định, hạ tầng, ngân sách, thời hạn, hợp đồng | "phải…", "không được…", "hết hạn tháng…" |

Một câu có thể bảo vệ được hai nhãn. Bộ chấm chấp nhận mọi nhãn bảo vệ được cho từng câu. Tập chấp nhận nằm ở
`solutions/basic/02-need-vs-solution/key.yaml`; chấm dựa trên tự giác, đừng mở trước khi làm xong.

**Frontmatter của `starter/needs.md`:**

| Trường | Kiểu | Quy tắc |
| --- | --- | --- |
| `labels` | mapping | Đúng 12 khoá `C01`…`C12`, mỗi giá trị là `need`, `solution` hoặc `constraint` |
| `rewrites` | danh sách | **Đúng một** mục `{id, need}` cho mỗi câu bạn gắn nhãn `solution`, không thừa không thiếu |
| `rewrites[].need` | chuỗi ≥30 ký tự | Nhu cầu phía sau giải pháp đó, viết thành kết quả cho người cụ thể. **Không** được nhắc lại cách làm khách đề xuất: bộ chấm kiểm một danh sách từ gồm tên công cụ, sản phẩm hay cách làm trong câu gốc (vd. "tự động duyệt") và các cách gọi khác của chúng (vd. "bảng điều khiển" cho dashboard, "trí tuệ nhân tạo" cho AI), so không dấu, không phân biệt hoa thường, theo ranh giới từ |

**Phần thân** là ghi chú gửi đội trước khi ước lượng: với mỗi giải pháp, ai hưởng lợi, vấn đề lớn cỡ nào (con số khách
đã nói), câu hỏi lại khách, phương án khác, cái giá nếu làm y như khách nói, ràng buộc liên quan, chỉ số đo. Phần thân
≥400 ký tự và không quá giới hạn của judge (3.000 ký tự sau chuẩn hoá).

## Tiêu chí đạt

`test_need_vs_solution.py`, chấm xác định trước, judge sau:

- `test_labels_accepted`: đủ 12 nhãn hợp lệ, mỗi nhãn nằm trong tập chấp nhận của câu đó. Test báo câu nào sai nhãn.
- `test_rewrites_for_every_solution`: mỗi câu gắn nhãn `solution` có đúng một nhu cầu viết lại ≥30 ký tự, và nhu cầu đó
  không nhắc lại cách làm của câu gốc.
- `test_needs_judge`: phần thân chấm bằng LLM-judge
  local (`fdesoft.advise`, model mặc định `qwen2.5:3b`) theo rubric 6 mục (`rubric.yaml`), ngưỡng 3, **chỉ để tham
  khảo**: đạt thì PASS, dưới ngưỡng thì XFAIL kèm báo cáo, máy chậm hay
  không có Ollama thì SKIP kèm lý do. Các test xác định ở trên quyết định bài đạt hay chưa.

Rubric, nguyên văn:

| Mục | Tiêu chí |
| --- | --- |
| `beneficiary` | Nêu đích danh một nhóm người của khách (khách hàng, thẩm định viên, trưởng phòng) và việc họ cần làm được. |
| `figure` | Dẫn lại một con số khách đã nói trong buổi khảo sát để cho thấy vấn đề lớn cỡ nào. |
| `question` | Có một câu hỏi bắt đầu bằng chữ Vì sao, viết sẵn để hỏi lại khách. |
| `alternative` | Đề xuất một phương án khác rẻ hơn hoặc nhanh hơn giải pháp khách nêu. |
| `wasted_effort` | Nêu thời gian hoặc chi phí bị lãng phí nếu làm y như giải pháp khách nêu. |
| `rule_link` | Nêu một ràng buộc kỹ thuật hoặc quy định của khách khiến cách làm phải thay đổi. |

Cách judge chấm, giống hệt ở test và ở lệnh tự chấm bên dưới:

- Judge đọc phần thân sau frontmatter, đã chuẩn hoá: NFC, bỏ mọi khối mã rào (` ``` `…` ``` `, kể cả mermaid), gộp dòng
  trống thừa, bỏ khoảng trắng hai đầu. Phần đã chuẩn hoá phải ≥400 ký tự và không quá giới hạn ngữ cảnh của judge
  (3.000 ký tự sau chuẩn hoá; quá thì test fail và báo độ dài).
- Một mục chỉ đạt khi judge trích được một đoạn **gần nguyên văn** trong bài làm bằng chứng (20–300 ký tự, nằm trong tối
  đa 2 đoạn liền nhau, mọi con số khớp, không chép lại lời tiêu chí, không trùng bằng chứng của mục khác, không nằm trong
  đoạn nói với người chấm). Chi tiết ở mục "Judge chấm thế nào" của `setup/fde/SOFT-SKILLS.md`.
- Câu ở thì tương lai ("sẽ…") không chứng minh việc đã làm, nên đề xuất và kế hoạch viết ở thể khẳng định ("Đề xuất: …",
  "Hạn phản hồi: 11/12/2026") thay vì "sẽ…". Mã câu (`C01`…) để ở frontmatter; phần thân gọi giải pháp bằng nội dung ("chatbot Zalo"), vì model judge nhỏ dễ lẫn mã với nội dung.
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
uv run python -m fdesoft judge tracks/fde/modules/11-discovery-requirements/exercises/basic/02-need-vs-solution/starter/needs.md tracks/fde/modules/11-discovery-requirements/exercises/basic/02-need-vs-solution/rubric.yaml
```

## Gợi ý

### Gợi ý 1

Thử bỏ tên công cụ ra khỏi câu. Nếu câu còn lại vẫn nói được ai cần gì, đó là nhu cầu. Nếu câu còn lại rỗng, đó là giải
pháp, và nhu cầu phía sau nó thường nằm ở một câu khác trong danh sách.

### Gợi ý 2

Ràng buộc trả lời câu "điều gì vẫn đúng dù ta chọn cách làm nào".

### Gợi ý 3

Viết phần thân mỗi ý một câu đầy đủ, đoạn ngắn: judge cần trích được nguyên một câu làm bằng chứng.
