---
title: "Benchmark LLM trên GPU spot và báo cáo chi phí mỗi token"
level: intermediate
services: []
files:
  - path: starter/report.py
    note: Hai hàm dựng và ghi báo cáo bạn viết
  - path: starter/gpu
    note: Máy GPU ba lớp tự tắt (lời giải basic 01) và bucket chứa model (đã có)
  - path: starter/COST.md
    note: Chi phí của bài này (đã có)
  - path: tests/fixtures/llama-bench-sample.json
    note: Kết quả mẫu đúng định dạng `llama-bench -o json` (số giả, chỉ để kiểm định dạng)
  - path: tests/test_gpu_benchmark.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/c3-cloud-gpu-inference/exercises/intermediate/01-gpu-benchmark -q
---

## Mục tiêu

Câu "GPU cloud tốn bao nhiêu cho mỗi câu trả lời?" chỉ trả lời được bằng số đo trên chính model của khách. Bài này chạy
`llama-bench` của llama.cpp (CUDA) với `llm-medium` trên một máy `g4dn.xlarge` spot (Tesla T4 16 GB), rồi biến kết quả thành
`reports/gpu-cloud.md` có frontmatter: tokens/s và USD mỗi triệu token, dùng được ở advanced 01 và để so với on-prem (basic 02).

## Đề bài

Viết `starter/report.py`:

1. `build_report(bench, *, instance_type, price_per_hour) -> dict` từ danh sách dòng JSON của `llama-bench -o json`:
   - đúng một dòng đọc prompt (`n_prompt > 0`, `n_gen = 0`) và đúng một dòng sinh token (`n_gen > 0`, `n_prompt = 0`), cùng
     `model_filename`; mỗi dòng có `model_filename`, `n_prompt`, `n_gen`, `avg_ts`, `gpu_info`, `test_time`, `build_commit`;
   - trả `instance_type`, `gpu` (`gpu_info`), `model` (tên tệp, bỏ thư mục), `llama_cpp_build` (`build_commit`), `measured_at`
     (`test_time` của dòng sinh), `price_per_hour_usd`, `prompt_tokens_per_s` và `tokens_per_s` (`avg_ts`, làm tròn 2 chữ số),
     `usd_per_million_tokens` (`price_per_hour / (tokens_per_s × 3600) × 1.000.000`, làm tròn 4 chữ số, tải đầy);
   - sai định dạng, giá không dương hay không hữu hạn (kể cả `bool`): `ValueError`.
2. `write_report(path, report)`: ghi tệp Markdown có frontmatter YAML đúng bằng `report` và một đoạn thân, tạo thư mục cha nếu
   cần.

## Tiêu chí đạt

`tests/test_gpu_benchmark.py`:

- `test_build_report_from_sample`, `test_build_report_rejects` (5 ca), `test_build_report_rejects_price` (4 ca),
  `test_write_report_frontmatter`: chạy offline trên `tests/fixtures/llama-bench-sample.json` (số giả, đúng định dạng).
- `test_live_benchmark_on_spot_t4` (cloud thật, có phí, mặc định SKIP; cần đủ ba điều kiện với trần 10 USD, quota spot G ≥ 4
  vCPU và `FDE_C3_MODEL` trỏ tệp GGUF của `llm-medium`): apply `gpu/`, đưa model lên bucket, chạy image
  `ghcr.io/ggml-org/llama.cpp:full-cuda` với `--bench` qua SSM, ghi `starter/reports/gpu-cloud.md`, destroy, `leftovers` rỗng.
  **Chạy bằng terminal. Chưa kiểm trên cloud thật**: chưa có số đo thật nào trong repo.

## Gợi ý

### Gợi ý 1

`llama-bench` đo riêng hai pha: đọc prompt (song song, nhanh) và sinh token (tuần tự, chậm). Chi phí mỗi câu trả lời phụ thuộc
chủ yếu pha sinh, nên `usd_per_million_tokens` tính theo `tokens_per_s` của pha sinh.

### Gợi ý 2

Số "tải đầy" là cận dưới của chi phí: máy ít khi bận 100%. Nhân với `1 / utilization` khi so với on-prem (basic 02).
