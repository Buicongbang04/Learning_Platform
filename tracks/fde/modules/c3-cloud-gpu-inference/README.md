# Cloud lab C3: GPU trên cloud cho khách

Khách hỏi "chạy model lớn hơn trên GPU thì tốn bao nhiêu?" trước khi mua card. Lab này thiết kế **một máy GPU T4 thuê theo giờ (spot)
trên AWS, làm và chấm trên máy bạn**: dựng báo cáo tokens/s từ kết quả llama.cpp mẫu, đổi ra USD mỗi triệu token và so với máy on-prem của báo cáo
ROI M13. Rủi ro lớn nhất của lab GPU là quên tắt, nên mọi máy có hạn tắt sống qua reboot, trần giá mỗi giờ, hành vi tắt là
terminate, và một kiểm toán tìm máy GPU thiếu lớp nào.

Phần chấm mặc định chạy offline: `fdecloud.static_check` (mock provider), kiểm user-data hẹn giờ tắt, hàm chi phí mỗi token, đọc
quota bằng `botocore.stub`, dựng báo cáo từ kết quả `llama-bench` mẫu, kiểm toán trên dữ liệu dựng sẵn. Phần live là opt-in ba
lớp với trần 10 USD và mặc định skip. **Phần live của lab chưa được kiểm trên cloud thật**: repo chưa có số đo GPU thật nào.

**Không cần tài khoản cloud, không tốn tiền.** Bài đạt khi các test offline xanh. Test `test_live_*` mặc định SKIP và
không tính vào việc hoàn thành lab; mục 1 và các lệnh `leftovers`, `sweep`, budget chỉ cần làm nếu bạn tự chọn chạy cloud
thật. Không chạy thật thì đọc chúng như lý thuyết.

Sau lab này bạn sẽ:

- Kiểm quota GPU và tính chi phí một lần chạy trước khi apply.
- Dựng máy GPU spot có hạn tắt sống qua reboot, trần giá mỗi giờ, và tắt là terminate.
- Chạy benchmark LLM trên GPU qua SSM và viết báo cáo tokens/s, USD mỗi triệu token.
- So chi phí mỗi token giữa GPU cloud và máy on-prem ở cùng mức tải, tìm điểm hoà vốn.
- Kiểm toán tài khoản tìm máy GPU đang chạy thiếu lớp tự tắt.

## 1. Chuẩn bị tài khoản (chỉ khi chạy cloud thật)

- Một account AWS riêng cho lab, đăng nhập bằng IAM Identity Center (SSO), không root, không access key dài hạn; cách tạo
  profile như [lab C1 mục 1](../c1-aws-byoc/README.md).
- **Quota**: tài khoản mới thường có quota "All G and VT Spot Instance Requests" (`L-3819A6DF`) bằng 0. `g4dn.xlarge` cần 4
  vCPU. Kiểm bằng `uv run python quota.py` (basic 03) và xin tăng trong Service Quotas trước 1–3 ngày.
- Region: `us-east-1` thường rẻ nhất và nhiều chỗ spot; `ap-southeast-1` gần Việt Nam hơn nhưng giá cao hơn.
- `setup/.env` (không commit): `FDE_AWS_VENDOR_PROFILE`, `FDE_AWS_REGION`, `FDE_CLOUD_BUDGET_USD=10`, `FDE_C3_MODEL` (tệp GGUF
  `llm-medium` của capstone). Bật `FDE_CLOUD_LIVE=1` chỉ trong terminal của lần chạy (không đặt trong `setup/.env`: `fdecloud` từ
  chối cờ đó nếu nằm trong tệp).
- **Budget riêng của C3**: apply `budget/` của basic 01 (hạn mức tới 10 USD, tên `fde-c3-…`) **trước** mọi thứ:
  `TF_VAR_alert_email=<email> tofu -chdir=<repo>/…/c3-cloud-gpu-inference/exercises/basic/01-gpu-autostop/starter/budget apply`.
  Mọi test live của C3 gọi `fdecloud.require_budget` và skip khi account chưa có budget COST ≤ 10 USD; kiểm tay bằng
  `uv run python -m fdecloud budget aws --profile <profile> --cap 10`.

## 2. Chi phí và ngân sách

| Phần | Bài | Ước tính một lần chạy |
| --- | --- | --- |
| Đọc quota | basic 03 | 0 USD |
| Máy spot TTL 15 phút | basic 01 | khoảng 0,10 USD |
| Benchmark 1 giờ | intermediate 01 | khoảng 0,33 USD |
| TTL 10 phút, chờ tối đa 25 phút | intermediate 02 | khoảng 0,17 USD |
| Dự phòng: các lớp tắt hỏng, 12 giờ giá on-demand | | khoảng 6,31 USD |
| **Tổng** | | **dưới 7 USD**, trần `FDE_CLOUD_BUDGET_USD ≤ 10` |

