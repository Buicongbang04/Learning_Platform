# Cloud & IaC của track FDE (module 19, Cloud lab C1–C3)

Bài Cloud chấm qua `fdecloud.py` ở gốc repo. Phần chấm mặc định chạy **offline, không tốn tiền**: kiểm tĩnh OpenTofu,
lint IAM, quét secret, bảng chi phí. Phần chạy trên cloud thật (Cloud lab) là opt-in ba lớp và mặc định skip;
không cần nó để hoàn thành bài nào.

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

Thư mục bài có symlink trỏ ra ngoài thì bị từ chối. Bản chép (giữ symlink nguyên dạng, không đi theo) chạy trong sandbox
bwrap của `testkit`, env `testkit.tofu_env` với endpoint chết và proxy hố đen. Khi `unshare -rn` dùng được (user
namespace không cần root, có sẵn trên Debian/Ubuntu đời mới; `fdecloud.network_namespace_ready()`), sandbox còn nằm
trong network namespace riêng không có card mạng nào, nên kể cả mã bỏ qua proxy cũng không ra được mạng. Máy không có
`unshare -rn` thì chỉ còn lớp proxy hố đen. Các bước:

1. `tofu fmt -check -recursive`;
2. `tofu init -backend=false` từ mirror;
3. `tofu validate`;
4. `tofu test` khi có `*.tftest.hcl`. Mỗi tệp test phải khai `mock_provider` cho **từng** provider bài dùng, không thì
   báo lỗi mà không chạy.

Cấu hình có `no_proxy`, `http_proxy`, `https_proxy`, `custom_ca_bundle` bị từ chối như ở track DevOps
(`testkit.tofu_config_problems`).

## Luật IAM (`fdecloud.iam_problems`)

Mỗi lỗi nêu statement (số thứ tự và `Sid`) và mã luật:

| Mã | Luật |
| --- | --- |
| `action-star` | Không Allow `"Action": "*"` hay `"*:*"`, dù Resource là gì |
| `no-not` | Không dùng `NotAction` hay `NotPrincipal` |
| `passrole-star` | Không có `iam:PassRole` (kể cả qua wildcard như `iam:Pass*`) trên `"Resource": "*"`, trên ARN kết thúc bằng `/*` (vd. `role/*`) hay với `NotResource` |
| `kms-star` | Không dùng `kms:*` |
| `principal-specific` | Trust policy: `Principal.AWS` là ARN account/role/user cụ thể hoặc số account 12 chữ số, không `*`, không wildcard |
| `external-id` | Trust policy cho `Principal.AWS`: có `Condition.StringEquals."sts:ExternalId"` khác rỗng (khoá so không phân biệt hoa thường; principal `Service` không cần) |

LocalStack không thực thi IAM, nên quyền được chấm bằng `fdecloud.allowed(policies, action, resource, boundary=None)`.
Đây là bộ đánh giá tập con:
- cần một Allow khớp; Deny khớp ở bất kỳ policy nào cũng thắng;
- có permission boundary thì boundary cũng phải cho phép (lấy giao);
- Action không phân biệt hoa thường, Resource có; wildcard `*` và `?`;
- hỗ trợ `NotAction`, `NotResource`; statement có `Condition` hay biến policy `${...}` thì báo lỗi (không đoán).

## Luật secret (`fdecloud.secret_problems`)

Quét `.tf`, `.tofu`, `.hcl`, `.tfvars`, `.tfvars.example`, `.json`, `.sh`, `.md`, `.yaml`, `.yml`, bỏ `.git`,
`.terraform` và symlink. Mỗi lỗi dạng `tệp:dòng: [loại] gợi ý`, **không bao giờ in giá trị secret**.

