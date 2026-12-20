# Lời giải: benchmark LLM trên GPU spot

Lời giải: `report.py`. `gpu/` là lời giải basic 01 cộng bucket model.

- Chọn dòng theo `n_prompt`/`n_gen` thay vì theo thứ tự: `llama-bench` in theo thứ tự tham số, đổi tham số là đổi thứ tự.
- Báo cáo ghi cả `llama_cpp_build` và `measured_at`: số tokens/s thay đổi đáng kể giữa các bản llama.cpp và driver.
- `tests/fixtures/llama-bench-sample.json` là số giả đúng định dạng, không phải kết quả đo.

Phần offline đã kiểm (21/12/2026). **Phần live chưa kiểm trên cloud thật**: chưa đo tokens/s của `llm-medium` trên T4; tên
image `ghcr.io/ggml-org/llama.cpp:full-cuda` và cờ `--bench` lấy từ tài liệu Docker của llama.cpp, cần kiểm khi chạy.
