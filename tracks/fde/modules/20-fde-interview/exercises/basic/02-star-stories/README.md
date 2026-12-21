---
title: "Behavioral: bốn câu chuyện STAR từ hiện trường"
level: basic
services: []
files:
  - path: starter/stories.md
    note: Bạn viết bốn câu chuyện ở đây
  - path: rubric.yaml
    note: Rubric judge dùng cho từng câu chuyện (đăng nguyên văn bên dưới)
  - path: tests/test_star_stories.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/20-fde-interview/exercises/basic/02-star-stories -q
---

## Mục tiêu

Vòng behavioral của FDE hỏi "kể về một lần...". Người phỏng vấn nghe ba thứ: bạn tự tay làm gì (không phải "chúng tôi"), bạn
đã chọn gì và vì sao, và kết quả đo được ra sao. Câu chuyện hay nhất là câu chuyện đã chuẩn bị sẵn, nói trong hai phút. Bài
này chuẩn bị bốn câu, mỗi câu cho một năng lực khác nhau.

## Đề bài

Viết `starter/stories.md` từ việc thật của bạn (capstone, việc ở công ty, dự án cá nhân; ẩn tên khách):

- `stories`: đúng 4 mục `{title, competency, result}`.
  - `competency` lấy trong tập `customer-obsession`, `ownership`, `ambiguity`, `conflict`, `delivery-under-pressure`,
    `learning`, mỗi câu một giá trị khác nhau.
  - `result` là kết quả một dòng, có con số.
- Phần thân: đúng 4 mục `## <title>` theo thứ tự frontmatter, mỗi mục 300–900 ký tự (khoảng hai phút nói). Viết văn xuôi theo
  thứ tự STAR: tình huống, nhiệm vụ, hành động, kết quả.

## Tiêu chí đạt

`tests/test_star_stories.py`:

- `test_competencies`, `test_results_have_numbers`, `test_sections_match_stories`: các luật ở trên.
- `test_story_judge[cau-1..4]`: **từng** câu chuyện chấm riêng bằng LLM-judge local theo rubric 4 mục, ngưỡng 2, **chỉ để
  tham khảo**; với `SOLUTION=1`, mỗi câu mẫu phải đạt 3/4 và một câu chung chung phải trượt.

Khác các bài judge khác của track (rubric 6 mục, ngưỡng 3, bài mẫu đạt ngưỡng + 2): model 3B chấm cả bốn câu trong một lần
thì lẫn bằng chứng giữa các câu, nên mỗi câu được chấm riêng trên rubric 4 mục. Giữ biên ngưỡng + 2 ở đây nghĩa là bài mẫu phải
đạt trọn 4/4 ở cả bốn câu (16 mục liền), quá giòn với một model nhỏ; bài dùng biên ngưỡng + 1 cho mỗi câu.

Rubric, nguyên văn:

| Mục | Tiêu chí |
| --- | --- |
| `context` | Mở đầu bằng bối cảnh cụ thể gồm loại khách, việc đang làm và thời điểm. |
| `mine` | Nói rõ người kể tự tay làm việc gì, phân biệt với việc người khác làm. |
| `decision` | Nêu một lựa chọn người kể đã đưa ra và lý do chọn. |
| `measured` | Kết thúc bằng kết quả có con số trước và sau, hoặc có ngày cụ thể. |

## Gợi ý

### Gợi ý 1

Viết "tôi" cho việc bạn làm, gọi tên vai trò cho việc người khác làm ("đội giao diện thêm nút xem nguồn"). Người phỏng vấn
hỏi tiếp "phần của bạn là gì?" khi chỉ nghe "chúng tôi".

### Gợi ý 2

Giữ sẵn một câu về sai lầm của chính bạn (`learning`) và một câu về lần nói "không" với khách (`conflict`): hai câu này gần
như luôn được hỏi ở vòng FDE. Module 14 có cách viết thư sau sự cố, dùng được cho phần kết quả.
