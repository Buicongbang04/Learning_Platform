# FDE Phase 4: việc hoãn sau review toàn nhánh

Các mục dưới đây do review toàn nhánh Phase 4 nêu ra, hoặc còn mở từ các phase trước, nhưng chưa sửa trong PR
`fde-phase4`. Lý do hoãn: sửa thì phải dựng lại snapshot và đo lại nhiều milestone, cần cloud thật mà người học chưa cho
chạy, hoặc chỉ là vệ sinh mã. Mỗi mục ghi chỗ, vấn đề và hướng sửa đề xuất.

## Snapshot và bộ cài

1. **Khoá cache của `capstone-m06`, `capstone-m07`, `capstone-m16` băm cả thư mục.** `INPUTS` trong
   `setup/fde/derived/capstone-m06.py:19`, `capstone-m07.py:27` và `capstone-m16.py:21` gồm cả `delivery/` (và `deploy/`,
   `connector/` với m06/m07). Sửa bộ cài Podman làm cũ cả hai snapshot k3s, sửa bộ cài k3s làm cũ snapshot Podman, dù
   snapshot đó không chạy tệp vừa sửa. Mỗi lần như vậy tốn một lượt dựng lại ba snapshot. Hướng sửa: mỗi snapshot chỉ liệt
   kê tệp mà bản dựng của nó thật sự đọc (m06/m07: `delivery/k3s/`, `delivery/build_bundle.sh`, `release.lock`, …; m16:
   `delivery/podman/`, `delivery/build_bundle.sh`, …), kèm một test so danh sách đó với các tệp mà `Makefile` gọi tới cho
   site tương ứng. Làm ở lần sửa kế tiếp vốn đã buộc dựng lại các snapshot này, để không tốn thêm một lượt dựng.
2. **Bộ cài Podman chưa so id image của container đang chạy.** `tracks/fde/capstone/solutions/project/delivery/podman/install.sh`
   (bước 10) đi đường nhanh khi unit active, dấu `~/quillo/.applied` khớp, đủ container đang chạy và `/healthz` 200. Dấu
   băm id image vừa nạp chứ không phải id image của container đang chạy, nên nếu ai đó `podman run` lại một container bằng
   image khác dưới cùng nhãn project thì cài lại vẫn giữ nguyên. Hướng sửa: so tập id image vừa nạp với
   `podman ps --filter label=com.docker.compose.project=quillo --format '{{.ImageID}}'` (rút gọn cùng độ dài) và đi
   đường chậm khi khác.
3. **Đã sửa (21/12/2026): cảnh `disk-full` của m16 có lúc không dựng được.** Trước đây 1 trên 6 lần chạy cả
   `tracks/fde/capstone/tests/test_m16.py` với `SOLUTION=1` chờ hết 90 s mà `quillo.service` chưa `failed`. Nguyên nhân:
   cảnh lấp đĩa lúc container còn chạy rồi `restart`; lần dừng trong restart trả lại khoảng 200 KB (đo được: còn 0 byte
   lúc `deactivating`, 204800 byte lúc `failed`), nên tuỳ thời điểm `mkdir .../overlay/<id>/merged` của vài container
   vẫn thành công. Ở lần đo, `db` và `embed` khởi động được, `llm` mới gặp ENOSPC; khi cả lượt đầu khởi động được thì
   `compose up --wait` chờ healthcheck tới 180 s. Sửa: cảnh dừng unit, `podman container cleanup --all`, lấp đĩa rồi mới
   `start --no-block`; compose lỗi ngay ở bước đọc image (`write /var/tmp/...: no space left on device`), không container
   nào khởi động. Bộ chấm chờ unit `failed` và journal của unit có `no space left on device`; khi hết giờ, `Scene.broken`
   in `podman ps -a`, `df` và `systemctl --user status`. Kiểm: cả tệp 5/5 lần (3 lần chạy kèm 2 tiến trình `yes` chiếm
   CPU), dựng cảnh 19,1–19,3 s mỗi lần.

## Bảo mật