Mọi bảng chi phí của C3 giả định region `us-east-1`, ngày lấy giá 2026-12-21, nguồn ở `COST.md` của basic 03. Giá spot đổi
theo giờ; `max_price` 0,30 USD/giờ là trần **giá mỗi giờ**, không giới hạn số giờ chạy. Ở `ap-southeast-1`, giá on-demand
`g4dn.xlarge` cao hơn (khoảng 0,74 USD/giờ theo bảng giá công bố, kiểm lại), nên dòng dự phòng 12 giờ lên khoảng 8,8 USD và tổng
lần chạy chạm sát trần 10 USD: ở region đó, giảm dự phòng bằng TTL ngắn hơn hay nâng trần có chủ đích.

Budget chỉ gửi email cảnh báo, số chi tiêu trễ nhiều giờ, và không dừng máy nào. Chặn cứng duy nhất là các lớp tự tắt trên máy
và teardown.

```mermaid
flowchart TD
    Q[Quota spot G ≥ 4 vCPU?<br/>basic 03] -->|không| Wait[Xin quota, chờ 1–3 ngày]
    Q -->|có| B[Budget 10 USD]
    B --> G[Máy g4dn.xlarge spot<br/>max_price 0,30]
    G --> L1[Trần giá mỗi giờ: giá spot vượt thì AWS thu hồi]
    G --> L2[Lớp 2: shutdown -h +TTL]
    G --> L3[Lớp 3: tắt là terminate]
    L1 & L2 & L3 --> A[Kiểm toán + leftovers]
```

## 3. Các lớp tự tắt

Mỗi lớp chặn một kiểu rủi ro khác nhau, và chỉ một lớp giới hạn **thời gian**:

- **Hạn tắt** (thời gian): user-data gọi `shutdown -h +N` ngay dòng đầu, rồi ghi hạn tuyệt đối vào `/etc/fde-deadline` và cài
  systemd timer `fde-deadline.timer` kiểm mỗi phút. `shutdown -h +N` mất sau reboot; timer thì chạy lại khi máy khởi động
  và tắt ngay nếu đã quá hạn.
- **Tắt là terminate**: chặn máy "đã tắt" mà ổ vẫn tính tiền.
- **Trần giá spot** (`max_price`): chỉ chặn giá mỗi giờ tăng vọt, **không** giới hạn số giờ chạy.

Không lớp nào chặn được việc ai đó tắt timer bằng tay hay đổi sang on-demand; đó là việc của kiểm toán và budget.
Ngoài ba lớp là budget và `fdecloud leftovers`. Kiểm toán ở intermediate 02 chạy được trên account của khách hằng ngày bằng
role chỉ đọc.

## 4. Chi phí mỗi token: cloud và on-prem

```mermaid
flowchart LR
    Bench[llama-bench<br/>tokens/s] --> Cloud[USD/1M token cloud<br/>= giá giờ / tokens mỗi giờ]
    M13[Báo cáo ROI M13<br/>khấu hao + vận hành] --> Onprem[USD/1M token on-prem<br/>= chi phí năm / tokens mỗi năm × tải]
    Cloud --> BE[Điểm hoà vốn<br/>triệu token mỗi tháng]
    Onprem --> BE
```

Cloud chỉ trả giờ chạy, on-prem trả cả năm dù rảnh, nên mức tải quyết kết luận. Với khách capstone còn một ràng buộc mạnh hơn
tiền: hợp đồng không được rời máy chủ của khách, nên cloud công cộng chỉ dùng cho benchmark và thử model bằng dữ liệu giả.

## 5. Dọn dẹp

1. Test live chạy `tofu destroy` khi kết thúc (`fdecloud.live_stack`), kể cả khi lỗi.
2. `uv run python -m fdecloud leftovers aws --run-id <run_id>`: không còn instance, spot request, volume.
3. Còn sót: `uv run python -m fdecloud sweep aws --run-id <run_id> --yes`; sweep huỷ spot request trước khi terminate máy, để
   spot không dựng lại máy.
4. Destroy lỗi: máy đã tự terminate là bình thường; lỗi hay gặp là bucket model còn đối tượng (thiếu `force_destroy`) hay state
   bị khoá.
5. Chạy kiểm toán của intermediate 02 trên cả account để chắc không còn máy GPU nào khác đang chạy.

## 6. Ôn nhanh: module 05, 18 và capstone

- Định cỡ GPU, VRAM, lượng tử hoá: [module 05](../05-gpu-field/README.md).
- GPU dùng chung giữa tenant: [module 18 mục 5](../18-system-design-fde/README.md).
- Số on-prem: báo cáo ROI M13 và định cỡ M05 của capstone.

## 7. Tài liệu tham khảo

- AWS: [Spot Instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-spot-instances.html);
  [Change instance initiated shutdown behavior](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/terminating-instances.html);
  [Amazon EC2 G4 instances](https://aws.amazon.com/ec2/instance-types/g4/);
  [Service Quotas](https://docs.aws.amazon.com/servicequotas/latest/userguide/intro.html);
  [AWS Deep Learning AMIs](https://docs.aws.amazon.com/dlami/latest/devguide/what-is-dlami.html).
- llama.cpp: [llama-bench](https://github.com/ggml-org/llama.cpp/tree/master/tools/llama-bench);
  [Docker images](https://github.com/ggml-org/llama.cpp/blob/master/docs/docker.md).
- Track này: lab C1, `setup/fde/CLOUD.md`, `fdecloud.py`.
