---
title: "Ước lượng ba điểm và Monte Carlo theo đường găng: P50, P80, P90"
level: basic
services: []
files:
  - path: starter/estimate.py
    note: 5 hàm TODO; phần đọc tệp, kiểm trường và CLI đã có
  - path: tests/fixtures/cases.yaml
    note: 13 ca kiểm có kết quả theo đúng quy tắc dưới đây
  - path: tests/test_estimate.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/12-scoping-sequencing/exercises/basic/01-estimate -q
---

## Mục tiêu

Sponsor hỏi "bao giờ xong?" và cần một con số để hứa với cấp trên. Cộng các ước lượng "khả năng cao nhất" của từng việc
cho ra một ngày gần như chắc chắn trễ: việc chạy song song thì phải chờ nhánh chậm nhất, và mỗi việc trễ dễ hơn sớm. Bài
này viết công cụ nhỏ mà FDE dùng thật: nhận ước lượng ba điểm và phụ thuộc, chạy Monte Carlo với seed cố định, trả P50,
P80, P90 của tổng thời gian. Bài intermediate 02 và milestone m12 của capstone chấm lại số của bạn bằng **chính quy tắc
dưới đây**, nên quy tắc phải theo đúng từng bước.

## Đề bài

Viết các hàm còn `TODO` trong `starter/estimate.py` (Python 3.12, `numpy`, `pyyaml`).

**Đầu vào** là danh sách việc, mỗi việc một mapping:

| Trường | Kiểu | Ý nghĩa |
| --- | --- | --- |
| `id` | chuỗi không rỗng, duy nhất | Tên việc |
| `o`, `m`, `p` | số (int hoặc float, không phải bool), hữu hạn, `0 ≤ o ≤ m ≤ p` | Lạc quan, khả năng cao nhất, bi quan, tính bằng ngày làm việc |
| `deps` | danh sách id, có thể thiếu hoặc rỗng | Việc phải **xong** trước khi việc này bắt đầu |

Tệp đầu vào của CLI là YAML (hoặc JSON): một danh sách như trên, hoặc một mapping có khoá `tasks` chứa danh sách đó.

**Kiểm đầu vào** (`_check_fields` đã viết sẵn): danh sách rỗng, thiếu hay trùng `id`, `o`/`m`/`p` không phải số hay sai
thứ tự, `deps` không phải danh sách chuỗi đều là `ValueError`. Phụ thuộc trỏ tới id không có là
`UnknownDependencyError(task, dep)` (lớp con của `ValueError`, đã viết sẵn, thông báo nêu cả hai tên).

**Các hàm cần viết:**

| Hàm | Trả về |
| --- | --- |
| `validate(tasks) -> list[int]` | Gọi `_check_fields`, rồi trả một thứ tự topo: danh sách chỉ số việc sao cho mọi phụ thuộc đứng trước việc phụ thuộc nó. Có chu trình thì raise `CycleError(cycle)` |
| `critical_path(tasks) -> (days, ids)` | Đường găng theo `m` |
| `durations(o, m, p, u) -> ndarray` | Thời gian mẫu từ mảng số ngẫu nhiên đều `u` (bước 3 dưới đây) |
| `simulate(tasks, seed=2026, n=20000) -> ndarray` | Mảng `n` mẫu tổng thời gian |
| `percentiles(tasks, seed=2026, n=20000) -> dict` | `{"p50": float, "p80": float, "p90": float}` |

**`CycleError`** (đã viết sẵn) nhận `cycle`: danh sách id không lặp, trong đó `cycle[i]` phụ thuộc `cycle[i+1]` và phần tử
cuối phụ thuộc phần tử đầu. Việc tự phụ thuộc chính nó là chu trình một phần tử. Đồ thị có nhiều chu trình thì nêu một
chu trình bất kỳ. Thông báo lỗi chứa mọi id của chu trình. `critical_path`, `simulate`, `percentiles` đều gọi `validate`
trước, nên cùng báo lỗi như vậy.

