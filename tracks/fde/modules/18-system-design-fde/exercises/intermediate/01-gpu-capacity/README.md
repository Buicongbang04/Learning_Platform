---
title: "Kế hoạch GPU cho cụm inference dùng chung nhiều tenant"
level: intermediate
services: []
files:
  - path: starter/gpu_plan.py
    note: Hàm plan cần viết
  - path: starter/capacity.md
    note: Bạn điền frontmatter và viết phần thân
  - path: tests/fixtures/workload.yaml
    note: Tải đo được và thông lượng GPU (hư cấu)
  - path: rubric.yaml
    note: Rubric judge dùng (đăng nguyên văn bên dưới)
  - path: tests/test_gpu_capacity.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/18-system-design-fde/exercises/intermediate/01-gpu-capacity -q
---

## Mục tiêu

Ba phòng ban của ngân hàng (hư cấu) dùng chung một cụm GPU on-prem cho trợ lý nội bộ. Khách hỏi phải mua bao nhiêu GPU, và
Tổng đài có làm chậm Pháp chế lúc cao điểm không. Bài này viết công cụ tính số GPU theo công thức công bố, rồi viết tờ kế
hoạch mà bộ chấm tính lại được.

Lý thuyết prefill, decode, headroom và N+1: [AE 21 mục 4](../../../../../../ai-engineer/modules/21-ai-system-design/README.md).
Bài này dùng công thức đó cho trường hợp nhiều tenant của một khách dùng chung cụm.

## Đề bài

**Phần 1: `starter/gpu_plan.py`.** Viết `plan(inputs)`:

- `inputs`: `{"tenants": [{"name", "peak_requests_per_hour", "prompt_tokens", "output_tokens"}], "gpu":
  {"prefill_tokens_per_second", "decode_tokens_per_second"}, "utilization_cap", "spare_gpus"}`.
- Sai thì raise `PlanError` (có sẵn, lớp con của `ValueError`): `tenants` rỗng, tên rỗng hay trùng, số âm hay không hữu
  hạn hay `bool`, thông lượng ≤ 0, `utilization_cap` không thuộc `(0, 1]`, `spare_gpus` không phải số nguyên ≥ 0.
- **Công thức:**
  1. Giây GPU mỗi giờ của tenant: `peak_requests_per_hour × (prompt_tokens / prefill_tokens_per_second + output_tokens /
     decode_tokens_per_second)`.
  2. `busy_gpus = tổng giây GPU mỗi giờ / 3600` (số GPU bận liên tục lúc cao điểm).
  3. GPU phục vụ `= ⌈busy_gpus / utilization_cap⌉`; nếu `busy_gpus / utilization_cap` đúng bằng một số nguyên (sai số
     1e-9) thì không làm tròn lên.
  4. `gpus = GPU phục vụ + spare_gpus`.
  5. `peak_utilization = busy_gpus / GPU phục vụ` (0 nếu không có GPU phục vụ).
  6. `shares`: dict tên → giây GPU của tenant / tổng (0 nếu tổng bằng 0).
- Trả dict đúng 4 khoá `busy_gpus`, `gpus`, `peak_utilization`, `shares`.

**Phần 2: `starter/capacity.md`.** Frontmatter: `inputs` chép đúng `inputs` của `tests/fixtures/workload.yaml`; `outputs`
là kết quả `plan` (bộ chấm tính lại: `gpus` đúng bằng, `busy_gpus`, `peak_utilization` lệch ≤ 1%, mỗi `shares` lệch ≤ 0,5
điểm phần trăm). Phần thân (ngoài khối mã, ≥ 500 và ≤ 3.000 ký tự sau chuẩn hoá) nêu: số GPU dạng `<n> GPU`; phần trăm
(số nguyên, kèm `%`) của tenant nặng nhất, của mức dùng lúc cao điểm và của trần sử dụng; hai con số thông lượng đo được.

## Tiêu chí đạt

`tests/test_gpu_capacity.py`:

- Phần 1: `test_plan_worked_example` (workload của bài cho 4 GPU), `test_plan_exact_multiple_not_rounded_up`,
  `test_plan_zero_demand`, `test_plan_random` (25 bộ, seed cố định), `test_plan_invalid` (8 dạng).
- Phần 2: `test_capacity_inputs_from_workload`, `test_capacity_outputs_recomputed`, `test_capacity_body_states_numbers`.
- `test_capacity_judge`: phần thân chấm bằng LLM-judge local (`fdesoft.advise`, `qwen2.5:3b`) theo rubric 6 mục, ngưỡng 3,
  **chỉ để tham khảo** (đạt thì PASS, dưới ngưỡng XFAIL kèm báo cáo, không có Ollama hay máy chậm thì SKIP). Với
  `SOLUTION=1`, bài mẫu phải đạt ngưỡng + 2 và một bản đối chứng mơ hồ phải trượt.

Rubric, nguyên văn:

| Mục | Tiêu chí |
| --- | --- |
| `throughput` | Nêu thông lượng prefill và decode đo được của một GPU bằng con số, kèm điều kiện đo. |
| `demand` | Nêu tenant chiếm phần lớn nhất tải GPU lúc cao điểm kèm con số phần trăm. |
| `headroom` | Giải thích vì sao không chạy GPU sát 100% và nêu con số mức sử dụng tối đa đã chọn. |
| `spare` | Nêu số GPU dự phòng và điều xảy ra khi một GPU hỏng lúc cao điểm. |
| `isolation` | Nêu cách ngăn một tenant tăng đột biến làm chậm các tenant khác. |
| `review` | Nêu một con số cần đo lại sau khi chạy thật và ngày xem lại kế hoạch. |

Cách judge chấm và cách viết để judge tìm được bằng chứng: như bài intermediate 03 module 17 (mỗi ý một đoạn 1–2 câu, theo
thứ tự rubric, mở đầu bằng nhãn; không chép lời tiêu chí). Tự chấm:

```bash
uv run python -m fdesoft judge tracks/fde/modules/18-system-design-fde/exercises/intermediate/01-gpu-capacity/starter/capacity.md tracks/fde/modules/18-system-design-fde/exercises/intermediate/01-gpu-capacity/rubric.yaml
```

## Gợi ý

### Gợi ý 1

Prefill (đọc prompt) và decode (sinh token) có thông lượng rất khác nhau; tenant có prompt dài như Pháp chế tốn GPU ở prefill.

### Gợi ý 2

Trần 60% nghe lãng phí. Hỏi: ở 90% thì độ trễ hàng đợi của một request lúc cao điểm thế nào, khi đỉnh thật cao hơn đỉnh đo
20%?
