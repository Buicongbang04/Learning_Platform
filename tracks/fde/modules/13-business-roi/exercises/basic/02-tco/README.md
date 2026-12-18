---
title: "TCO 3 năm: on-prem hay cloud cho máy chạy model"
level: basic
services: []
files:
  - path: starter/tco.py
    note: 4 hàm TODO; hằng số và lớp lỗi đã có
  - path: tests/fixtures/prices.yaml
    note: Bảng giá hư cấu, ghim ngày 30/11/2026
  - path: tests/fixtures/cases.yaml
    note: 10 ca kiểm có kết quả theo đúng công thức dưới đây
  - path: tests/test_tco.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/13-business-roi/exercises/basic/02-tco -q
---

## Mục tiêu

"Mua máy hay thuê cloud?" là câu CTO của khách hỏi ngay sau khi pilot chạy được. So giá máy với giá thuê một tháng là
so sai: máy còn tốn điện, chỗ đặt, bảo trì, giờ quản trị; cloud tính theo giờ chạy, dung lượng và dữ liệu đi ra. Bài này
viết phép tính TCO (total cost of ownership) 3 năm cho hai phương án và tìm **số giờ chạy mỗi tháng** mà tại đó hai
phương án bằng nhau. Con số đó thường quyết định câu trả lời hơn mọi bảng giá.

## Đề bài

Viết các hàm còn `TODO` trong `starter/tco.py` (Python 3.12, thư viện chuẩn).

**Bảng giá** (`tests/fixtures/prices.yaml`) là **hư cấu**, chỉ dùng cho bài tập: một máy chủ hai GPU và một máy ảo GPU
thuê theo giờ, không phải báo giá của nhà cung cấp nào. Ngày ghim: 30/11/2026. Ở khách thật, bạn lấy
báo giá có ngày và nguồn, và ghi lại như tệp này.

| Khoá | Ý nghĩa |
| --- | --- |
| `as_of`, `source`, `currency` | Ngày lấy giá (`YYYY-MM-DD`), nguồn, đơn vị tiền. Bắt buộc |
| `admin_hourly_cost` | Chi phí một giờ quản trị hệ thống, dùng cho cả hai phương án |
| `onprem.server`, `onprem.gpu`, `onprem.gpu_count` | Giá máy chủ, giá một GPU, số GPU (số nguyên) |
| `onprem.maintenance_rate` | Bảo trì mỗi năm, tỉ lệ trên tiền mua (0 ≤ r ≤ 1) |
| `onprem.power_watts`, `onprem.pue`, `onprem.electricity_per_kwh` | Công suất trung bình, hệ số PUE của phòng máy (≥ 1), giá điện |
| `onprem.rack_per_month`, `onprem.admin_hours_per_month` | Tiền chỗ đặt máy mỗi tháng, giờ quản trị mỗi tháng |
| `cloud.instance_per_hour` | Giá thuê máy ảo GPU một giờ |
| `cloud.storage_per_gb_month`, `cloud.egress_per_gb` | Lưu trữ mỗi GB-tháng, dữ liệu đi ra mỗi GB |
| `cloud.admin_hours_per_month` | Giờ quản trị mỗi tháng khi dùng cloud |

**Mức dùng** (`usage`): `hours_per_month` (giờ máy ảo chạy mỗi tháng, 0–730), `storage_gb`, `egress_gb_per_month`.

### Kiểm đầu vào

`validate(sheet, usage, years)` raise `PriceError` (đã viết sẵn, lớp con của `ValueError`) khi: bảng giá, `onprem`,
`cloud`, `usage` không phải mapping, **thiếu hay thừa khoá** so với bảng trên (thông báo nêu tên khoá); `as_of` không
phải ngày (`datetime.date` từ YAML hoặc chuỗi `YYYY-MM-DD`); `source` hay `currency` rỗng; một giá hay mức dùng không
phải số (`int`/`float`, không `bool`, hữu hạn) hay âm; `gpu_count` không phải số nguyên; `maintenance_rate > 1`;
`pue < 1`; `hours_per_month > 730`; `years` không phải `int` từ 1 tới 10. `onprem`, `cloud`, `compare` gọi `validate`
trước.

