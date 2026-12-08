---
title: "Mô hình ROI: lợi ích, chi phí, hoàn vốn và NPV"
level: basic
services: []
files:
  - path: starter/roi.py
    note: 6 hàm TODO; phần đọc tệp và CLI đã có
  - path: tests/fixtures/cases.yaml
    note: 13 ca kiểm có kết quả theo đúng công thức dưới đây
  - path: tests/test_roi.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/13-business-roi/exercises/basic/01-roi -q
---

## Mục tiêu

CFO của khách không hỏi "model chính xác bao nhiêu". Họ hỏi "bỏ ra bao nhiêu, bao lâu thì lấy lại, ba năm được bao
nhiêu". Bài này viết mô hình ROI nhỏ mà FDE dùng thật: lợi ích năm, chi phí năm, thời gian hoàn vốn, NPV. Mọi quy ước
(dòng tiền rơi vào lúc nào, khấu hao tính ở đâu, khi nào "không hoàn vốn") được viết ra từng bước, vì bài intermediate 02
và milestone m13 của capstone tính lại con số của bạn bằng **chính công thức dưới đây**.

## Đề bài

Viết các hàm còn `TODO` trong `starter/roi.py` (Python 3.12, chỉ thư viện chuẩn và `pyyaml`).

**Đầu vào** là một mapping có **đúng** 10 khoá sau. Tiền dùng một đơn vị bất kỳ (đồng, USD…), miễn mọi khoá tiền cùng
đơn vị.

| Khoá | Kiểu | Ý nghĩa |
| --- | --- | --- |
| `hours_saved_per_year` | số ≥ 0 | Giờ công tiết kiệm được mỗi năm |
| `hourly_cost` | số ≥ 0 | Chi phí đầy đủ của một giờ công (lương, bảo hiểm, phúc lợi) |
| `errors_avoided_per_year` | số ≥ 0 | Số lỗi tránh được mỗi năm |
| `cost_per_error` | số ≥ 0 | Chi phí trung bình của một lỗi |
| `hardware_cost` | số ≥ 0 | Tiền mua phần cứng, trả một lần lúc bắt đầu |
| `hardware_life_years` | số nguyên 1–10 | Số năm khấu hao phần cứng |
| `operations_per_year` | số ≥ 0 | Vận hành mỗi năm: điện, chỗ đặt máy, giờ quản trị |
| `support_per_year` | số ≥ 0 | Hỗ trợ mỗi năm: hợp đồng hỗ trợ, bản quyền |
| `discount_rate` | số, 0 ≤ r < 1 | Lãi suất chiết khấu năm, dạng thập phân (0,12 là 12%) |
| `years` | số nguyên 1–10, ≤ `hardware_life_years` | Số năm của mô hình (NPV 3 năm thì `years` = 3) |

"Số" là `int` hoặc `float`, không phải `bool`, hữu hạn (không `nan`, không `inf`).

### Kiểm đầu vào

`validate(inputs)` raise `InputError` (đã viết sẵn, lớp con của `ValueError`) khi:

1. `inputs` không phải `dict`;
2. thiếu khoá, hoặc có khoá ngoài 10 khoá trên (bắt lỗi gõ như `hourly_rate`). Thông báo nêu tên khoá;
3. một khoá tiền hay số lượng không phải số, hoặc âm. Thông báo nêu tên khoá;
4. `discount_rate ≥ 1` (thường là ghi `12` thay vì `0.12`);
5. `hardware_life_years` hay `years` không phải `int` (kể cả `3.0` và `True`), hoặc ngoài 1–10;
6. `years > hardware_life_years`: mô hình **không** tính thay phần cứng giữa chừng.

Không có lỗi thì `validate` trả một mapping mới cùng giá trị (không sửa mapping đầu vào).

### Công thức (bộ chấm, bài intermediate 02 và milestone m13 dùng đúng công thức này)

Đặt `running = operations_per_year + support_per_year`.

1. **Lợi ích năm:** `annual_benefit = hours_saved_per_year × hourly_cost + errors_avoided_per_year × cost_per_error`.
2. **Chi phí năm** (góc nhìn kế toán, có khấu hao đường thẳng, không giá trị còn lại):
   `annual_cost = hardware_cost / hardware_life_years + running`.
3. **Lãi ròng năm:** `annual_net = annual_benefit − annual_cost`.
4. **Dòng tiền ròng năm** (góc nhìn tiền mặt, **không** có khấu hao, vì tiền phần cứng đã chi một lần ở năm 0):
   `cash = annual_benefit − running`. Hàm này không trả `cash`, nhưng hai mục sau dùng nó.
5. **Hoàn vốn (tháng):** dòng tiền coi như đều qua các tháng, không chiết khấu.
   - `cash > 0`: `payback_months = 12 × hardware_cost / cash`. Không có tiền phần cứng thì hoàn vốn ngay: `0`.
   - `cash ≤ 0` (kể cả không có lợi ích): **không bao giờ hoàn vốn**, `payback_months` là `None` (JSON `null`).
   - Hoàn vốn có thể dài hơn `years`: hàm vẫn trả con số đó, không cắt.
