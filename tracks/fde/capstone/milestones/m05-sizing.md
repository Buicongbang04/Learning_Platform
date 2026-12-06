# M05: Định cỡ model theo phần cứng của khách

## Mục tiêu

Sau buổi demo, trưởng phòng pháp chế hỏi hai câu: "Câu trả lời có nhanh hơn được không?" và "Bên bạn có model lớn hơn,
sao không dùng?". IT hỏi thêm: "Muốn dùng model lớn thì phải mua gì?". Bạn trả lời bằng **số đo**, không bằng cảm giác:
máy hiện tại (2 vCPU, 5 GB RAM, không GPU) chạy được model nào, nhanh bao nhiêu, tốn bao nhiêu RAM, và muốn hơn thì cần
gì.

Máy staging do IT khách quản và chạy benchmark ở đó cần phiếu thay đổi, nên lần này bạn đo trên máy lab cùng cấu hình
(`lab-open`, 2 vCPU, 5120 MB, cùng loại host), bằng đúng bundle và đúng cờ sẽ chạy ở khách, và ghi rõ điều kiện đo.
Script phải chạy được nguyên vẹn trên máy khách khi được phép.

Dựa trên [module 05](../../modules/05-gpu-field/README.md) (công thức định cỡ, benchmark llama.cpp, chạy CPU khi không có
GPU) và bundle của M02.

## Cài đặt

Bộ chấm boot một máy `lab-open` sạch từ golden (RAM ngẫu nhiên trong 4608–5120 MB), chép bundle `SITE=lab` của
bạn vào và chạy script đo của bạn. Không có snapshot dẫn xuất.

```bash
nice -n 15 uv run python -m fdekit prepare lab-open
nice -n 15 uv run python tracks/fde/product/release.py build --version 1.0.0 --out tracks/fde/product/dist
```

Binary compose v5.6.1 đã ghim như M02–M04. Phần GPU là tuỳ chọn, chỉ chạy khi đặt `FDE_PC_SSH` (mục "PC GPU" của
`setup/fde/README.md`).

## Việc cần làm

1. **Quy tắc chọn model** (áp dụng y nguyên, bộ chấm kiểm): `mem_mb` là `MemTotal` của máy (MB, làm tròn xuống).
   - `mem_mb` < 6144 ⇒ `llm-small` (Qwen2.5-0.5B-Instruct Q4_K_M, có trong bundle);
   - `mem_mb` ≥ 6144 ⇒ `llm-medium` (Qwen2.5-1.5B-Instruct Q4_K_M).

   Lý do của ngưỡng (`REQUIREMENTS.yaml` 4096 MB cho stack với `llm-small`; `llm-medium` thêm ~1,1 GB RSS theo số đo
   module 05; cộng dự phòng) viết trong báo cáo của bạn.
2. **`sizing/benchmark.sh`** (POSIX sh, chạy trên máy đích bằng user thường, không sudo, không mạng) và target
   **`make size SSH=... [REMOTE_BUNDLE=...] [SIZING=...]`**: chạy benchmark trên máy đích qua `SSH` rồi ghi lại
   frontmatter của `SIZING` (mặc định `reports/sizing.md`), giữ nguyên phần thân viết tay; `SIZING` chưa có thì lấy thân
   từ `reports/sizing.md`. Benchmark:
   - đọc phần cứng: `nproc`, `MemTotal`, số core vật lý (CPU logic cùng `physical_package_id` và `core_id` tính là một),
     tên GPU nếu `nvidia-smi --query-gpu=name` chạy được;
   - chọn model theo quy tắc trên; lấy GGUF và image `ghcr.io/ggml-org/llama.cpp:server-b11718` **từ bundle** ở
     `REMOTE_BUNDLE` trên máy đích (nạp image nếu máy chưa có), không tải gì;
   - chạy llama.cpp server trong container với `-c <ctx> -np 1 -t <threads>`, chờ `/health` 200, một request khởi động
     (không tính) rồi 3 request `POST /completion` với `n_predict` 64, `ignore_eos` true, `cache_prompt` false,
     `temperature` 0; `tokens_per_s` = tổng `timings.predicted_n` / tổng `timings.predicted_ms` × 1000; `peak_mem_mb` =
     `VmHWM` của tiến trình server đổi sang MB, đọc sau 3 request;
   - không để lại container nào (kể cả khi bị ngắt).
3. **`reports/sizing.md`** đo bằng `make size` trên `lab-open` 5120 MB, frontmatter YAML:

   ```yaml
   ---
   site: lab-open          # hồ sơ máy đã đo
   cpus: 2                 # nproc
   mem_mb: 4913            # MemTotal, MB
   gpu: null               # null hoặc tên GPU
   model: llm-small        # theo quy tắc ở bước 1
   threads: 2              # số luồng llama.cpp đã dùng, 1..số core vật lý
   ctx: 4096               # context đã dùng (≥ 2048; quillo chạy 4096)
   tokens_per_s: 47.0      # số đo
   peak_mem_mb: 613        # VmHWM của server, MB
   ---
   ```

   Phần thân: kết luận cho khách (máy làm được gì, tốc độ kèm điều kiện đo), giới hạn và rủi ro, muốn hơn thì cần gì
   (RAM, GPU cụ thể), cách đo và sai số. Phần thân không chấm tự động; đó là thứ bạn gửi khách.
