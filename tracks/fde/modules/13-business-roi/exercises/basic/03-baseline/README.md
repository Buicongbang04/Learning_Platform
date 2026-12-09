---
title: "Baseline trước khi triển khai: thời gian rà soát hợp đồng"
level: basic
services: []
files:
  - path: starter/baseline.py
    note: 4 hàm TODO; đọc CSV và hằng số đã có
  - path: tests/fixtures/review-log.csv
    note: Log 4 tuần, 60 hợp đồng (hư cấu)
  - path: tests/fixtures/cases.yaml
    note: Ca kiểm có kết quả theo đúng quy tắc dưới đây
  - path: tests/test_baseline.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/13-business-roi/exercises/basic/03-baseline -q
---

## Mục tiêu

"AI giúp rà hợp đồng nhanh hơn 40%" chỉ có nghĩa khi có con số **trước**. Baseline đo sau khi đã triển khai thì không còn
đo được nữa. Bài này biến một log thời gian thô thành baseline bảo vệ được: loại dòng ghi lỗi và ngoại lai theo quy tắc
viết **trước khi** nhìn kết quả, báo trung bình kèm khoảng tin cậy bootstrap tái lập được, và tính cần bao nhiêu hợp đồng
để đo với sai số mong muốn.

## Đề bài

`tests/fixtures/review-log.csv` là log 4 tuần của Ban Pháp chế, Tổng công ty Bảo hiểm Sao Mai, trước khi có trợ lý: mỗi
dòng một hợp đồng, cột `contract_id`, `reviewer`, `contract_type` (`dai-ly`, `mua-sam`, `lao-dong`, `tai-bao-hiem`),
`pages`, `minutes` (phút rà soát, ghi bằng đồng hồ bấm giờ trong phần mềm), `week`. Công ty, người và số liệu đều **hư
cấu**. Viết các hàm còn `TODO` trong `starter/baseline.py` (Python 3.12, `numpy`).

### Quy tắc (bộ chấm dùng đúng các bước này)

`summarize(rows, seed=2026, n_boot=10000, level=0.95, margin=5.0)` nhận danh sách dòng như `read_log` trả (mỗi giá trị là
chuỗi), giữ **thứ tự dòng trong CSV** ở mọi bước:

1. **Đọc và kiểm.** `contract_id` hay `contract_type` rỗng (sau khi bỏ khoảng trắng hai đầu) thì `ValueError`. `minutes`
   đổi bằng `float(...)`; không đổi được, hoặc không hữu hạn (`nan`, `inf`), thì `ValueError` nêu `contract_id`.
2. **Ghi lỗi.** Dòng có `minutes < 10` (mở hợp đồng rồi đóng, không phải rà soát) vào danh sách `invalid` và bị bỏ.
   Đúng 10 phút thì giữ.
3. **Ngoại lai, tính riêng từng `contract_type`** trên các dòng còn lại (`tukey_outliers`, mục dưới). Dòng ngoại lai vào
   `outliers` và bị bỏ. Hợp đồng tái bảo hiểm dài hơn hợp đồng lao động là chuyện bình thường, nên không dùng một hàng
   rào chung.
4. **Thống kê** trên các dòng còn lại (`n_used` dòng, cần ≥ 2, không thì `ValueError`), mảng `x` theo thứ tự CSV:
   `mean`, `median` (`numpy.median`), `sd` (độ lệch chuẩn mẫu, `ddof=1`), `ci_low`/`ci_high` = `bootstrap_ci(x, seed,
   n_boot, level)`, `required_n = required_n(sd, margin)`.
5. **Theo loại:** `by_type` là `{contract_type: {"n": số dòng còn lại, "mean": trung bình}}` cho mỗi loại còn dòng.

`summarize` trả đúng các khoá `n_raw` (số dòng đầu vào), `invalid`, `outliers` (danh sách `contract_id`, thứ tự CSV),
`n_used`, `mean`, `median`, `sd`, `ci_low`, `ci_high`, `required_n`, `by_type`. `contract_id` trong `invalid`, `outliers`
và khoá của `by_type` là giá trị **đã bỏ khoảng trắng hai đầu** (như ở bước 1).

### Quy tắc ngoại lai: `tukey_outliers(values, k=3.0) -> list[int]`

- Dưới 4 giá trị: không tính hàng rào, trả `[]`.
- `q1, q3 = numpy.percentile(values, [25, 75])` (nội suy tuyến tính, mặc định), `iqr = q3 − q1`.
- Ngoại lai khi `value < q1 − k × iqr` hoặc `value > q3 + k × iqr` (so **nghiêm ngặt**: đúng bằng hàng rào thì giữ).
- Trả chỉ số các giá trị ngoại lai, tăng dần. Tính **một lần**, không lặp lại sau khi bỏ.