| Loại | Bắt |
| --- | --- |
| `aws-access-key`, `aws-session-key` | `AKIA…`, `ASIA…` (20 ký tự) |
| `aws-secret-key` | `aws_secret_access_key` gán chuỗi 40 ký tự |
| `private-key-block` | `-----BEGIN … PRIVATE KEY-----`, kể cả `-----BEGIN PGP PRIVATE KEY BLOCK-----` |
| `gcp-private-key` | `"private_key": "…"` của key JSON service account |
| `client-secret` | `client_secret` gán giá trị thật, kể cả `ARM_CLIENT_SECRET=…` (≥16 ký tự; `var.…`, `local.…`, `${…}` không tính) |
| `secret-key` | `secret_key` gán giá trị thật (cùng luật như trên) |
| `secret-argv` | Script `.sh` truyền `-var "<tên chứa secret_key/private_key/access_key/password/passwd/token/secret>=…"`: secret trên dòng lệnh lộ trong `ps`; dùng `TF_VAR_<tên>` (`key_name`, `kms_key_id` không tính) |
| `secret-file` | Có tệp `.env`, `.env.*` (trừ `.env.example`), `*.pem`, `*.key` hay `credentials` |
| `unsensitive-output` | `output` có tên hoặc thuộc tính cuối của `value` chứa password/secret/private_key/token/access_key mà thiếu `sensitive = true`; output có thuộc tính cuối `arn`, `id`, `name` hay tên kết thúc `_arn`, `_id`, `_name` không tính |
| `tfstate` | Có tệp tên chứa `.tfstate` |
| `gitignore` | `.gitignore` thiếu hoặc không chặn `terraform.tfstate`, `terraform.tfstate.backup`, `prod.tfvars` (vd. `*.tfstate*` và `*.tfvars`; `!*.tfvars.example` được) |

Ví dụ trong tài liệu: giá trị có chữ `EXAMPLE` (quy ước của AWS, vd. `AKIAIOSFODNN7EXAMPLE`) không bị tính. Tham chiếu
`var.`/`local.`… và tham chiếu thuộc tính tài nguyên `<loại>.<tên>.<thuộc tính>` (vd.
`client_secret = azuread_application_password.app.value`) cũng không tính.

## Bảng chi phí (`fdecloud.cost_problems`)

Mỗi Cloud lab có `COST.md`:
- dòng `Ngày lấy giá: YYYY-MM-DD` và dòng `Nguồn:` kèm URL trang giá;
- bảng `| Tài nguyên | Đơn giá | Thời gian | Thành tiền |` có ≥3 dòng tài nguyên và dòng `Tổng`;
- `Tổng` bằng tổng cột `Thành tiền` và ≤ trần của lab;
- mục `## Dọn dẹp` có `tofu destroy` và `leftovers`.

Số đọc theo USD, dấu thập phân `.` hoặc `,` (không dùng dấu phân cách hàng nghìn). Mẫu:
`tests/fixtures/fdecloud/COST.md`.

## Biến của test live

Chỉ đọc mục này nếu bạn tự chọn chạy cloud thật, có phí.

Đặt trong `setup/.env` (không commit) hoặc môi trường. Test live chỉ chạy khi có **đủ ba điều kiện**:

1. `FDE_CLOUD_LIVE=1`;
2. biến profile/project của lab:
   - AWS: `FDE_AWS_VENDOR_PROFILE`, `FDE_AWS_REGION` (C1 thêm `FDE_AWS_CUSTOMER_PROFILE`);
   - GCP: `FDE_GCP_PROJECT` và một trong `FDE_GCP_IMPERSONATE_SA` (nên dùng) hay `FDE_GCP_CREDENTIALS_FILE`;
   - Azure: `FDE_AZURE_SUBSCRIPTION`;
3. `FDE_CLOUD_BUDGET_USD` là số dương ≤ trần của lab.

Thiếu một điều kiện thì test skip, nêu tên biến còn thiếu và trỏ về mục dưới. Profile AWS tên `default` (vendor hay
customer) cũng bị từ chối: profile đó thường mang credential dài hạn hay credential chung của máy, còn lab cần profile
SSO riêng để chi phí và quyền chỉ rơi vào tài khoản lab. `FDE_CLOUD_ALERT_EMAIL` là email nhận cảnh báo budget.