### Công thức (một năm 8.760 giờ, một tháng 730 giờ, không chiết khấu)

**On-prem**, máy chạy 24/7 nên chi phí **không** phụ thuộc `usage`:

- `capex = server + gpu × gpu_count`, trả một lần ở năm 0;
- `opex_per_year = power_watts / 1000 × 8760 × pue × electricity_per_kwh + maintenance_rate × capex + 12 × rack_per_month
  + 12 × onprem.admin_hours_per_month × admin_hourly_cost`;
- `total = capex + years × opex_per_year`. Không giá trị còn lại của máy.

**Cloud**, không có `capex`:

- `compute = 12 × hours_per_month × instance_per_hour`;
- `fixed = 12 × storage_gb × storage_per_gb_month + 12 × egress_gb_per_month × egress_per_gb
  + 12 × cloud.admin_hours_per_month × admin_hourly_cost`;
- `opex_per_year = compute + fixed`, `capex = 0`, `total = years × opex_per_year`.

On-prem không tính dữ liệu đi ra (nằm trong mạng của khách).

**So sánh** `compare(sheet, usage, years=3)` trả:

| Khoá | Giá trị |
| --- | --- |
| `onprem`, `cloud` | `total` của hai phương án |
| `cheaper` | `"equal"` khi hai `total` lệch ≤ 1e-6; không thì `"onprem"` hoặc `"cloud"`, phương án có `total` nhỏ hơn |
| `saving` | `abs(onprem − cloud)` |
| `breakeven_hours` | Số giờ chạy mỗi tháng để cloud bằng on-prem: `(onprem_total − years × fixed) / (years × 12 × instance_per_hour)`. **Không** cắt về 0–730: âm nghĩa là cloud đắt hơn ngay cả khi tắt máy, trên 730 nghĩa là cloud rẻ hơn cả khi chạy 24/7. `None` khi `instance_per_hour` = 0 |

`onprem(...)` và `cloud(...)` trả `{capex, opex_per_year, total}`. Mọi số là `float` đầy đủ, không làm tròn; bộ chấm so
với sai số tương đối 1e-9 (tuyệt đối 1e-6 cho số gần 0).

## Tiêu chí đạt

`tests/test_tco.py`, chấm xác định:

- `test_price_sheet_states_date_and_source`: bảng giá có ngày, nguồn và qua `validate`.
- `test_compare_follows_formula` (10 ca: giờ hành chính, 24/7, tắt máy, 1 và 5 năm, dữ liệu lớn, không GPU, giá giờ
  cloud bằng 0, số thực, điện đắt): mọi khoá của `compare` khớp công thức. `test_parts`: `onprem`, `cloud` trả đúng
  3 khoá và đúng quan hệ `total`.
- Bất biến: đổi mức dùng không đổi TCO on-prem, thêm giờ chạy làm TCO cloud tăng (`test_usage_moves_only_cloud`, 20
  bộ); ở `breakeven_hours` hai TCO bằng nhau, nhiều giờ hơn thì on-prem rẻ hơn, ít giờ hơn thì cloud rẻ hơn
  (`test_breakeven_is_where_totals_meet`, 1–10 năm); `test_equal_is_reported`; ở 400 giờ/tháng, mỗi năm thêm làm cloud đắt
  thêm so với on-prem (`test_more_years_favour_onprem`).
- `test_invalid_input_rejected` (14 dạng) và `test_unknown_price_key_rejected` (thông báo nêu khoá lạ, khoá thiếu).

## Gợi ý

### Gợi ý 1

Tách phần cloud phụ thuộc giờ chạy (`compute`) khỏi phần không phụ thuộc (`fixed`). Điểm hoà vốn là phương trình bậc
nhất theo `hours_per_month`.

### Gợi ý 2

Xong rồi, chạy `compare` cho ca `gio-hanh-chinh` và `chay-24-7`. Cùng bảng giá, câu trả lời đảo chiều chỉ vì giờ chạy.
Trước khi trả lời CTO "mua hay thuê", hỏi khách dùng vào giờ nào và có chấp nhận tắt máy ngoài giờ không.