`k = 3` là hàng rào "xa" của Tukey: chỉ bắt lỗi thô (quên tắt đồng hồ qua đêm), không cắt đuôi dài thật của dữ liệu thời
gian.

### Bootstrap: `bootstrap_ci(values, seed=2026, n_boot=10000, level=0.95) -> (low, high)`

1. `x = numpy.asarray(values, dtype=float)`, `n = len(x)` (cần ≥ 1); `n_boot` là `int` ≥ 1; `0 < level < 1`; sai thì
   `ValueError`.
2. `rng = numpy.random.default_rng(seed)`, rồi **một** lời gọi `idx = rng.integers(0, n, size=(n_boot, n))`. Hàng `b`
   là chỉ số của mẫu lặp thứ `b`.
3. `means = x[idx].mean(axis=1)`: trung bình của từng mẫu lặp.
4. Khoảng percentile: `numpy.percentile(means, [100 × (1 − level) / 2, 100 × (1 + level) / 2])`, nội suy tuyến tính.
   Với `level = 0.95` là percentile 2,5 và 97,5.

Kết quả phụ thuộc thứ tự của `x`: đảo thứ tự dòng là đổi khoảng (ở chữ số thập phân), dù trung bình không đổi.

### Cỡ mẫu: `required_n(sd, margin, z=1.96) -> int`

Số hợp đồng cần đo để khoảng tin cậy 95% của trung bình có nửa độ rộng ≤ `margin` phút, theo xấp xỉ chuẩn:
`math.ceil((z × sd / margin) ** 2)`, tính đúng thứ tự phép tính như viết. `margin ≤ 0` hay `sd < 0` thì `ValueError`;
`sd = 0` cho `0`.

Bộ chấm so số thực với sai số tuyệt đối 1e-6.

## Tiêu chí đạt

`tests/test_baseline.py`, chấm xác định:

- `test_log_summary`: trên log 60 dòng, mọi khoá của `summarize` khớp quy tắc (dòng ghi lỗi, ngoại lai từng loại, thống
  kê, khoảng bootstrap, cỡ mẫu, theo loại).
- `test_tukey_outliers` (7 ca: dưới 4 giá trị, một và hai phía, giá trị bằng nhau, `k` = 1,5, đúng bằng và vượt hàng
  rào); `test_bootstrap_ci` (5 ca, gồm seed khác, `level` = 0,9 và 0,5, `n_boot` = 1 và 2).
- `test_bootstrap_properties` (10 bộ): cùng seed cùng khoảng; khoảng chứa trung bình mẫu; mức tin cậy cao hơn thì khoảng
  rộng hơn; dữ liệu hằng thì khoảng là một điểm.
- `test_required_n` (5 ca), `test_required_n_z`: công thức cỡ mẫu, dùng `z` truyền vào, `margin = 0` là lỗi.
- `test_outliers_are_per_type`, `test_small_group_not_fenced`, `test_invalid_before_fences`: hàng rào tính riêng từng
  loại, nhóm dưới 4 dòng không bị rào, dòng dưới 10 phút bỏ trước khi rào.
- `test_order_matters_for_bootstrap`: bootstrap theo thứ tự CSV.
- `test_invalid_rows_rejected` (6 dạng): `ValueError`, thông báo nêu `contract_id` khi có.

## Gợi ý

### Gợi ý 1

Giữ chỉ số dòng gốc khi chia nhóm theo loại hợp đồng, để gộp kết quả ngoại lai về đúng thứ tự CSV.

### Gợi ý 2

So `mean` trước và sau khi bỏ hai dòng ngoại lai của log. Một người quên tắt đồng hồ qua đêm đủ làm baseline sai hơn
mười phút, và mọi con số "tiết kiệm" tính sau đó sai theo.

### Gợi ý 3

`required_n` trả lời một câu hẹp: cần bao nhiêu hợp đồng để biết **một** trung bình với sai số ±`margin`. Nói "giảm 5
phút" là so **hai** trung bình (trước và sau): phương sai của hiệu cộng từ hai phía, gần gấp đôi, và còn cần đủ power để
không bỏ sót một mức giảm có thật. Nhìn `required_n` với `margin` = 5, rồi nghĩ xem mỗi giai đoạn cần nhiều hơn con số đó
bao nhiêu (mục 2 của lý thuyết có công thức).