`fdecloud.require_cloud` dựng env của tiến trình con từ đầu: `PATH`, `HOME`, `LANG` và đúng profile/project đã khai.
Mọi biến `AWS_*`, `GOOGLE_*`, `ARM_*`, `AZURE_*` sẵn có trong môi trường bị bỏ, nên credential nằm trong **biến môi
trường** (vd. `AWS_ACCESS_KEY_ID`) không lọt vào. `HOME` vẫn là home thật, vì công cụ cloud cần đọc cấu hình đăng nhập ở
đó. Mỗi cloud cụ thể:
- AWS: env có `AWS_PROFILE=<profile đã khai>`, region, `AWS_EC2_METADATA_DISABLED=true`. SDK chỉ đọc đúng profile
  đó trong `~/.aws/config` và `~/.aws/credentials`, không rơi về profile `default`. Dùng profile SSO (IAM Identity
  Center), không dùng access key dài hạn.
- GCP, cách nên dùng: `FDE_GCP_IMPERSONATE_SA=<email SA của lab>`. Env có `GOOGLE_IMPERSONATE_SERVICE_ACCOUNT` (OpenTofu)
  và `CLOUDSDK_AUTH_IMPERSONATE_SERVICE_ACCOUNT` (`gcloud`): cả hai mượn SA đó bằng đăng nhập của chính bạn
  (`gcloud auth login`, `gcloud auth application-default login`), không có key JSON. Tài khoản của bạn cần
  `roles/iam.serviceAccountTokenCreator` trên SA đó.
- GCP, cách thay thế: `FDE_GCP_CREDENTIALS_FILE`. Env có `GOOGLE_APPLICATION_CREDENTIALS=<tệp>` (ADC cho OpenTofu). Chỉ khi
  tệp là key service account (`"type": "service_account"`) env mới có `CLOUDSDK_AUTH_CREDENTIAL_FILE_OVERRIDE` cho `gcloud`:
  tài liệu của gcloud mô tả thuộc tính đó cho key service account, chưa kiểm với tệp ADC người dùng (`authorized_user`); với
  tệp đó, `gcloud` dùng phiên `gcloud auth login` của bạn.
- Azure: fdecloud chỉ đặt `ARM_SUBSCRIPTION_ID`. Danh tính lấy từ phiên `az login` lưu trong `~/.azure` (provider
  `azurerm` mặc định dùng Azure CLI). Đăng nhập đúng tenant của lab trước khi chạy; fdecloud không kiểm phiên đó là ai.

## Chi phí và dọn dẹp

Mỗi lần chạy live có `run_id` riêng. Mọi tài nguyên mang tag/label `fde-run=<run_id>` và `fde-expires=<YYYY-MM-DD>`
(ngày mai). Thứ tự của một lab:
1. dựng budget trước tiên, trong **account nơi chi tiêu xảy ra** (C1: account customer; C3: account của lab GPU), rồi kiểm:
   `uv run python -m fdecloud budget aws --profile <profile> --cap <trần>` (exit 1 khi chưa có budget COST ≤ trần). Test live
   AWS gọi `fdecloud.require_budget` và skip khi chưa có;
2. apply;
3. `tofu destroy` trong `finally`;
4. `leftovers` phải rỗng.

**Budget chỉ cảnh báo.** Budget của AWS và GCP không gắn action chỉ gửi email (hay thông báo) khi vượt ngưỡng; số chi tiêu
trễ nhiều giờ, có khi tới một ngày; không dừng, không xoá tài nguyên nào. Budget là lưới cuối, không phải phanh. Chặn cứng
duy nhất là teardown (`tofu destroy`, rồi `leftovers` rỗng) và các lớp tự tắt trên chính máy (C3).

`FDE_CLOUD_LIVE=1` chỉ được nhận từ môi trường của shell: `setup/.env` có dòng `FDE_CLOUD_LIVE=` đang bật thì `require_cloud`
skip, vì cờ có phí phải bật cho từng lần chạy, không nằm sẵn trong tệp.

