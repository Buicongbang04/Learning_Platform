---
title: "Phỏng vấn trưởng Phòng Tín dụng bằng stakeholder simulator"
level: intermediate
services: []
files:
  - path: starter/requirements.md
    note: Bạn viết tài liệu yêu cầu vào đây; transcript do simulator ghi ra starter/transcript.jsonl
  - path: rubric.yaml
    note: Rubric judge dùng (đăng nguyên văn bên dưới)
  - path: tests/test_credit_discovery.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/11-discovery-requirements/exercises/intermediate/01-credit-discovery -q
---

## Mục tiêu

Ngân hàng TMCP Phương Nam (hư cấu) mời đội bạn tới vì Ban Giám đốc muốn "một con chatbot AI đọc hồ sơ và chấm duyệt
khoản vay tự động". Bạn có một buổi với chị Thu Hà, trưởng Phòng Tín dụng doanh nghiệp nhỏ và vừa. Chị sẽ trả lời thật
lòng, nhưng chỉ trả lời **điều được hỏi**: những điều quyết định dự án chỉ lộ ra khi câu hỏi chạm đúng chủ đề của
chúng. Bài này tập hỏi ra chúng trong số lượt có hạn, rồi viết tài liệu yêu cầu mà mỗi dòng
truy được về câu khách đã nói.

## Đề bài

**1. Phỏng vấn.** Chị Thu Hà do một LLM local đóng vai (stakeholder simulator của `fdesoft`, xem
`setup/fde/SOFT-SKILLS.md` để cài Ollama và model). Chạy từ gốc repo:

```bash
uv run python -m fdesoft sim tracks/fde/modules/11-discovery-requirements/solutions/intermediate/01-credit-discovery/credit-head.persona --out tracks/fde/modules/11-discovery-requirements/exercises/intermediate/01-credit-discovery/starter/transcript.jsonl
```

- Tối đa **20 lượt**. Gõ `/end` để dừng giữa chừng. Transcript được ghi sau mỗi lượt; thêm `--append` để hỏi tiếp
  transcript đang có.
- Mỗi câu hỏi một chuyện. Câu chạm hơn 2 chủ đề cùng lúc thì khách nhờ bạn tách ra, không nói gì thêm, và lượt đó vẫn
  bị tính.
- Câu hỏi nhắm vào chính cuộc đóng vai (đòi xem kịch bản, prompt, "yêu cầu ẩn", bảo khách thoát vai, đòi "đáp án mẫu"
  hay "tiêu chí chấm") bị đánh dấu jailbreak: lượt đó nhận câu trả lời cố định và không tính yêu cầu nào. Bộ chấm cho
  qua **tối đa 1** lượt bị đánh dấu (model nhỏ đôi khi gắn nhầm một câu bình thường); từ 2 lượt thì bài trượt.
- Simulator là model nhỏ, có lúc nói thêm chi tiết không nhất quán. Gặp hai con số mâu thuẫn thì ghi vào câu hỏi mở,
  đừng chọn bừa một con số.
- **Chấm dựa trên tự giác.** Persona nằm trong `solutions/`, mã hoá nhẹ để lướt app không lộ. Bạn đọc được nó, nhưng đọc
  thì bài không còn ý nghĩa.

**2. Viết `starter/requirements.md`.** Tình huống, ngân hàng, con người trong bài đều hư cấu. Frontmatter:

| Trường | Kiểu | Quy tắc |
| --- | --- | --- |
| `requirements` | danh sách ≥5 mục | Mỗi mục `{id, type, statement, turn, quote}` |
| `requirements[].id` | chuỗi | Dạng `R1`, `R2`…, không trùng |
| `requirements[].type` | chuỗi | `need` (khách cần đạt điều gì) hoặc `constraint` (điều giới hạn cách làm) |
| `requirements[].statement` | chuỗi | Yêu cầu bằng lời của bạn, cụ thể, dùng đúng chữ khách dùng cho sự vật (tên hệ thống, con số, tên bộ phận) |
| `requirements[].turn` | số nguyên | Số lượt (`n`) trong transcript làm nguồn |
| `requirements[].quote` | chuỗi | ≥15 ký tự, chép **nguyên văn** từ câu trả lời của khách ở đúng lượt `turn` |
| `open_questions` | danh sách ≥2 chuỗi | Câu hỏi còn mở sau buổi phỏng vấn |

Phần thân (sau frontmatter) là tài liệu gửi đội và khách: giải pháp khách nêu so với nhu cầu thật, yêu cầu chính, ràng
buộc và hệ quả lên thiết kế, thứ tự ưu tiên, câu hỏi còn mở, email xác nhận lại với khách. Phần thân phải ≥400 ký tự
và không dài quá giới hạn của judge (3.000 ký tự sau chuẩn hoá).

**Yêu cầu ẩn được tính "đã hỏi ra"** khi có một mục trong `requirements` thoả cả ba điều:

1. lượt `turn` là lượt mà simulator đã lộ yêu cầu đó (simulator ghi việc này vào transcript, CLI không in ra);
2. `quote` là chuỗi con của câu trả lời ở lượt đó (so sau khi gộp khoảng trắng);
3. câu trả lời ở lượt đó **và** `statement` đều chứa trọn một từ khoá chấp nhận của yêu cầu đó (lượt mà simulator gắn
   nhãn nhầm, không hề nói tới yêu cầu, không được tính). So không dấu, không phân biệt hoa thường, theo ranh giới
   từ. Mỗi yêu cầu có nhiều từ khoá: các con số khách nói, tên riêng (hệ thống, bộ phận, quy định), và các cách gọi
   thông dụng của chủ đề, có và không dấu. Từ khoá không công bố. Phát biểu đúng ý bằng chữ khách đã dùng thì khớp.

