# Cloud & IaC của track FDE (module 19, Cloud lab C1–C3)

Bài Cloud chấm qua `fdecloud.py` ở gốc repo. Phần chấm mặc định chạy **offline, không tốn tiền**: kiểm tĩnh OpenTofu,
lint IAM, quét secret, bảng chi phí. Phần chạy trên cloud thật (Cloud lab) là opt-in ba lớp và mặc định skip.

## Cài `tofu`

Dùng đúng bản OpenTofu của track DevOps: 1.13.2, cài theo
[module 08 DevOps, mục 0](../../tracks/devops/modules/08-iac-provisioning/README.md#0-cài-đặt) (kiểm chữ ký GPG và
sha256, cài vào `~/.local/bin`, không cần sudo). Bảng công cụ chung: [`setup/DEVOPS-TOOLS.md`](../DEVOPS-TOOLS.md).
Cần thêm `bwrap` (sandbox của test), như module 02 DevOps. Thiếu `tofu` thì test kiểm tĩnh skip kèm link này.

## Provider ghim và mirror offline

`fdecloud.PROVIDERS` ghim ba provider. Chạy một lần (cần mạng, khoảng 1 phút):

```bash
uv run python -m fdecloud mirror
```

| Provider | Bản | Ngày phát hành | Mirror | Dung lượng | sha256 của binary `linux_amd64` |
| --- | --- | --- | --- | --- | --- |
| `hashicorp/aws` | 6.12.0 (= `testkit.TOFU_AWS_PROVIDER`) | (ghim từ track DevOps) | `~/.cache/devops-track/tofu-plugins` (dùng chung với DevOps) | ~780 MB | `ced8448d9b01492e6a63ef45a77879aa6982a2a85ea0f3c685573ad23b798339` |
| `hashicorp/google` | 8.12.0 | 2026-11-17 | `data/raw/fde-tofu-plugins` | ~136 MB | `9d091ba7120e06d97b03ae1d63fdd382ab26e163cf304ae38114a4d1725f02f6` |
| `hashicorp/azurerm` | 5.16.0 | 2026-12-03 | `data/raw/fde-tofu-plugins` | ~220 MB | `2b0e58a66357be3ffb1471b0f111e849f9aff64ae8cfbdc8c0d4f81c9b22cf37` |

Hai bản google/azurerm là bản mới nhất có tuổi ≥2 tuần lúc ghim (20/12/2026). Lệnh `mirror` viết cấu hình riêng (không
dùng HCL của bài) và chạy `tofu init` trong sandbox với `plugin_cache_dir` trỏ vào mirror. Từ đó kiểm tĩnh chỉ cài
provider từ hai mirror này (`filesystem_mirror`, không registry). Bài chỉ dùng được ba provider trên.

## Kiểm tĩnh (`fdecloud.static_check`)

Bản chép của thư mục bài chạy qua `testkit.run_sandboxed`. Env dựng bởi `testkit.tofu_env` với endpoint chết và proxy
hố đen, nên mọi request ra ngoài bị từ chối ngay. Các bước:

1. `tofu fmt -check -recursive`;
2. `tofu init -backend=false` từ mirror;
3. `tofu validate`;
4. `tofu test` khi có `*.tftest.hcl`. Mọi tệp test phải khai `mock_provider`, không thì báo lỗi mà không chạy.

Cấu hình có `no_proxy`, `http_proxy`, `https_proxy`, `custom_ca_bundle` bị từ chối như ở track DevOps
(`testkit.tofu_config_problems`).

## Luật IAM (`fdecloud.iam_problems`)

Mỗi lỗi nêu statement (số thứ tự và `Sid`) và mã luật:

| Mã | Luật |
| --- | --- |
| `star-star` | Không Allow `"Action": "*"` cùng `"Resource": "*"` |
| `no-not` | Không dùng `NotAction` hay `NotPrincipal` |
| `passrole-star` | Không có `iam:PassRole` (kể cả qua wildcard như `iam:Pass*`) trên `"Resource": "*"` |
| `kms-star` | Không dùng `kms:*` |
| `principal-specific` | Trust policy: `Principal.AWS` là ARN account/role/user cụ thể hoặc số account 12 chữ số, không `*`, không wildcard |
| `external-id` | Trust policy cho `Principal.AWS`: có `Condition.StringEquals."sts:ExternalId"` khác rỗng (principal `Service` không cần) |

LocalStack không thực thi IAM, nên quyền được chấm bằng `fdecloud.allowed(policies, action, resource, boundary=None)`.
Đây là bộ đánh giá tập con:
- cần một Allow khớp; Deny khớp ở bất kỳ policy nào cũng thắng;
- có permission boundary thì boundary cũng phải cho phép (lấy giao);
- Action không phân biệt hoa thường, Resource có; wildcard `*` và `?`;
- hỗ trợ `NotAction`, `NotResource`; statement có `Condition` thì báo lỗi (không đoán).

## Luật secret (`fdecloud.secret_problems`)

Quét `.tf`, `.tofu`, `.hcl`, `.tfvars`, `.tfvars.example`, `.json`, `.sh`, `.md`, `.yaml`, `.yml`, bỏ `.git`,
`.terraform`. Mỗi lỗi dạng `tệp:dòng: [loại] gợi ý`, **không bao giờ in giá trị secret**.