6. **NPV:** tiền phần cứng chi ở **năm 0** (không chiết khấu); `cash` của năm `t` rơi vào **cuối** năm `t`, chiết khấu
   bằng `(1 + discount_rate)^t`, với `t` = 1 … `years`:
   `npv = −hardware_cost + Σ_{t=1..years} cash / (1 + discount_rate)^t`. Không có giá trị còn lại của phần cứng ở cuối
   mô hình (thận trọng).

Mọi hàm trả `float` đầy đủ, **không làm tròn**; CLI làm tròn 2 chữ số khi in. Bộ chấm so với sai số tương đối 1e-9
(tuyệt đối 1e-6 cho số gần 0).

**Các hàm cần viết:**

| Hàm | Trả về |
| --- | --- |
| `validate(inputs) -> dict` | Mapping đã kiểm, như trên |
| `annual_benefit(data)`, `annual_cost(data)` | Bước 1, 2 trên mapping đã kiểm |
| `payback_months(data) -> float \| None` | Bước 5 |
| `npv(data) -> float` | Bước 6 |
| `roi(inputs) -> dict` | Gọi `validate`, trả đúng 5 khoá `annual_benefit`, `annual_cost`, `annual_net`, `payback_months`, `npv` |

**Tự viết công thức.** Bộ chấm của bài intermediate 02 và milestone m13 tính lại số bằng một bản cài đặt nằm trong
`fdesoft.py` ở gốc repo. `roi.py` của bạn **không được** import hay nhắc tới `fdesoft`; test kiểm bằng cách đọc cây cú
pháp (AST) của tệp.

### CLI

`python roi.py <inputs.yaml>` (tệp là mapping 10 khoá, hoặc mapping có khoá `inputs` chứa mapping đó) in một dòng JSON
5 khoá, làm tròn 2 chữ số, `payback_months` là `null` khi không hoàn vốn; thoát 0. Đầu vào sai: in một dòng `lỗi: …` ra
stderr, thoát 1, không traceback. Phần này đã viết sẵn.

## Tiêu chí đạt

`tests/test_roi.py`, chấm xác định (không gọi LLM):

- `test_roi_follows_formula` (13 ca trong `tests/fixtures/cases.yaml`: không lợi ích, dòng tiền đúng bằng 0, không phần
  cứng, chiết khấu 0 và 50%, 1 năm, 5 và 10 năm, NPV âm, chỉ có lỗi tránh được, số thực): 5 khoá khớp công thức.
  `test_parts_match_roi`: từng hàm thành phần khớp trên 4 ca đầu.
- Bất biến trên 25 bộ đầu vào sinh ngẫu nhiên: `annual_net = annual_benefit − annual_cost`
  (`test_net_and_cost_identities`); tăng `operations_per_year`, `support_per_year` hay `hardware_cost` thì NPV giảm,
  chi phí năm tăng, hoàn vốn không sớm hơn (`test_higher_cost_lowers_npv`); tăng giờ tiết kiệm thì NPV tăng; không có
  lợi ích thì `payback_months` là `None` và NPV đúng bằng âm của phần cứng cộng chi phí chạy đã chiết khấu
  (`test_zero_benefit_never_pays_back`); chiết khấu 0 thì NPV > 0 khi và chỉ khi hoàn vốn trước `12 × years` tháng
  (`test_zero_rate_npv_matches_payback`); dòng tiền dương thì lãi suất cao hơn làm NPV giảm.
- `test_payback_edges`: dòng tiền bằng 0 là `None`; không có phần cứng là `0`. `test_does_not_mutate_inputs`.
- `test_invalid_input_rejected`: 15 dạng đầu vào sai đều là `InputError`; với thiếu khoá, khoá lạ, số âm, chuỗi,
  `discount_rate` = 1, `years` = 0 thì thông báo nêu tên khoá.
- `test_cli_prints_json`, `test_cli_reports_bad_input`: CLI in JSON đúng; đầu vào sai thì thoát 1, một dòng lỗi nêu
  khoá.
- `test_does_not_use_grader_helper`: `roi.py` không import, không gọi, không nhắc tên `fdesoft` (skip khi tệp còn
  `NotImplementedError`).

## Gợi ý

### Gợi ý 1

Tách hai góc nhìn ngay từ đầu: chi phí năm (có khấu hao, để so với lợi ích năm) và dòng tiền (không khấu hao, để tính
hoàn vốn và NPV). Trừ khấu hao trong dòng tiền là trừ tiền phần cứng hai lần.

### Gợi ý 2

`isinstance(True, int)` là `True` trong Python. Kiểm `bool` trước khi kiểm số.

### Gợi ý 3

Xong rồi, chạy CLI trên ca `co-ban` rồi đổi `discount_rate` từ 0,1 lên 0,3. Hoàn vốn không đổi, NPV giảm mạnh. Hai con
số trả lời hai câu hỏi khác nhau của CFO.