4. **(Tuỳ chọn) PC GPU:** `benchmark.sh` nhận tham số dạng `khoá=giá trị` và in **đúng chín trường frontmatter**
   (YAML, mỗi dòng `khoá: giá trị`, không có dòng `---`) ra stdout; mọi thông báo khác ra stderr. Bộ chấm chạy thẳng
   `sh benchmark.sh bundle=<thư mục> gpu=<0|1> model=<GGUF, đường dẫn tương đối với home> prefix=<tiền tố tên container>`
   trên PC. `gpu=1` dùng image `ghcr.io/ggml-org/llama.cpp:server-cuda-b11718` (đã có sẵn trên PC) với `--gpus all
   -ngl 99`; `gpu=0` chạy bản CPU `server-b11718`; có `model=` thì dùng GGUF đó thay cho GGUF trong bundle. Chuẩn bị PC
   như bài advanced 01 của module 05. `make size` truyền các tham số này qua biến `GPU`, `MODEL`, `SIZE_PREFIX`.

Giới hạn thời gian từng bước (gấp đôi số đo trên máy của repo trở lên): `make bundle` ≤120 s, `make size` ≤150 s (đo:
~17 s lần đầu, gồm nạp image), `benchmark.sh` trên PC ≤240 s mỗi lần.

## Kết quả nộp

`sizing/benchmark.sh`, target `make size`, `reports/sizing.md` có frontmatter đo thật.

```bash
uv run pytest tracks/fde/capstone -k m05 -q -rs     # ~1 phút, một VM lab-open; test GPU skip khi chưa đặt FDE_PC_SSH
```

## Tiêu chí đạt

- [ ] `test_m05_sizing_frontmatter` (không boot VM): `reports/sizing.md` mở đầu bằng frontmatter YAML có đủ chín trường;
  `site` là `lab-open`; `cpus`, `mem_mb`, `threads`, `ctx` là số nguyên (`cpus` ≥ 1, `mem_mb` ≥ 512, `1 ≤ threads ≤ cpus`,
  `ctx` ≥ 2048); `gpu` là `null` hoặc chuỗi không rỗng; `model` ∈ {`llm-small`, `llm-medium`} và đúng quy tắc ở bước 1
  theo chính `mem_mb`; `tokens_per_s`, `peak_mem_mb` là số > 0 và `peak_mem_mb` < `mem_mb`.
- [ ] `test_m05_benchmark_reproduces`: test dựng bundle `SITE=lab` như M02, boot `fdekit.vm("lab-open")` với RAM chọn
  ngẫu nhiên trong 4608–5120 MB (bước 64 MB), chép bundle vào `/home/fde/bundle`, rồi chạy `make size SSH=<lệnh ssh của
  test> REMOTE_BUNDLE=/home/fde/bundle SIZING=<tệp tạm>` trong sandbox (repo chỉ đọc, chỉ ghi được thư mục của tệp tạm),
  ≤150 s, trong ngân sách chung 270 s:
  - trước `make size` VM chưa có image `ghcr.io/ggml-org/llama.cpp:server-b11718`; sau đó image đã có (nạp từ bundle) và
    `docker events` từ lúc gọi `make size` có ít nhất một sự kiện `start` của container từ image đó;
  - `make size` thoát `0`, ghi `SIZING`, frontmatter mới đạt mọi quy tắc của test trên (trừ `site` chỉ kiểm là `lab-open`);
  - không còn container nào trên máy;
  - `cpus` = `nproc` của VM, `mem_mb` lệch `MemTotal` của VM ≤2 MB, `gpu` null, `model` đúng quy tắc theo `MemTotal`,
    `threads` ≤ số core vật lý;
  - bộ chấm tự đo lại ngay sau đó trên cùng VM (một container từ image và GGUF trong bundle, đúng `model`, `threads`,
    `ctx` của frontmatter mới, cùng loại request): `tokens_per_s` trong khoảng **0,5× – 2×** số đo lại, `peak_mem_mb`
    trong khoảng **0,75× – 1,33×** `VmHWM` đo lại;
  - so với `reports/sizing.md` đã commit: cùng `model` và `cpus`, `mem_mb` lệch ≤640 MB, và `tokens_per_s` đã commit
    trong khoảng **0,5× – 2×** số vừa đo (số trong báo cáo phải tái lập được trên cùng hồ sơ).
- [ ] `test_m05_gpu_optional` (tuỳ chọn): skip kèm hướng dẫn khi chưa đặt `FDE_PC_SSH`, không bao giờ tự dò PC. Khi có PC (đã
  chuẩn bị như bước 3 của bài advanced 01 module 05: cả hai image `server-b11718` và `server-cuda-b11718` đã pull, GGUF
  `llm-medium` ở `~/fde-models/`): test chép `sizing/benchmark.sh` vào `~/fde-ex-<run_id>/` trên PC rồi chạy hai lần `gpu=0` và `gpu=1`, cùng
  `model=fde-models/qwen2.5-1.5b-instruct-q4_k_m.gguf`, `bundle=fde-ex-<run_id>`, `prefix=fde-ex-<run_id>`, mỗi lần
  ≤240 s: cả hai thoát `0`, stdout là YAML có `tokens_per_s` là số, không để lại container nào có tên chứa tiền tố đó, `gpu` của
  lần GPU khớp `nvidia-smi --query-gpu=name` trên PC, và `tokens_per_s` GPU > CPU.
- [ ] Thiếu KVM, golden image `lab-open`, bản phát hành hay binary compose đã ghim thì test skip kèm lệnh cần chạy; chưa
  đặt `FDE_CAPSTONE_DIR` thì skip. Repo thiếu `Makefile`, `sizing/benchmark.sh` hay `reports/sizing.md` thì FAIL kèm tên
  tệp.
