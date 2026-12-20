---
title: "Design doc: hệ thống thông báo cho 5 triệu người dùng"
level: intermediate
services: []
files:
  - path: starter/design.md
    note: Bạn điền frontmatter và viết phần thân
  - path: tests/fixtures/brief.yaml
    note: Số liệu khách đưa (hư cấu)
  - path: rubric.yaml
    note: Rubric judge dùng (đăng nguyên văn bên dưới)
  - path: tests/test_notification_design.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/17-system-design-core/exercises/intermediate/03-notification-design -q
---

## Mục tiêu

Một ngân hàng (hư cấu) muốn dựng lại hệ thống thông báo của app di động: OTP, biến động số dư, khuyến mãi. Bạn viết design
doc một trang theo khung của module: yêu cầu, ước lượng, thành phần, nút cổ chai, đánh đổi. Phần có cấu trúc được chấm
**xác định** (ước lượng tính lại bằng công thức của bài basic 01); phần lập luận được LLM-judge local chấm để tham khảo.

## Đề bài

Đọc `tests/fixtures/brief.yaml`: 5 triệu người dùng hoạt động mỗi ngày, mỗi người 8 thông báo được tạo và 12 lần mở hộp thư
mỗi ngày, cao điểm gấp 4 (ngày lương), 600 byte mỗi thông báo lưu, 3.000 byte mỗi lần mở hộp thư, giữ 90 ngày, 3 bản sao;
push gateway của nhà cung cấp nhận tối đa 2.000 tin/giây, SMS 200 tin/giây. Viết `starter/design.md`.

**Frontmatter** (YAML):

- `inputs`: đúng 8 khoá của bài basic 01, đúng số trong brief.
- `estimates`: 5 khoá `write_qps`, `read_qps`, `peak_qps`, `storage_bytes`, `peak_egress_bps`, tính theo **công thức của
  bài basic 01**; bộ chấm tính lại và cho lệch tối đa 1%.
- `requirements`: `functional` và `non_functional`, mỗi phần ≥ 3 câu.
- `components`: ≥ 4 mục `{name, role}`, tên không trùng.
- `bottlenecks`: ≥ 3 mục `{component, risk, mitigation}`; `component` là một `name` trong `components`; ít nhất 3 thành
  phần khác nhau.

**Phần thân** (sau frontmatter), đếm phần chữ **ngoài** khối mã (sơ đồ mermaid được, nhưng không tính):

- ≥ 600 ký tự và ≤ 3.000 ký tự sau chuẩn hoá (giới hạn của judge).
- Nêu: số request/giây cao điểm làm tròn hàng đơn vị (vd. `4.630` hay `4630`); dung lượng lưu trữ bằng TB một chữ số thập
  phân, dấu phẩy, kèm chữ `TB` (vd. `6,5 TB`); hai hạn mức của nhà cung cấp (`2.000`, `200`); và **tên** mọi thành phần
  trong `components`.

## Tiêu chí đạt

`tests/test_notification_design.py`, chấm xác định trước, judge sau:

- `test_inputs_from_brief`, `test_estimates_recomputed`, `test_requirements`, `test_components_and_bottlenecks`.
- `test_body_states_key_facts`: phần thân nêu đủ các con số và tên ở trên; test nói thiếu gì.
- `test_notification_design_judge`: phần thân chấm bằng LLM-judge local (`fdesoft.advise`, model mặc định `qwen2.5:3b`)
  theo rubric 6 mục (`rubric.yaml`), ngưỡng 3, **chỉ để tham khảo**: đạt thì PASS, dưới ngưỡng thì XFAIL kèm báo cáo,
  máy chậm hay không có Ollama thì SKIP. Các test xác định quyết định bài.

Rubric, nguyên văn:

| Mục | Tiêu chí |
| --- | --- |
| `delivery` | Nêu cách đảm bảo mỗi thông báo tới người dùng ít nhất một lần và cách tránh gửi trùng khi gửi lại. |
| `peak` | Nêu con số request mỗi giây lúc cao điểm và thành phần nào hấp thụ đỉnh đó. |
| `push_limit` | Nêu giới hạn của nhà cung cấp push hoặc SMS bằng con số và cách hệ thống xử lý khi chạm giới hạn. |
| `storage` | Nêu con số dung lượng lưu trữ (TB) cho thời gian giữ dữ liệu và cách dọn dữ liệu cũ. |
| `failure` | Nêu tên một thành phần chính, điều xảy ra khi nó hỏng và người dùng thấy gì lúc đó. |
| `tradeoff` | Nêu tên hai công nghệ hoặc phương án cụ thể đã cân nhắc và lý do chọn một trong hai cho khách này. |

Cách judge chấm giống hệt module 13 (bằng chứng gần nguyên văn 20–300 ký tự, tiêu chí đòi con số thì bằng chứng phải có
chữ số, không chép lời tiêu chí, chấm lại khi trượt và đạt khi 2/3 lần đạt; chi tiết ở `setup/fde/SOFT-SKILLS.md`). Đã đo:
judge tìm bằng chứng tốt nhất khi phần thân đi **theo thứ tự các mục rubric**, mỗi ý một đoạn 1–2 câu mở đầu bằng một nhãn
("Gửi lại không trùng: …", "Cao điểm: …"). Với `SOLUTION=1`, bài mẫu phải đạt ngưỡng + 2 và một bản đối chứng viết mơ hồ
phải trượt. Tự chấm:

```bash
uv run python -m fdesoft judge tracks/fde/modules/17-system-design-core/exercises/intermediate/03-notification-design/starter/design.md tracks/fde/modules/17-system-design-core/exercises/intermediate/03-notification-design/rubric.yaml
```

## Gợi ý

### Gợi ý 1

Chạy hàm `estimate` của bài basic 01 trên `inputs` rồi chép kết quả vào `estimates`. Rồi đọc con số: 4.630 request/giây
cao điểm so với hạn mức push 2.000 tin/giây nói gì về thứ tự ưu tiên giữa OTP và khuyến mãi?

### Gợi ý 2

Mỗi nút cổ chai nên trỏ vào một con số trong `estimates` hay `limits`: "đỉnh gấp 4", "6,5 TB", "2.000 tin/giây". Nút cổ chai
không có con số thường là nỗi lo chung chung.