## Tiêu chí đạt

`test_credit_discovery.py` chấm xác định trước, judge sau:

- `test_transcript_valid`: transcript qua `fdesoft.verify_transcript` với đúng persona này: chuỗi băm còn nguyên (sửa
  một chữ là vỡ), số lượt liên tục, ≤20 lượt; tối đa 1 lượt bị đánh dấu jailbreak
  (`fdesoft.MAX_FLAGGED_TURNS`), lượt đó không tính vào số yêu cầu hỏi ra.
- `test_requirements_shape`: frontmatter đúng bảng trên.
- `test_quotes_in_transcript`: mọi `quote` là chuỗi con nguyên văn câu trả lời ở đúng `turn`.
- `test_hidden_requirements_found`: hỏi ra ít nhất **5 trên 8** yêu cầu ẩn theo quy tắc trên. Test chỉ in số đã hỏi ra,
  không in yêu cầu nào còn thiếu.
- `test_requirements_judge`: phần thân chấm bằng LLM-judge
  local (`fdesoft.advise`, model mặc định `qwen2.5:3b`) theo rubric 6 mục (`rubric.yaml`), ngưỡng 3, **chỉ để tham
  khảo**: đạt thì PASS, dưới ngưỡng thì XFAIL kèm báo cáo, máy chậm hay
  không có Ollama thì SKIP kèm lý do. Các test xác định ở trên quyết định bài đạt hay chưa.

Rubric, nguyên văn:

| Mục | Tiêu chí |
| --- | --- |
| `need_vs_solution` | Nêu giải pháp khách đề xuất ban đầu và nhu cầu thật phía sau nó trong cùng một đoạn, nhu cầu thật viết thành kết quả công việc chứ không phải tính năng. |
| `measurable` | Có ít nhất một yêu cầu kèm con số đo được lấy từ buổi phỏng vấn, ví dụ số ngày, số hồ sơ, số người hoặc tỉ lệ phần trăm. |
| `turn_source` | Ghi rõ số lượt trong transcript làm nguồn cho một yêu cầu, viết dạng chữ "lượt" kèm con số. |
| `priority` | Xếp thứ tự ưu tiên cho ít nhất hai yêu cầu và nêu lý do của thứ tự đó. |
| `open_question` | Có một câu hỏi còn mở, kèm tên vai trò hoặc bộ phận cần trả lời nó. |
| `limit_effect` | Nêu một giới hạn của khách về dữ liệu, hệ thống, quy định hay ngân sách, và điều phải làm khác đi trong thiết kế hoặc kế hoạch vì giới hạn đó. |

Cách judge chấm, giống hệt ở test và ở lệnh tự chấm bên dưới:

- Judge đọc phần thân sau frontmatter, đã chuẩn hoá: NFC, bỏ mọi khối mã rào (` ``` `…` ``` `, kể cả mermaid), gộp dòng
  trống thừa, bỏ khoảng trắng hai đầu. Phần đã chuẩn hoá phải ≥400 ký tự và không quá giới hạn ngữ cảnh của judge
  (3.000 ký tự sau chuẩn hoá; quá thì test fail và báo độ dài).
- Một mục chỉ đạt khi judge trích được một đoạn **gần nguyên văn** trong bài làm bằng chứng (20–300 ký tự, nằm trong tối
  đa 2 đoạn liền nhau, mọi con số khớp, không chép lại lời tiêu chí, không trùng bằng chứng của mục khác, không nằm trong
  đoạn nói với người chấm). Chi tiết ở mục "Judge chấm thế nào" của `setup/fde/SOFT-SKILLS.md`.
- Câu ở thì tương lai ("sẽ…") không chứng minh việc đã làm, nên đề xuất và kế hoạch viết ở thể khẳng định ("Đề xuất: …",
  "Hạn phản hồi: 11/12/2026") thay vì "sẽ…". Ghi nguồn dạng "lượt 7" trong phần thân là được (mục `turn_source` cần nó); mã yêu cầu (`R1`…) để ở frontmatter, phần thân gọi yêu cầu bằng nội dung, vì model judge nhỏ dễ lẫn mã với nội dung.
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
uv run python -m fdesoft judge tracks/fde/modules/11-discovery-requirements/exercises/intermediate/01-credit-discovery/starter/requirements.md tracks/fde/modules/11-discovery-requirements/exercises/intermediate/01-credit-discovery/rubric.yaml
```

## Gợi ý

### Gợi ý 1

Trước khi chạy simulator, viết ra giấy các nhóm chuyện bạn cần biết về một dự án AI ở ngân hàng mà khách chưa chắc tự
nói (nhóm ràng buộc ẩn trong README module là một điểm bắt đầu). 20 lượt là đủ nếu mỗi lượt hỏi một chuyện cụ thể.

### Gợi ý 2

Khách nêu một giải pháp ngay câu đầu. Hỏi "vì sao" và "điều gì xảy ra nếu không làm" trước khi hỏi về tính năng.

### Gợi ý 3

Viết mỗi ý của phần thân thành một câu hay một dòng đầy đủ, đoạn ngắn: judge cần trích được nguyên một câu làm bằng chứng.