4. **Phase 2 #1: NetworkPolicy của `quillo-api` chưa có `from`.**
   `tracks/fde/capstone/solutions/project/deploy/networkpolicy.yaml:9-10` chỉ ghi `ports: [{port: 8080}]`, nên mọi pod
   trong cluster gọi được api. Hướng sửa giữ như Phase 2: thêm `from` với `namespaceSelector` + `podSelector` của ingress
   controller do IT cung cấp (đưa vào `sites/lawfirm-prod.conf`), giữ luồng `port-forward` của bộ chấm, cập nhật
   `test_m06_networkpolicy_minimal`, ghi lý do trong `reports/lawfirm-prod.md`. Lý do hoãn trước đây (phải dựng lại
   `capstone-m06`/`capstone-m07` và đo lại M06–M10) không còn đứng: vòng sửa cuối của Phase 4 đã dựng lại cả hai snapshot
   vì `delivery/` đổi. Nên làm cùng mục 1 ở lần sửa kế tiếp, khi các snapshot này đằng nào cũng phải dựng lại.
5. **Kiểm base64 của secret ở m16 và M08 chỉ xét lề 0.** `tracks/fde/capstone/tests/test_m16.py:350` và
   `tracks/fde/capstone/tests/test_m08.py:161` (`forms`) chỉ tìm `base64(secret)`. Secret nằm giữa một chuỗi lớn hơn rồi
   mới mã hoá (ví dụ cả tệp `quillo.env` được base64) sẽ ra chuỗi khác theo vị trí byte, nên lọt. Hướng sửa: dùng lại
   `secret_forms` của M14 (`tracks/fde/capstone/tests/test_m14.py:89`): base64 ở cả ba cách căn lề, bỏ ký tự đầu và cuối
   phụ thuộc byte bên cạnh; nên đưa hàm đó vào `capstonekit` cho ba milestone dùng chung, rồi chạy lại M08, M14, m16 với `SOLUTION=1`.
6. **`fdecloud.leftovers` chỉ quét region của lab (AWS).** `fdecloud.py:1072` nhận một `region` (mặc định region của
   lab) và chỉ liệt kê tài nguyên AWS ở đó. Người học `tofu apply` nhầm sang region khác (`AWS_REGION` khác profile,
   provider alias) thì tài nguyên vẫn tính tiền mà `leftovers` báo sạch. Nhánh GCP không bị: Cloud Asset Inventory quét cả
   project. Hướng sửa: gọi `ec2.describe_regions(AllowAll=False)` rồi quét tài nguyên tính phí ở mọi region đã bật (có
   trần thời gian), Resource Groups Tagging API gọi theo từng region; thêm test với session giả nhiều region.

## Phase 3 còn mở

7. **Phase 3 #1–#3: luật evidence của judge.** `FORBIDDEN_EVIDENCE` sót cách viết, `NUMBER_DEMAND` nhận mọi chữ số,
   evidence chỉ bị chặn khi trùng y hệt. Vẫn hoãn vì siết judge thì phải đo lại mọi bài mẫu; hướng sửa giữ như
   `2026-12-06-fde-phase3-followups.md`.
8. **Phase 3 #4: từ khoá persona cũ còn chung chung.** Persona mới của Phase 4 đã dùng cụm cụ thể; persona m11 và module 11
   I1 chưa đổi.
9. **Phase 3 #7: transcript làm giả được.** Thiết kế dựa trên tự giác, giữ ghi chú để không tưởng là đã chống được.
   Phase 4 thêm take-home có bộ test ẩn đọc được trong `solutions/`, cùng giả định.
10. **Phase 3 #8: judge gọi model hai lần trên CPU.** Test judge vẫn hay SKIP vì hết ngân sách 140 s trên máy chỉ có CPU.
11. **Phase 3 #13: bài tài liệu đổ lỗi bằng traceback** khi đầu vào sai kiểu. Mã mới của Phase 4 đã kiểm kiểu trước;
    module 14 chưa sửa.
12. **Phase 2 #3: hai bản logic "IT áp idp-request.json"** (`setup/fde/derived/capstone-m07.py:76` và
    `capstonekit.apply_idp_request`). m16 không dùng Keycloak nên Phase 4 không chạm; làm cùng mục 1 và 4.

