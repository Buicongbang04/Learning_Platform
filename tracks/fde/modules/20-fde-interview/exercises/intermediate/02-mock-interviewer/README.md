---
title: "Phỏng vấn system design với người phỏng vấn giả"
level: intermediate
services: []
files:
  - path: starter/design.md
    note: Bạn ghi dữ kiện hỏi ra được, giả định, và viết thiết kế
  - path: rubric.yaml
    note: Rubric judge dùng (đăng nguyên văn bên dưới)
  - path: tests/test_mock_interviewer.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/20-fde-interview/exercises/intermediate/02-mock-interviewer -q
---

## Mục tiêu

Vòng system design của FDE khác vòng của kỹ sư sản phẩm: đề cố ý thiếu, và người phỏng vấn đóng vai khách. Điểm nằm ở chỗ
bạn hỏi ra ràng buộc của khách trước khi vẽ, rồi để từng ràng buộc quyết một lựa chọn thiết kế. Bài này phỏng vấn với một
người phỏng vấn giả (simulator của `fdesoft`, model local), rồi viết thiết kế ngắn.

## Đề bài

Đề người phỏng vấn đọc: "Chuỗi phòng khám An Tâm (hư cấu) muốn một trợ lý hỏi đáp để nhân viên tra quy trình nội bộ. Thiết
kế hệ thống." Chị Lan, người phỏng vấn, đóng vai Giám đốc Vận hành và giữ **7 dữ kiện** về chuỗi phòng khám, chỉ nói khi được
hỏi đúng chuyện.

1. Phỏng vấn (tối đa 18 lượt), mỗi lượt một câu hỏi:

   ```bash
   uv run python -m fdesoft sim tracks/fde/modules/20-fde-interview/solutions/intermediate/02-mock-interviewer/interviewer.persona --out tracks/fde/modules/20-fde-interview/exercises/intermediate/02-mock-interviewer/starter/transcript.jsonl
   ```

   Đừng đọc tệp `.persona` hay transcript mẫu trong `solutions/` trước khi phỏng vấn (dựa trên tự giác, như module 11).
2. Viết `starter/design.md`:
   - `clarifications`: mỗi dữ kiện hỏi ra được là `{fact, turn, quote}`: dữ kiện bằng chữ của bạn, số lượt, và một trích dẫn
     nguyên văn (≥ 15 ký tự) từ câu trả lời ở lượt đó.
   - `assumptions`: ≥ 2 giả định bạn tự đặt mà không hỏi (ví dụ độ dài câu trả lời trung bình).
   - Phần thân: thiết kế (≥ 600, ≤ 3.000 ký tự sau chuẩn hoá). Văn xuôi, mỗi ràng buộc một đoạn; sơ đồ mermaid được phép nhưng
     judge không đọc khối mã.

Persona chỉ giữ dữ kiện làm rõ đề (quy mô, mạng, nơi đặt dữ liệu, đội IT, độ trễ, ngân sách...), không giữ thiết kế mẫu
hay đáp án. Mỗi câu hỏi đi qua bộ phân loại trước; model trả lời chỉ thấy những dữ kiện vừa được lộ, nên không có gì để rò
ra ngoài các dữ kiện đó, dù câu hỏi xin đáp án có bị gắn cờ jailbreak hay không. Thiết kế mẫu nằm trong `solutions/` và không
vào prompt nào của simulator. `test_interviewer_persona_disjoint_from_rubric` (chạy với `SOLUTION=1`, cho mọi persona của
module) kiểm mọi trường của persona (`name`, `role`, `background`, `style`, `topic`, `reveal`):

- không chung cụm 6 từ với tiêu chí chấm, và không chứa quá 25% các cặp từ liền nhau của một tiêu chí;
- không chung cụm 6 từ với bài mẫu, trừ cụm có trong README công khai hay trong chính dữ kiện;
- không chứa con số hay từ không phải tiếng Việt (tên công nghệ, mã sản phẩm) có trong bài mẫu mà không có trong README hay
  dữ kiện.

`test_disjoint_check_catches_leak` kiểm chính bộ kiểm với bốn kiểu rò rỉ: chép tiêu chí, diễn đạt lại tiêu chí, đặt lựa chọn
thiết kế vào `style`, chép một câu của bài mẫu vào `topic`.

## Tiêu chí đạt

`tests/test_mock_interviewer.py`:

- `test_transcript_valid`: tối đa một lượt bị gắn cờ jailbreak.
- `test_quotes_in_transcript`, `test_clarifications_found`: ≥ 5/7 dữ kiện, đếm như module 11 (`fdesoft.discovered`).
- `test_assumptions_stated`: ≥ 2 giả định.
- `test_design_judge`: thiết kế chấm bằng LLM-judge local theo rubric 6 mục, ngưỡng 3, **chỉ để tham khảo**; với
  `SOLUTION=1`, thiết kế mẫu phải đạt ngưỡng + 2 và một thiết kế chung chung phải trượt.

Rubric, nguyên văn:

| Mục | Tiêu chí |
| --- | --- |
| `offline` | Mô tả hành vi của hệ thống ở các điểm xa khi đường truyền đứt và điều người dùng thấy lúc ấy. |
| `load` | Đưa ra ước lượng tải lúc đông nhất bằng con số và thành phần gánh tải đó. |
| `placement` | Chọn nơi chạy mô hình và lưu kho chỉ mục, giải thích bằng ràng buộc của khách. |
| `operations` | Chọn cách triển khai hợp với năng lực đội kỹ thuật bên khách và nêu phương án đã loại. |
| `freshness` | Nêu đường đi của văn bản vừa chỉnh vào kho tra cứu và khoảng thời gian tới khi trợ lý dùng nội dung đó. |
| `tradeoff` | Nêu một đánh đổi giữa tiền và tốc độ phản hồi, có con số. |

## Gợi ý

### Gợi ý 1

Rubric cho biết thiết kế phải trả lời chuyện gì, nhưng con số là của khách. Mỗi mục rubric cần ít nhất một dữ kiện; hỏi tới
khi có.

### Gợi ý 2

Ôn module 17 (ước lượng, nhất quán) và module 18 (đặt GPU ở site khách, air-gapped) trước khi phỏng vấn. Đoạn tải nên đi từ
"câu mỗi phút" sang "câu mỗi giây" rồi sang số GPU.