| Loại | Bắt |
| --- | --- |
| `aws-access-key`, `aws-session-key` | `AKIA…`, `ASIA…` (20 ký tự) |
| `aws-secret-key` | `aws_secret_access_key` gán chuỗi 40 ký tự |
| `private-key-block` | `-----BEGIN … PRIVATE KEY-----` |
| `gcp-private-key` | `"private_key": "…"` của key JSON service account |
| `client-secret` | `client_secret` gán giá trị thật (≥16 ký tự; `var.…`, `local.…`, `${…}` không tính) |
| `unsensitive-output` | `output` có tên hoặc thuộc tính cuối của `value` chứa password/secret/private_key/token/access_key mà thiếu `sensitive = true` |
| `tfstate` | Có tệp tên chứa `.tfstate` |
| `gitignore` | `.gitignore` thiếu hoặc không chặn `terraform.tfstate`, `terraform.tfstate.backup`, `prod.tfvars` (vd. `*.tfstate*` và `*.tfvars`; `!*.tfvars.example` được) |

Ví dụ trong tài liệu: giá trị có chữ `EXAMPLE` (quy ước của AWS, vd. `AKIAIOSFODNN7EXAMPLE`) không bị tính.

## Bảng chi phí (`fdecloud.cost_problems`)

Mỗi Cloud lab có `COST.md`:
- dòng `Ngày lấy giá: YYYY-MM-DD` và dòng `Nguồn:` kèm URL trang giá;
- bảng `| Tài nguyên | Đơn giá | Thời gian | Thành tiền |` có ≥3 dòng tài nguyên và dòng `Tổng`;
- `Tổng` bằng tổng cột `Thành tiền` và ≤ trần của lab;
- mục `## Dọn dẹp` có `tofu destroy` và `leftovers`.

Số đọc theo USD, dấu thập phân `.` hoặc `,` (không dùng dấu phân cách hàng nghìn). Mẫu:
`tests/fixtures/fdecloud/COST.md`.

## Biến của test live

Đặt trong `setup/.env` (không commit) hoặc môi trường. Test live chỉ chạy khi có **đủ ba điều kiện**:

1. `FDE_CLOUD_LIVE=1`;
2. biến profile/project của lab:
   - AWS: `FDE_AWS_VENDOR_PROFILE`, `FDE_AWS_REGION` (C1 thêm `FDE_AWS_CUSTOMER_PROFILE`);
   - GCP: `FDE_GCP_PROJECT`, `FDE_GCP_CREDENTIALS_FILE`;
   - Azure: `FDE_AZURE_SUBSCRIPTION`;
3. `FDE_CLOUD_BUDGET_USD` là số dương ≤ trần của lab.

Thiếu một điều kiện thì test skip, nêu tên biến còn thiếu và trỏ về mục dưới. `FDE_CLOUD_ALERT_EMAIL` là email nhận
cảnh báo budget.

`fdecloud.require_cloud` dựng env của tiến trình con **từ đầu**: chỉ `PATH`, `HOME`, `LANG` và đúng profile/project đã
khai. AWS có `AWS_PROFILE`, region, `AWS_EC2_METADATA_DISABLED=true`. Mọi `AWS_*`, `GOOGLE_*`, `ARM_*`, `AZURE_*` sẵn
có trong môi trường bị bỏ, nên `AWS_ACCESS_KEY_ID` hay profile `default` trong `~/.aws/credentials` không bao giờ được
dùng. Dùng profile SSO (IAM Identity Center), không dùng access key dài hạn.

## Chi phí và dọn dẹp

Mỗi lần chạy live có `run_id` riêng. Mọi tài nguyên mang tag/label `fde-run=<run_id>` và `fde-expires=<YYYY-MM-DD>`
(ngày mai). Thứ tự của một lab:
1. dựng budget trước tiên;
2. apply;
3. `tofu destroy` trong `finally`;
4. `leftovers` phải rỗng.

```bash
uv run python -m fdecloud leftovers aws --run-id <run_id>
uv run python -m fdecloud sweep aws --run-id <run_id>
uv run python -m fdecloud sweep aws --run-id <run_id> --yes
```

- **`leftovers`** (exit 1 khi còn sót) quét region của lab theo hai cách:
  - mọi tài nguyên **tính phí** (EC2 instance, EBS volume, Elastic IP, NAT gateway, VPC endpoint) không mang
    `fde-run` hoặc mang đúng `run_id`;
  - mọi tài nguyên khác mang `fde-run` khớp (Resource Groups Tagging API).
- **`sweep`** bắt buộc `--run-id` (không wildcard). Nó chỉ xoá tài nguyên tính phí mang **đúng** `fde-run=<run_id>`,
  theo thứ tự instance, NAT, endpoint, EIP, volume. Tài nguyên khác cùng tag được báo "xoá tay". Thiếu `--yes` thì chỉ
  liệt kê.
- `leftovers`/`sweep` hiện có cho `aws`. GCP và Azure làm cùng Cloud lab C2, khi đã chọn cloud.

Trần mỗi lần chạy, cách dựng budget và chi phí ước tính nằm trong README và `COST.md` của từng lab.