### Quy tắc Monte Carlo (bộ chấm, bài intermediate 02 và milestone m12 dùng đúng quy tắc này)

1. **Kiểm** đầu vào như trên. `n` phải là `int` (không phải bool) ≥ 1, không thì `ValueError`.
2. **Số ngẫu nhiên:** `rng = numpy.random.default_rng(seed)`, rồi **một** lời gọi `u = rng.random((T, n))` với `T` là
   số việc. Hàng `i` của `u` thuộc về việc thứ `i` **theo thứ tự trong danh sách đầu vào** (không theo thứ tự topo,
   không theo id). Đổi thứ tự việc trong danh sách là đổi kết quả.
3. **Thời gian mỗi việc** theo phân phối tam giác `(a, c, b) = (o, m, p)`, đổi sang `float` trước, lấy mẫu bằng hàm
   ngược của CDF:
   - `b == a`: mọi mẫu bằng `a`;
   - không thì với mỗi `x` trong hàng của việc: nếu `x < (c - a) / (b - a)` thì `a + sqrt(x * (b - a) * (c - a))`, ngược
     lại `b - sqrt((1 - x) * (b - a) * (b - c))`. Tính đúng theo thứ tự phép nhân như viết.
4. **Đường găng của từng mẫu:** đi các việc theo một thứ tự topo bất kỳ (kết quả không đổi theo thứ tự topo).
   `finish[việc] = max(finish[d] cho d trong deps, mặc định 0) + thời gian mẫu của việc`. Tổng thời gian của mẫu là
   `max(finish)` trên mọi việc. Không có giới hạn người làm: hai việc không phụ thuộc nhau luôn chạy song song.
5. **Percentile** của `n` tổng thời gian, nội suy tuyến tính như `numpy.percentile(..., method="linear")` (mặc định): sắp
   tăng dần thành `s[0..n-1]`, với `q` ∈ {50, 80, 90} đặt `h = (n - 1) * q / 100`, `lo = floor(h)`,
   `hi = min(lo + 1, n - 1)`, kết quả `s[lo] + (h - lo) * (s[hi] - s[lo])`.
6. Mặc định `seed = 2026`, `n = 20000`. Hàm trả số thực đầy đủ; CLI làm tròn 2 chữ số khi in.

Bộ chấm so với kết quả của quy tắc này, sai số tuyệt đối ≤ 1e-6. Điều kiện để ra đúng số là **thứ tự lấy số ngẫu
nhiên**: dãy số mà `rng` sinh ra phải được chia theo việc, việc đầu tiên trong danh sách lấy `n` số đầu, việc thứ hai `n`
số kế tiếp, v.v. Một lời gọi `rng.random((T, n))` làm đúng điều đó; gọi `rng.random(n)` cho từng việc theo thứ tự đầu vào
cũng ra y hệt. Lấy theo thứ tự topo, theo id, hay gọi `rng.triangular` thì ra số khác. Viết bằng vòng lặp Python hay vector
hoá `numpy` đều được (khác nhau tối đa vài ulp).

**Tự viết quy tắc.** Bộ chấm của bài intermediate 02 và milestone m12 tính lại số bằng một bản cài đặt nằm trong
`fdesoft.py` ở gốc repo. `estimate.py` của bạn **không được** import hay nhắc tới `fdesoft`; test kiểm bằng cách đọc cây
cú pháp (AST) của tệp.

### Đường găng theo `m`

`critical_path` dùng `m` làm thời gian của mỗi việc, cùng công thức `finish` ở bước 4. `days` là `max(finish)`. Việc
cuối của đường là việc **đứng đầu danh sách đầu vào** trong số các việc có `finish` bằng `days`; đi ngược lại, việc
trước là phụ thuộc **đứng đầu trong `deps`** trong số các phụ thuộc có `finish` lớn nhất. Hai giá trị coi là bằng nhau
khi lệch ≤ 1e-9. `ids` liệt kê từ việc đầu tới việc cuối.

