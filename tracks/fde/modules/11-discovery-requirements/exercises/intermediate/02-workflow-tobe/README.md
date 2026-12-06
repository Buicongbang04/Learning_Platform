---
title: "Workflow to-be cho Phòng Vật tư: sơ đồ, bảng thay đổi và lý do"
level: intermediate
services: []
files:
  - path: starter/workflow-tobe.md
    note: Bạn viết frontmatter, sơ đồ mermaid và phần giải thích
  - path: rubric.yaml
    note: Rubric judge dùng (đăng nguyên văn bên dưới)
  - path: tests/test_workflow_tobe.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/11-discovery-requirements/exercises/intermediate/02-workflow-tobe -q
---

## Mục tiêu

Bản as-is cho biết việc đang chạy thế nào. Bản to-be là đề xuất của bạn: bước nào bỏ, bước nào tự động, bước nào **giữ
nguyên vì quy định**, ai chịu trách nhiệm bước mới, và đo bằng gì để biết nó tốt hơn. Một to-be thuyết phục được khách
không phải sơ đồ đẹp nhất. Nó là sơ đồ mà mỗi thay đổi gắn với một nỗi đau khách đã nói, và không quên người nào trong
workflow cũ.

## Đề bài

Dùng lại transcript hư cấu của bài basic 01:
`tracks/fde/modules/11-discovery-requirements/exercises/basic/01-workflow-asis/tests/fixtures/interview-vattu.md`
(Phòng Vật tư, Bệnh viện Đa khoa An Phú; mã lượt `L01`…`L33`). Làm bài basic 01 trước.

Viết `starter/workflow-tobe.md` cho cùng khách.

**Frontmatter:**

| Trường | Kiểu | Quy tắc |
| --- | --- | --- |
| `actors` | danh sách `{id, name}` | `id` là id mermaid (chữ cái đầu, rồi chữ, số hoặc `_`), không trùng; mỗi `id` phải là một nút, hoặc một `subgraph` có ít nhất một nút, trong sơ đồ |
| `actors` (phủ) | | Có đủ **6 actor bắt buộc** của workflow như bài basic 01 (quy chế bệnh viện và Luật Đấu thầu không đổi, nên to-be vẫn cần họ). So `name` theo cùng quy tắc và tập cách gọi của bài basic 01 |
| `changes` | danh sách ≥4 mục | Bảng thay đổi as-is → to-be, mỗi mục `{asis, tobe, line, quote}` |
| `changes[].asis`, `changes[].tobe` | chuỗi ≥10 ký tự | Cách làm cũ và cách làm mới |
| `changes[].line` | chuỗi | Mã lượt nói của **khách** trong transcript cho thấy vì sao phải đổi (không được là câu hỏi của `Minh (FDE)`) |
| `changes[].quote` | chuỗi | ≥15 ký tự, chép nguyên văn từ lượt `line` (so sau khi gộp khoảng trắng) |

**Phần thân:**