```bash
uv run python -m fdecloud leftovers aws --run-id <run_id>
uv run python -m fdecloud sweep aws --run-id <run_id>
uv run python -m fdecloud sweep aws --run-id <run_id> --yes
```

- **`leftovers`** (exit 1 khi còn sót) quét mọi region đang bật (kể cả khi bạn apply nhầm region), ở account vendor và
  (khi đặt `FDE_AWS_CUSTOMER_PROFILE`) customer. `--region R` thu hẹp về một region. Region không quét được (thiếu quyền,
  quá giờ) được báo như một mục còn sót, không coi là sạch. Mỗi region quét theo hai cách:
  - mọi tài nguyên **tính phí** (EC2 instance, spot instance request, EBS volume, EBS snapshot của account, Elastic
    IP, NAT gateway, VPC endpoint, load balancer ELBv2) không mang `fde-run` hoặc mang đúng `run_id`;
  - mọi tài nguyên khác mang `fde-run` khớp (Resource Groups Tagging API).
- **`sweep`** bắt buộc `--run-id` (không wildcard). Nó chỉ xoá tài nguyên tính phí mang **đúng** `fde-run=<run_id>`,
  ở cả hai account và mọi region đang bật (hay chỉ `--region R`), theo thứ tự spot request (huỷ trước để spot không dựng lại instance), instance, load balancer, NAT,
  endpoint, EIP, volume, snapshot. Tài nguyên khác cùng tag được báo "xoá tay". Thiếu `--yes` thì chỉ liệt kê.
- **`leftovers gcp`** (`--project`, mặc định `FDE_GCP_PROJECT`) dùng `gcloud asset search-all-resources` (cần bật API
  `cloudasset.googleapis.com` và quyền `cloudasset.assets.searchAllResources`): mọi VM, disk, snapshot, image, machine image,
  IP tĩnh (vùng và toàn cầu), Cloud Router, forwarding rule (vùng và toàn cầu) và bucket không mang label `fde-run` hay mang
  đúng `run_id`, cộng mọi tài nguyên khác mang label khớp (trừ notification channel của budget). `gcloud` chạy với env bỏ
  `AWS_*`, `GOOGLE_*`, `ARM_*`, `AZURE_*` và danh tính của lab (mục "Biến của test live"). Cloud Asset Inventory trễ vài
  phút: `live_stack` chạy lại `leftovers gcp` tới khi rỗng hay hết 600 s.
- `leftovers aws` quét thêm Classic ELB. Budget mang tag `fde-run` **không** tính là sót: budget được gỡ có chủ đích sau
  cùng.
- `sweep` chỉ có cho `aws`. Trên GCP, dọn bằng `tofu destroy` rồi xoá tay theo danh sách của `leftovers gcp`. Azure chưa có
  `leftovers` (C2 mặc định GCP).

Test live apply bằng `fdecloud.live_stack(src, cloud, variables=...)`: chép cấu hình vào thư mục tạm, `init` bằng provider
trong mirror offline, đặt `TF_VAR_tags` (hai tag ở trên), `TF_VAR_run_id` và biến của bài. `tofu` chạy trong process group
riêng: Ctrl-C, SIGTERM hay SIGHUP gửi SIGINT cho nó, chờ nó tự thoát (nhả state lock, ghi state), rồi khối `finally` vẫn chạy:
1. `destroy` (lỗi hay quá giờ đều được bắt, không che lỗi gốc của test);
2. destroy lỗi thì **giữ** thư mục tạm chứa state và in đường dẫn `destroy.sh` để chạy lại; thành công thì xoá;
3. `leftovers` của `run_id` (GCP: chờ Cloud Asset Inventory);
4. destroy lỗi hay còn sót: test fail kèm lệnh `leftovers`/`sweep`; nếu test đã lỗi trước đó thì in ra stderr.

Trần mỗi lần chạy, cách dựng budget và chi phí ước tính nằm trong README và `COST.md` của từng lab.
