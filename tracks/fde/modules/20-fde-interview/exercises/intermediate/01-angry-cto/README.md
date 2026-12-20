---
title: "Nhập vai: họp với CTO đang khó chịu sau sự cố"
level: intermediate
services: []
files:
  - path: starter/followup.md
    note: Bạn ghi lo ngại hỏi ra được, cam kết, và viết thư sau cuộc họp
  - path: rubric.yaml
    note: Rubric judge dùng (đăng nguyên văn bên dưới)
  - path: tests/test_angry_cto.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/20-fde-interview/exercises/intermediate/01-angry-cto -q
---

## Mục tiêu

Vòng phỏng vấn FDE thường có một phần nhập vai: người phỏng vấn đóng vai khách đang giận sau sự cố, và chấm cách bạn hỏi,
nghe, cam kết. Câu "chúng tôi xin lỗi và sẽ cố gắng" là trượt. Bài này họp với một CTO giả (simulator của `fdesoft`, model
local), hỏi ra những lo ngại thật đằng sau cơn giận, rồi viết thư sau cuộc họp với cam kết cụ thể.

## Đề bài

Bối cảnh (hư cấu): trợ lý rà soát hợp đồng của công ty bạn chạy ở trung tâm dữ liệu của Tổng công ty Bảo hiểm Sao Mai đã ngừng
6 tiếng hôm thứ Hai, đúng tuần chốt sổ cuối tháng; Ban Pháp chế phải rà tay hơn 200 hợp đồng. CTO, anh Quang, gọi
họp. Anh có **6 lo ngại** chỉ nói ra khi được hỏi đúng chuyện.

1. Họp với khách giả (tối đa 16 lượt), mỗi lượt một câu hỏi:

   ```bash
   uv run python -m fdesoft sim tracks/fde/modules/20-fde-interview/solutions/intermediate/01-angry-cto/cto.persona --out tracks/fde/modules/20-fde-interview/exercises/intermediate/01-angry-cto/starter/transcript.jsonl
   ```

   Đừng đọc tệp `.persona` hay transcript mẫu trong `solutions/` trước khi họp (dựa trên tự giác, như module 11).
2. Viết `starter/followup.md`:
   - `concerns`: mỗi lo ngại hỏi ra được là `{statement, turn, quote}`: phát biểu bằng chữ của khách, số lượt, và một trích dẫn
     nguyên văn (≥ 15 ký tự) từ câu trả lời ở lượt đó.
   - `commitments`: ≥ 3 việc `{what, owner, due}` (`due` dạng `YYYY-MM-DD`), chia cho ít nhất 2 người.
   - Phần thân: thư gửi anh Quang sau cuộc họp (≥ 500, ≤ 3.000 ký tự sau chuẩn hoá), nêu tên mọi người chịu trách nhiệm.

Luật đếm lo ngại như module 11 (`fdesoft.discovered`): lượt đó phải lộ lo ngại, trích dẫn nguyên văn, và cả phát biểu lẫn
câu trả lời chứa từ khoá của lo ngại. Tối đa một lượt bị gắn cờ jailbreak được bỏ qua.

## Tiêu chí đạt

`tests/test_angry_cto.py`:

- `test_transcript_valid`, `test_quotes_in_transcript`.
- `test_hidden_concerns_found`: ≥ 4/6 lo ngại.
- `test_commitments`, `test_body_names_owners`.
- `test_followup_judge`: thư chấm bằng LLM-judge local theo rubric 6 mục, ngưỡng 3, **chỉ để tham khảo**; với `SOLUTION=1`, thư
  mẫu phải đạt ngưỡng + 2 và một thư xin lỗi chung chung phải trượt.

Rubric, nguyên văn (cố ý chung, để không lộ lo ngại ẩn):

| Mục | Tiêu chí |
| --- | --- |
| `impact` | Mở đầu bằng điều khách đã phải chịu trong sự cố, có con số cụ thể. |
| `answers` | Mỗi lo ngại của khách được trả lời bằng một việc cụ thể, có người chịu trách nhiệm và ngày. |
| `authority` | Chỉ ra việc nằm ngoài quyền của nhóm triển khai và nêu tên người có quyền quyết việc đó. |
| `before_next` | Liệt kê tài liệu sẽ chuyển cho đối phương trước buổi kế tiếp kèm hạn. |
| `tone` | Giọng văn bình tĩnh, nhận phần lỗi của mình, không đổ lỗi cho người khác hay cho khách. |
| `next_step` | Kết thúc bằng một đề nghị cụ thể cho lần trao đổi tiếp theo, có thời điểm. |

## Gợi ý

### Gợi ý 1

Cơn giận là triệu chứng. Hỏi về việc đã xảy ra, từng chuyện một, ví dụ anh biết sự cố bằng cách nào. Các lo ngại còn lại
bạn tự tìm.

### Gợi ý 2

Câu hỏi gộp nhiều chuyện một lúc bị khách từ chối trả lời. Một lượt một chuyện.