1. Đúng **một** khối ` ```mermaid ` vẽ to-be. Bộ chấm đọc khối này bằng một parser nhỏ, chỉ hiểu tập con cú pháp sau
   (dòng khác thì test fail và nêu dòng đó):
   - dòng đầu `flowchart` hoặc `graph` kèm hướng `TD`, `TB`, `LR`, `RL`, `BT`;
   - nút `id` kèm hình tuỳ chọn: `[..]`, `(..)`, `{..}` (nút quyết định), `([..])`, `[(..)]`, `((..))`, `{{..}}`,
     `[/../]`, `>..]`; nhãn không chứa dấu đóng của chính hình đó;
   - cạnh `-->`, `---`, `-.->`, `==>`, `-- chữ -->`, có thể kèm nhãn `|chữ|` sau mũi tên; nối chuỗi `A --> B --> C`
     được; **không** hỗ trợ `&`;
   - `subgraph id` hoặc `subgraph id[nhãn]` … `end`, lồng được;
   - bỏ qua dòng trống, `%%` chú thích, `classDef`, `class`, `style`, `linkStyle`, `click`, `direction`.

   Sơ đồ cần ≥8 nút (id subgraph không tính là nút), ≥1 nút quyết định `{..}`, và **không có nút mồ côi** (nút không có
   cạnh nào).
2. Phần giải thích (mọi thứ ngoài khối mermaid) là lý do của các thay đổi: vấn đề của as-is, ai phụ trách bước mới,
   điểm chờ nào rút ngắn, bước nào giữ nguyên và vì sao, rủi ro, chỉ số so sánh. Phần này ≥400 ký tự và là phần judge
   chấm. Khối mermaid không được đưa cho judge.

## Tiêu chí đạt

`test_workflow_tobe.py`, chấm xác định trước, judge sau:

- `test_flowchart_parses`: đúng một khối mermaid, parse được theo cú pháp trên, ≥8 nút, ≥1 nút quyết định.
- `test_every_actor_has_node`: mọi `actors[].id` là một nút hoặc một subgraph có nút.
- `test_no_orphan_nodes`: mọi nút có ít nhất một cạnh.
- `test_required_actors_kept`: `actors` phủ 6 actor bắt buộc (chỉ báo thiếu bao nhiêu).
- `test_changes_anchored`: ≥4 thay đổi, mỗi thay đổi neo vào một lượt nói của khách bằng trích dẫn nguyên văn.
- `test_workflow_tobe_judge`: phần giải thích đạt ít nhất 4 trên 7 mục của rubric (`rubric.yaml`), chấm bằng LLM-judge
  local (`fdesoft.judge`, model mặc định `qwen2.5:3b`). Không có Ollama hay model thì test skip kèm lệnh `ollama pull`;
  phần xác định vẫn chấm.

Rubric, nguyên văn:

| Mục | Tiêu chí |
| --- | --- |
| `pain_number` | Nêu một vấn đề của as-is kèm con số khách đã nói, ví dụ số ngày chờ, số phiếu hoặc số cuộc gọi. |
| `new_owner` | Nêu tên vai trò cụ thể chịu trách nhiệm một bước mới hoặc một bước đã đổi. |
| `wait_cut` | Nêu một điểm chờ được rút ngắn, kèm thời gian trước và sau thay đổi. |
| `kept_step` | Nêu một bước được giữ nguyên và lý do giữ là quy định hoặc chữ ký bắt buộc. |
| `risk` | Nêu một rủi ro của to-be và việc làm để giảm rủi ro đó. |
| `metric` | Nêu một chỉ số dùng để so to-be với as-is, kèm giá trị hiện tại của chỉ số đó. |
| `system_split` | Nói rõ trong cùng một bước, việc nào hệ thống tự làm và việc nào người vẫn phải làm. |

Judge chỉ cho một mục đạt khi trích được một đoạn **gần nguyên văn** trong phần giải thích làm bằng chứng (20–600 ký tự,
nằm trong tối đa 2 đoạn liền nhau, mọi con số khớp, không chép lại lời tiêu chí, không trùng bằng chứng của mục khác,
không nằm trong đoạn nói với người chấm). Câu ở thì tương lai ("sẽ…") không chứng minh việc đã làm. Chi tiết ở mục "Judge
chấm thế nào" của `setup/fde/SOFT-SKILLS.md`. Lệnh `uv run python -m fdesoft judge <bài> <rubric>` chấm cả tệp, kể cả khối
mermaid; muốn tự chấm đúng như test, chép phần giải thích sang một tệp riêng rồi chấm tệp đó.

## Gợi ý

### Gợi ý 1

Bắt đầu từ bảng thay đổi, không từ sơ đồ: mỗi thay đổi phải trả lời được "khách đã nói câu nào khiến ta đổi chỗ này".
Thay đổi không neo được vào lời khách thường là ý thích của người thiết kế.

### Gợi ý 2

Đi lại các bàn giao và các chữ ký trong as-is. Với mỗi cái, hỏi: bỏ nó thì ai chịu trách nhiệm, và quy định có cho bỏ
không.

### Gợi ý 3

Dùng `subgraph` cho mỗi actor (swimlane) là cách gọn để thoả quy tắc "mọi actor có nút".
