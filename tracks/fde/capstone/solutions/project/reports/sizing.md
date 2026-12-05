---
site: lab-open
cpus: 2
mem_mb: 4913
gpu: null
model: llm-small
threads: 2
ctx: 4096
tokens_per_s: 47.0
peak_mem_mb: 613
---
# Định cỡ model cho máy của phòng pháp chế

Phần frontmatter do `make size` ghi lại (đo trên máy đích, xem "Cách đo"); phần dưới đây viết tay và giữ nguyên qua
mỗi lần đo.

## Kết luận cho IT và phòng pháp chế

- Máy hiện tại (2 vCPU, 5 GB RAM, không GPU) chạy **`llm-small`** (Qwen2.5-0.5B-Instruct Q4_K_M) bằng CPU: ~45–47 tokens/s
  sinh câu trả lời cho một người, tiến trình LLM chiếm ~610 MB RSS đỉnh. Một câu trả lời 150–250 token ra trong 4–6 s,
  cộng thời gian đọc đoạn trích (prompt eval).
- **Không** lên `llm-medium` trên máy này: cả stack quillo (Postgres, embedding, api, worker, LLM) cộng hệ điều hành cần
  ~6 GB khi LLM là bản 1,5B. Muốn chất lượng trả lời tốt hơn: nâng VM lên **≥ 6 GB RAM** (giữ 2 vCPU vẫn được, tốc độ dự
  kiến ~20–25 tokens/s), hoặc một GPU; sau đó chạy lại `make size` và eval của M09 trước khi đổi model ở production.
- Nhiều người cùng hỏi thì CPU chia băng thông: 4 người cùng lúc mỗi người còn khoảng một nửa tốc độ. Pilot 5–10 luật sư
  vẫn ổn với `llm-small`; triển khai rộng hơn cần đo lại với tải song song.

## Quy tắc chọn model

| `mem_mb` (MemTotal của máy) | Model | Lý do |
| --- | --- | --- |
| < 6144 | `llm-small` | `REQUIREMENTS.yaml` của quillo: 4096 MB cho cả stack với `llm-small` |
| ≥ 6144 | `llm-medium` | `llm-medium` thêm ~1,1 GB RSS so với `llm-small` (module 05: 1,6–1,75 GB so với ~0,6 GB), cộng ~1 GB dự phòng cho page cache và tải khác |

GPU không đổi quy tắc RAM: trọng số lên VRAM nhưng embedding, Postgres và tệp GGUF (mmap) vẫn ở RAM của máy.

## Cách đo

- `make size SSH="ssh fde@<máy>" REMOTE_BUNDLE=bundle`: `sizing/benchmark.sh` chạy trên máy đích bằng user thường, đọc
  phần cứng (`nproc`, `MemTotal`, core vật lý theo `physical_package_id:core_id`, `nvidia-smi`), chọn model theo quy tắc
  trên, lấy GGUF và image llama.cpp **từ chính bundle** sẽ cài (không tải gì), chạy một container với đúng cờ production
  `-c 4096 -np 1 -t <core vật lý>`, một request khởi động, rồi 3 request `n_predict` 64, `ignore_eos`, `cache_prompt`
  false, `temperature` 0. tokens/s = tổng `predicted_n` / tổng `predicted_ms`; RSS đỉnh là `VmHWM` của tiến trình server.
  Container và thư mục tạm bị xoá khi script thoát, kể cả khi bị ngắt (Ctrl-C, SIGTERM, mất SSH qua SIGHUP/SIGPIPE);
  SIGKILL thì không dọn được, khi đó xoá tay container `quillo-size-*`.
- Đo trên `lab-open` 5120 MB (cùng cấu hình 2 vCPU / 5 GB và cùng loại host với máy staging của khách) vì máy staging do
  IT khách quản và chạy benchmark ở đó cần phiếu thay đổi; ghi rõ điều đó trong báo cáo, và đo lại trên máy khách khi
  được phép. Ba lần đo liên tiếp: 47,0 / 45,0 / 45,4 tokens/s, RSS 612–613 MB. Trên máy dùng chung, ±30% giữa hai
  lần đo là bình thường: con số cho khách là "khoảng 45".
- Tuỳ chọn GPU: `make size SSH="ssh <pc>" GPU=1 MODEL=fde-models/qwen2.5-1.5b-instruct-q4_k_m.gguf` dùng image
  `server-cuda-b11718` đã có sẵn trên máy GPU và `-ngl 99`.

## Rủi ro

- RAM trống thực tế nhỏ hơn `MemTotal` khi máy có tải khác; benchmark đo lúc máy rảnh.
- Model 0,5B trả lời ngắn và đôi khi bỏ sót điều khoản: chất lượng phải chứng minh bằng eval trên CUAD (M09), không chỉ
  bằng tokens/s.
