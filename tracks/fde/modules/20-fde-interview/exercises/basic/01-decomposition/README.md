---
title: "Decomposition interview: từ một câu mơ hồ tới cây việc và mốc đầu"
level: basic
services: []
files:
  - path: starter/decomposition.md
    note: Bạn ghi cây việc, câu hỏi mở, mốc đầu và phần giải thích
  - path: rubric.yaml
    note: Rubric judge dùng (đăng nguyên văn bên dưới)
  - path: tests/test_decomposition.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/20-fde-interview/exercises/basic/01-decomposition -q
---

## Mục tiêu

Vòng decomposition của FDE đưa một câu mơ hồ và cho 30–45 phút. Người phỏng vấn không chấm bạn biết bao nhiêu mô hình, mà
chấm cách bạn chia việc: cây có ranh giới rõ, mỗi lá ước lượng được, biết mình chưa biết gì, và chọn được một mốc đầu khách
nhìn thấy. Bài này luyện đúng vòng đó trên giấy (tự canh 45 phút).

## Đề bài

Đề: "Khách muốn AI đọc hoá đơn nhà cung cấp." Bối cảnh duy nhất được cho: Công ty Phân phối Hưng Thịnh (hư cấu) nhận khoảng
3.000 hoá đơn nhà cung cấp mỗi tháng, kế toán đang nhập tay vào ERP.

Viết `starter/decomposition.md`:

- `tasks`: danh sách `{id, parent, title}`; đúng một gốc (`parent: null`), mọi `parent` là id có thật, không vòng, tối đa
  3 tầng tính cả gốc, ít nhất 5 việc lá. Mỗi **lá** có `estimate: [min, max]` số ngày công, 0 < min ≤ max; việc có con
  thì không ghi `estimate`.
- `open_questions`: ≥ 3 câu hỏi cho khách, mỗi câu kết thúc bằng `?`, không lặp.
- `first_milestone`: id của một việc lá.
- Phần thân (≥ 600, ≤ 3.000 ký tự sau chuẩn hoá): giải thích cây việc, nêu tên mốc đầu (đúng `title` của lá đó).

## Tiêu chí đạt

`tests/test_decomposition.py`:

- `test_tree_valid`, `test_leaf_estimates`, `test_open_questions`, `test_first_milestone_is_leaf`: các luật ở trên.
- `test_decomposition_judge`: phần thân chấm bằng LLM-judge local theo rubric 6 mục, ngưỡng 3, **chỉ để tham khảo**; với
  `SOLUTION=1`, bài mẫu phải đạt ngưỡng + 2 và một bài chung chung phải trượt.

Rubric, nguyên văn:

| Mục | Tiêu chí |
| --- | --- |
| `scope` | Tách phần làm trong lần giao đầu khỏi phần để sau, gọi tên từng phần và lý do. |
| `milestone` | Giải thích vì sao chọn mốc đầu tiên bằng điều khách xem được khi mốc đó xong. |
| `widest` | Chỉ ra việc có khoảng ước lượng rộng nhất kèm số ngày, và điều sẽ thu hẹp khoảng đó. |
| `question` | Nêu câu hỏi cho khách có thể đổi cây việc nhiều nhất và cây đổi ra sao theo từng câu trả lời. |
| `data` | Nêu dữ liệu mẫu cần xin khách trước khi bắt đầu, có con số. |
| `risk` | Nêu một rủi ro kỹ thuật cụ thể có thể làm trễ mốc đầu và việc kiểm tra để phát hiện nó sớm. |

## Gợi ý

### Gợi ý 1

Chia theo dòng chảy của một hoá đơn: tới từ đâu, được đọc ra sao, đối chiếu với gì, đi vào đâu, ai duyệt. Thêm một nhánh
"đo" ngay từ đầu: không có bộ hoá đơn có nhãn thì không ai biết "AI đọc đúng" nghĩa là bao nhiêu phần trăm.

### Gợi ý 2

Ở Việt Nam, phần lớn hoá đơn doanh nghiệp là hoá đơn điện tử có tệp XML theo mẫu chung. Một câu hỏi về tỉ lệ đó có thể làm
một nhánh to nhất của cây gần như biến mất. Ôn module 12 (chia phạm vi, ước lượng khoảng) trước khi làm.
