---
title: "Workflow as-is của Phòng Vật tư bệnh viện từ transcript phỏng vấn"
level: basic
services: []
files:
  - path: starter/workflow-asis.md
    note: Bạn điền frontmatter (và ghi chú ở phần thân nếu muốn)
  - path: tests/fixtures/interview-vattu.md
    note: Transcript phỏng vấn và quan sát (hư cấu)
  - path: tests/test_workflow_asis.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/11-discovery-requirements/exercises/basic/01-workflow-asis -q
---

## Mục tiêu

Trước khi đề xuất bất cứ thứ gì, FDE phải vẽ lại được việc khách **đang** làm: ai làm, trên công cụ gì, giấy tờ đi qua
tay ai, và nằm chờ ở đâu. Bản as-is tốt không phải sơ đồ "nên là", mà là bản khách đọc và nói "đúng, chỗ này còn tệ hơn".
Mỗi bước trong đó truy được về một câu khách đã nói hay một điều bạn đã tận mắt thấy. Bài này dựng bản as-is đó ở dạng
có cấu trúc từ một buổi phỏng vấn và quan sát.

## Đề bài

`tests/fixtures/interview-vattu.md` là transcript buổi phỏng vấn kèm quan sát tại Phòng Vật tư của Bệnh viện Đa khoa An
Phú. Tình huống, bệnh viện, con người và số liệu đều **hư cấu**. Mỗi lượt nói có mã `L01`…`L33`. Lượt `Ghi chú FDE` là
điều người phỏng vấn quan sát được.

Điền frontmatter của `starter/workflow-asis.md`:

| Trường | Kiểu | Quy tắc |
| --- | --- | --- |
| `actors` | danh sách `{name}` | Mọi người hay bộ phận tham gia workflow; `name` không trùng |
| `systems` | danh sách `{name}` | Mọi công cụ, kênh hay giấy tờ mà việc đi qua; `name` không trùng |
| `steps` | danh sách ≥8 mục | Mỗi mục `{id, actor, system, action, line, quote}` |
| `steps[].id` | chuỗi | `S1`, `S2`…, không trùng |
| `steps[].actor`, `steps[].system` | chuỗi | Bằng đúng một `name` trong `actors` / `systems` |
| `steps[].action` | chuỗi | Việc được làm ở bước đó |
| `steps[].line`, `waits[].line` | chuỗi | Mã lượt nói làm nguồn, vd. `L08`; **không** được là câu hỏi của người phỏng vấn (`Minh (FDE)`) |
| `steps[].quote`, `waits[].quote` | chuỗi | ≥15 ký tự, chép **nguyên văn** từ lượt `line` (so sau khi gộp khoảng trắng) |
| `waits` | danh sách ≥3 mục | Điểm chờ, mỗi mục `{after, duration, line, quote}` |
| `waits[].after` | chuỗi | `id` của bước mà sau đó việc phải chờ |
| `waits[].duration` | chuỗi | Thời gian chờ theo lời khách, vd. `3–5 ngày` |

Phần thân tự do: tóm tắt đường đi dài nhất, các điểm bàn giao, điều còn chưa rõ cần hỏi lại.

**Phủ workflow** (tập chấp nhận ở `solutions/basic/01-workflow-asis/key.yaml`; chấm dựa trên tự giác, đừng mở trước khi
làm xong):

- Transcript có **6 actor** và **5 hệ thống** (công cụ, kênh, giấy tờ) mà workflow không thể thiếu. Một actor hay hệ
  thống bắt buộc được tính khi có một `name` chứa trọn một cách gọi của nó (so không dấu, không phân biệt hoa thường,
  theo ranh giới từ). Cách gọi chấp nhận gồm mọi tên transcript dùng cho nó và các viết tắt thông dụng. Thêm actor hay
  hệ thống ngoài danh sách bắt buộc thì không bị trừ.
- Workflow từ lúc khoa cần vật tư tới lúc khoa nhận được vật tư có **7 giai đoạn**. Mỗi giai đoạn phải có ít nhất một
  bước có `line` là một lượt nói mô tả giai đoạn đó.
- Ít nhất **3 điểm chờ** neo vào 3 lượt nói khác nhau mà khách mô tả việc phải chờ.

## Tiêu chí đạt

`test_workflow_asis.py` (không cần Ollama):

- `test_frontmatter_shape`: đủ trường, đúng kiểu như bảng; mỗi bước dùng đúng tên actor và hệ thống đã khai; `after`
  trỏ tới một bước có thật.
- `test_quotes_anchored`: mọi `line` là mã lượt có thật và không phải câu hỏi của người phỏng vấn; mọi `quote` là chuỗi
  con nguyên văn của lượt đó.
- `test_actors_and_systems_covered`: phủ 6 actor và 5 hệ thống bắt buộc. Test chỉ báo còn thiếu bao nhiêu, không báo
  thiếu cái nào.
- `test_stages_and_waits_covered`: các bước phủ 7 giai đoạn; ≥3 điểm chờ neo vào lượt có mô tả việc chờ.

## Gợi ý

### Gợi ý 1

Đọc transcript hai lần. Lần đầu theo một tờ phiếu, từ lúc nó được viết ra tới lúc vật tư tới khoa, và ghi mỗi lần nó đổi
tay. Lần hai đọc riêng các lượt `Ghi chú FDE` và các câu khách kể chuyện cụ thể: chúng thường lộ ra công cụ và người mà
câu trả lời "chuẩn" bỏ qua.

### Gợi ý 2

Workflow có nhánh. Một tờ phiếu không phải lúc nào cũng đi cùng một đường.