## Cloud lab: phần live chưa kiểm trên cloud thật

Phần offline của C1–C3 đã kiểm (21/12/2026). Builder không chạy live vì người học chưa trả lời các câu hỏi ở mục sau. Các
chỗ `SOLUTION.md` ghi "chưa kiểm trên cloud thật":

13. **C1 (AWS BYOC).**
    - `c1-aws-byoc/solutions/basic/01-budget-first`: phần live (budget và cảnh báo thật).
    - `c1-aws-byoc/solutions/basic/03-vendor-customer-roles`: phần live (assume role chéo account thật).
    - `c1-aws-byoc/solutions/intermediate/01-private-ec2-ssm`: chưa đo thời gian cài; `dnf install docker` qua S3 gateway
      endpoint mới dựa trên tài liệu Amazon Linux 2023, chưa chạy.
    - `c1-aws-byoc/solutions/intermediate/02-teardown`: phần live (mới kiểm với `tofu`, `uv` giả).
14. **C2 (GCP/Azure).**
    - `c2-gcp-azure/solutions/basic/01-billing-budget`: phần live.
    - `c2-gcp-azure/solutions/basic/03-impersonation`: phần live.
    - `c2-gcp-azure/solutions/intermediate/01-private-vm-iap`: chưa đo thời gian, chưa kiểm cách cài gói Docker từ `debs/`.
    - `c2-gcp-azure/solutions/intermediate/02-teardown`: phần live.
15. **C3 (GPU trên cloud).**
    - `c3-cloud-gpu-inference/solutions/basic/01-gpu-autostop`: phần live, kể cả việc timer tắt máy sau reboot.
    - `c3-cloud-gpu-inference/solutions/basic/03-cost-and-quota`: phần live.
    - `c3-cloud-gpu-inference/solutions/intermediate/01-gpu-benchmark`: chưa đo tokens/s của `llm-medium` trên T4; tên
      image `ghcr.io/ggml-org/llama.cpp:full-cuda` và cờ `--bench` lấy từ tài liệu Docker của llama.cpp, cần kiểm khi chạy.
    - `c3-cloud-gpu-inference/solutions/intermediate/02-ttl-terminate`: chưa đo thời gian từ `shutdown` tới `terminated`.

## Câu hỏi người học chưa trả lời (plan Phase 4, cuối tệp)

Người học quyết ngày 21/12/2026: **để sau, chưa chạy phần live**; track coi là xong ở mức offline, test live vẫn skip cho tới khi có account và ngân sách. C2 dùng **GCP** (đã trả lời câu 18 về chọn cloud). Phần live của C1–C3 còn chờ các câu trả lời dưới đây:

16. **Tài khoản AWS cho C1:** hai account (vendor + customer) qua AWS Organizations, hay hai account free tier riêng? Có IAM
    Identity Center để cấp credential ngắn hạn không?
17. **Trần ngân sách:** đồng ý 5 USD (C1), 5 USD (C2), 10 USD (C3) mỗi lần chạy không, budget tháng bao nhiêu, email nhận
    cảnh báo là gì (đặt trong `setup/.env`, không commit)?
18. **C2: GCP** (đã chọn ngày 21/12/2026). Còn hỏi: có billing account ID và quyền `billing.budgets.create` không?
19. **C3 GPU:** xin quota vCPU spot cho G-instance (1–3 ngày) hay chuyển sang GCP T4 spot? Region nào (`us-east-1` hay
    `ap-southeast-1`)?
20. **LocalStack:** dùng chung `localstack-devops` của track DevOps cho module 19 có ổn không (đang dùng chung; module 19
    với `SOLUTION=1` đạt 21/21 ngày 21/12/2026)?
21. **Builder có được chạy live trên tài khoản của bạn không**, hay bạn tự chạy rồi báo kết quả để builder cập nhật
    `SOLUTION.md`?
22. **OpenTofu thay Terraform** cho module 19 và Cloud lab có được không?
