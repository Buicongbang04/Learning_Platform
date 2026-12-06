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
| `rewrites[].need` | chuỗi ≥30 ký tự | Nhu cầu phía sau giải pháp đó, viết thành kết quả cho người cụ thể. **Không** được nhắc lại cách làm khách đề xuất: bộ chấm kiểm một danh sách từ lấy từ chính câu gốc (tên công cụ, tên sản phẩm, cụm như "tự động duyệt"), so không dấu, không phân biệt hoa thường, theo ranh giới từ |

**Phần thân** là ghi chú gửi đội trước khi ước lượng: với mỗi giải pháp, ai hưởng lợi, vấn đề lớn cỡ nào (con số khách
đã nói), câu hỏi lại khách, phương án khác, cái giá nếu làm y như khách nói, ràng buộc liên quan, chỉ số đo. Phần thân
≥400 ký tự và không quá giới hạn của judge (khoảng 5.700 ký tự với rubric này).

## Tiêu chí đạt

`test_need_vs_solution.py`, chấm xác định trước, judge sau:

- `test_labels_accepted`: đủ 12 nhãn hợp lệ, mỗi nhãn nằm trong tập chấp nhận của câu đó. Test báo câu nào sai nhãn.
- `test_rewrites_for_every_solution`: mỗi câu gắn nhãn `solution` có đúng một nhu cầu viết lại ≥30 ký tự, và nhu cầu đó
  không nhắc lại cách làm của câu gốc.
- `test_needs_judge`: phần thân đạt ít nhất 4 trên 7 mục của rubric (`rubric.yaml`), chấm bằng LLM-judge local
  (`fdesoft.judge`, model mặc định `qwen2.5:3b`). Không có Ollama hay model thì test skip kèm lệnh `ollama pull`; phần
  xác định vẫn chấm.

Rubric, nguyên văn:

| Mục | Tiêu chí |
| --- | --- |
| `beneficiary` | Nêu đích danh một nhóm người của khách (khách hàng, thẩm định viên, trưởng phòng) và việc họ cần làm được. |
| `figure` | Dẫn lại một con số khách đã nói trong buổi khảo sát để cho thấy vấn đề lớn cỡ nào. |
| `question` | Có một câu hỏi bắt đầu bằng chữ Vì sao, viết sẵn để hỏi lại khách. |
| `alternative` | Đề xuất một phương án khác rẻ hơn hoặc nhanh hơn giải pháp khách nêu. |
| `wasted_effort` | Nêu thời gian hoặc chi phí bị lãng phí nếu làm y như giải pháp khách nêu. |
| `rule_link` | Nêu một ràng buộc kỹ thuật hoặc quy định của khách khiến cách làm phải thay đổi. |
| `target` | Nêu giá trị hiện tại và giá trị mục tiêu của một chỉ số. |

Judge chỉ cho một mục đạt khi trích được một đoạn **gần nguyên văn** trong bài làm bằng chứng (20–600 ký tự, nằm trong
tối đa 2 đoạn liền nhau, mọi con số khớp, không chép lại lời tiêu chí, không trùng bằng chứng của mục khác, không nằm
trong đoạn nói với người chấm). Câu ở thì tương lai ("sẽ…") không chứng minh việc đã làm. Chi tiết ở mục "Judge chấm thế
nào" của `setup/fde/SOFT-SKILLS.md`. Tự chấm phần thân:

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
Để mã (`C01`…) ở frontmatter, phần thân gọi bằng nội dung: model judge nhỏ dễ lẫn mã với nội dung.