### CLI

`python estimate.py <tasks.yaml> [--seed S] [--n N]` in một dòng JSON: `p50`, `p80`, `p90` (làm tròn 2 chữ số),
`critical_path`, `critical_path_days`, `seed`, `n`; thoát 0. Đầu vào sai (kể cả chu trình): in một dòng `lỗi: …` ra
stderr, thoát 1, không traceback. Phần này đã viết sẵn, chạy được khi các hàm trên xong.

## Tiêu chí đạt

`tests/test_estimate.py`, chỉ chấm xác định (không gọi LLM):

- `test_percentiles_follow_rule` (13 ca trong `tests/fixtures/cases.yaml`, gồm `n` = 1, 2, 5 để kiểm nội suy, việc có
  `o = m = p`, `m = o`, `m = p`, số thực, đổi thứ tự đầu vào): P50/P80/P90 khớp quy tắc, sai số ≤ 1e-6.
- `test_critical_path` (13 ca): độ dài và danh sách việc của đường găng theo `m`, kể cả luật hoà.
- `test_durations_inverse_cdf`: hàm ngược CDF ở `u = 0`, giữa hai nhánh, sát 1, và khi `o = p`.
- `test_simulate_shape_and_seed`: đủ `n` mẫu; cùng seed ra cùng mẫu, seed khác ra mẫu khác.
- Tính chất trên đồ thị sinh ngẫu nhiên: `P50 ≤ P80 ≤ P90`, nằm giữa đường găng theo `o` và theo `p`
  (`test_percentiles_ordered_and_bounded`, 20 đồ thị); cùng các việc, nối thành chuỗi tuần tự thì mọi percentile không
  nhỏ hơn khi chạy song song (`test_chain_not_faster_than_parallel`, 10 bộ); thêm phụ thuộc không làm mẫu nào ngắn đi
  (`test_adding_dependency_never_shortens`); `o = m = p` cho đúng tổng đường găng (`test_fixed_estimates_are_exact`).
- `test_unknown_dependency_named`, `test_cycle_named` (3 đồ thị, gồm việc tự phụ thuộc): đúng lớp lỗi, `cycle` là một chu
  trình có thật theo định nghĩa trên, thông báo nêu đủ tên.
- `test_invalid_input_rejected`: 8 dạng đầu vào sai đều là `ValueError`.
- `test_invalid_n_rejected` (`n` = 0, âm, `True`, số thực đều là `ValueError`); `test_validate_returns_topological_order`
  (10 đồ thị: mỗi chỉ số đúng một lần, phụ thuộc đứng trước).
- `test_cli_prints_json`, `test_cli_reports_cycle`: CLI in JSON đúng; đầu vào có chu trình thì thoát 1, một dòng lỗi.
- `test_does_not_use_grader_helper`: `estimate.py` không import, không gọi, không nhắc tên `fdesoft` (skip khi tệp còn
  `NotImplementedError`).

## Gợi ý

### Gợi ý 1

Phát hiện chu trình và thứ tự topo làm cùng một lần duyệt DFS: đánh dấu việc "đang thăm" khi vào, "xong" khi ra. Gặp lại
một việc "đang thăm" nghĩa là đường đang đi đã quay về nó; đoạn đường từ việc đó tới đỉnh ngăn xếp chính là chu trình.

### Gợi ý 2

Đừng gọi `rng.triangular`: nó từ chối `o = p` và lấy số ngẫu nhiên theo cách khác, nên ra số khác quy tắc. Tự viết hàm
ngược CDF trên `u` lấy một lần.

### Gợi ý 3

Xong rồi, thử một kế hoạch hai nhánh song song, mỗi nhánh `m` = 5 ngày. Đường găng theo `m` là 5, nhưng P50 lớn hơn 5.
Phần chênh đó là lý do lịch cộng tay luôn lạc quan.
