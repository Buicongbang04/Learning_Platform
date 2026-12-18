---
title: "Bản đồ stakeholder và RACI từ hồ sơ dự án"
level: basic
services: []
files:
  - path: starter/stakeholders.md
    note: Bạn điền frontmatter (và vài dòng tóm tắt ở phần thân)
  - path: tests/fixtures/ho-so-du-an.md
    note: Hồ sơ dự án sau tuần khảo sát đầu (hư cấu)
  - path: tests/test_stakeholder_map.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/14-communication-stakeholders/exercises/basic/01-stakeholder-map -q
---

## Mục tiêu

Sau tuần khảo sát đầu, FDE biết tên khoảng mười người ở khách nhưng chưa biết ai thật sự quyết định việc gì. Hậu quả quen
thuộc: xin duyệt cửa sổ bảo trì từ người không có quyền duyệt, gửi phụ lục hợp đồng cho người không ký được, hay họp tiến
độ hằng tuần với người chỉ cần biết hai mốc. Bài này tập đọc hồ sơ dự án như FDE: xếp từng người vào lưới
influence/interest, rồi lập RACI cho sáu quyết định sắp tới, mỗi quyết định có đúng một người chịu trách nhiệm cuối cùng
và người đó phải có quyền thật theo giấy tờ.

## Đề bài

Đọc `tests/fixtures/ho-so-du-an.md`: hồ sơ dự án trợ lý tra cứu hợp đồng ở Bệnh viện Đa khoa An Phước. Bệnh viện, người,
chức danh và quy định đều **hư cấu**. Mỗi dòng có mã: người `S01`…`S10`, quy định `Q01`…`Q03`, quyết định `D1`…`D6`.

Điền frontmatter của `starter/stakeholders.md`:

| Trường | Kiểu | Quy tắc |
| --- | --- | --- |
| `stakeholders` | danh sách | Mỗi người trong hồ sơ đúng một mục `{id, influence, interest, approach}` |
| `id` | chuỗi | Mã người `S..` |
| `influence` | `high` hoặc `low` | Người này có làm dự án đi tiếp hay dừng lại được không: quyền duyệt, ký, phủ quyết, phân bổ người hay tiền |
| `interest` | `high` hoặc `low` | Người này có theo dõi dự án thường xuyên, hoặc bị kết quả của nó tác động hằng ngày không |
| `approach` | chuỗi | Ô tương ứng trên lưới, theo bảng dưới |
| `raci` | danh sách | Mỗi quyết định `D1`…`D6` đúng một mục `{decision, R, A, C, I}` |
| `A` | chuỗi | **Đúng một** mã người: người chịu trách nhiệm cuối cùng, có quyền quyết theo hồ sơ |
| `R`, `C`, `I` | danh sách mã người | `R` ít nhất một người. Mỗi người giữ tối đa một vai trong `R`, `C`, `I` của một quyết định; người `A` có thể đồng thời là `R` nhưng không là `C` hay `I` |

| `influence` | `interest` | `approach` |
| --- | --- | --- |
| `high` | `high` | `manage_closely` (gặp đều, cùng quyết) |
| `high` | `low` | `keep_satisfied` (gửi đúng thứ cần duyệt, sớm, gọn) |
| `low` | `high` | `keep_informed` (cập nhật đều, lắng nghe phản hồi) |
| `low` | `low` | `monitor` (theo dõi, báo khi cần) |

Hồ sơ không phải lúc nào cũng cho một đáp án duy nhất. Bộ chấm chấp nhận mọi giá trị `influence`/`interest` bảo vệ được
từ hồ sơ cho từng người, và mọi người có quyền quyết theo hồ sơ cho từng quyết định (ví dụ người được uỷ quyền và người
uỷ quyền). Tập chấp nhận nằm ở `solutions/basic/01-stakeholder-map/key.yaml`; chấm dựa trên tự giác, đừng mở trước khi
làm xong. Phần thân không chấm; nên viết vài dòng cách bạn sẽ làm việc với từng nhóm.

## Tiêu chí đạt

`test_stakeholder_map.py` (không cần Ollama):

- `test_everyone_mapped_once`: `stakeholders` có đúng mỗi người trong hồ sơ một lần.
- `test_grid_values`: `influence`, `interest` thuộc `high`/`low`; `approach` khớp ô của lưới theo bảng trên.
- `test_grid_accepted`: `influence` và `interest` của từng người nằm trong tập chấp nhận.
- `test_raci_shape`: `raci` có đúng mỗi quyết định `D1`…`D6` một lần; `A` là đúng một mã người; `R`, `C`, `I` là danh
  sách mã người có thật, `R` không rỗng, không ai giữ hai vai trong `R`/`C`/`I`, người `A` không là `C` hay `I`.
- `test_accountable_has_authority`: người `A` của mỗi quyết định có quyền quyết việc đó theo hồ sơ.

## Gợi ý

### Gợi ý 1

Chức danh to không có nghĩa là có quyền với mọi việc. Với mỗi quyết định, tìm câu trong hồ sơ nói ai "duyệt", "ký",
"chốt" hay "cho phép", và để ý các dòng uỷ quyền.

### Gợi ý 2

"Phải được hỏi ý kiến" và "duyệt" là hai vai khác nhau trong RACI. Người rà hay góp ý trước khi ký không phải người ký.

### Gợi ý 3

Influence là khả năng làm dự án dừng lại, kể cả khi người đó gần như không theo dõi dự án.
