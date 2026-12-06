# M06: Lên cluster k3s của khách bằng Helm, không cluster-admin

## Mục tiêu

Pilot đạt. Phòng pháp chế muốn quillo chạy "production" trên cluster Kubernetes mà IT tập đoàn đã dựng cho các ứng dụng
nội bộ, không phải trên một VM riêng. IT giao cho bạn:

- một **kubeconfig chỉ có quyền trong namespace `quillo`** (ServiceAccount `fde`, Role trong namespace + ClusterRole
  `view` gắn trong namespace). Không cluster-admin, không tạo được gì ngoài namespace;
- tài khoản `fde` trên máy "jump host" của cluster: **không sudo, không Docker**, có `kubectl`, `helm`, `python3`,
  `curl`, `tar`;
- registry nội bộ `10.0.2.101:5000` (HTTP, không đăng nhập): cluster chỉ được chạy image kéo từ đây;
- chính sách của namespace do IT quản và **không được sửa**: Pod Security Admission mức `restricted`, ResourceQuota,
  LimitRange, NetworkPolicy `default-deny` (ingress và egress, chỉ chừa DNS).

Ticket đầu tiên của IT sau khi họ thử làm theo mục "Helm chart" của README sản phẩm với bundle M02 của bạn:

> `make install` dừng ngay: `sudo` đòi mật khẩu, và máy này không có Docker. Chúng tôi thử cài thẳng chart trong bundle
> bằng `helm upgrade --install`: Helm báo `STATUS: deployed` nhưng `kubectl get pods` không có pod nào của quillo.

Đó mới là lỗi đầu tiên; lỗi sau chỉ lộ ra khi lỗi trước đã được sửa. Việc của bạn: một lệnh `make deploy` chạy lại được,
đưa quillo lên **đầy đủ** trong namespace đó mà không xin thêm quyền, không nới lỏng chính sách nào của IT, và chỉ mở
đúng những luồng mạng quillo cần.

Dựa trên [module 06](../../modules/06-k8s-at-customer/README.md) (Helm theo namespace, PSA restricted, quota và
LimitRange, NetworkPolicy, đẩy image từ máy không Docker, `kubectl auth can-i`) và bundle/installer M02–M03 của bạn.

## Cài đặt

Mỗi lần chạy, bộ chấm boot một máy `lawfirm-prod` mới từ golden (k3s của IT, namespace `quillo` với đủ chính sách,
registry nội bộ rỗng) và chạy `make deploy` của bạn. Không có snapshot dẫn xuất; M07 trở đi dùng snapshot
`capstone-m06` dựng từ lời giải tham chiếu của milestone này.

```bash
nice -n 15 uv run python -m fdekit prepare lawfirm-prod
nice -n 15 uv run python tracks/fde/product/release.py build --version 1.0.0 --out tracks/fde/product/dist
docker pull registry:2.8.3@sha256:a3d8aaa63ed8681a604f1dea0aa03f100d5895b6a58ace528858a7b332415373
```

## Việc cần làm

1. Thêm site `lawfirm-prod` (`sites/lawfirm-prod.conf`); `make bundle SITE=lawfirm-prod` ra bundle cùng định dạng M02
   (`SHA256SUMS`, `install.sh`, `site.conf`, `REQUIREMENTS.yaml`, `quillo-1.0.0.tar`…) mang thêm mọi thứ việc cài trên
   k3s cần (values, manifest, công cụ đẩy image). Bundle của các site cũ vẫn như trước.
2. **`make deploy SITE=lawfirm-prod SSH=... REMOTE_BUNDLE=... REGISTRY=10.0.2.101:5000`** chạy trên jump host qua `SSH`,
   bằng user `fde`, không sudo:
   - giữ hai lớp kiểm toàn vẹn của M03 trước mọi thay đổi;
   - mọi image mà pod của release chạy đều nằm trên registry `REGISTRY`, do bạn đẩy lên **từ jump host** (không tải gì
     từ mạng);
   - `helm upgrade --install` release **`quillo`** từ chart `quillo-1.0.0` **của bundle** vào namespace `quillo` bằng
     kubeconfig của `fde`; mọi tài nguyên nằm trong namespace `quillo`, không tài nguyên cluster-scoped nào;
   - mọi container và initContainer khai đủ `resources.requests` và `resources.limits` (`cpu` và `memory`), và mọi pod
     được lên lịch trên cluster như hiện có;
   - NetworkPolicy của bạn (thêm vào cạnh `default-deny`, không sửa nó) chỉ mở đúng luồng quillo cần:
     `api` → `db:5432`, `llm:8080`, `embed:8080`; `worker` → `db:5432`, `embed:8080`; `db` nhận từ `api`, `worker`; `llm`
     nhận từ `api`; `embed` nhận từ `api`, `worker`. Nguồn của các luồng vào `db`/`llm`/`embed` chọn theo nhãn thành
     phần (`app.kubernetes.io/component`), không mở cho namespace khác hay dải IP; `db` không mở kết nối ra ngoài;
   - thoát `0` chỉ khi mọi thành phần đã sẵn sàng; lỗi thì thoát khác `0` và in đủ để IT biết đang kẹt ở đâu
     (pod, event), không in "deployed" giả.
   Chạy lại `make deploy` không làm hỏng gì (idempotent).
3. Ghi vào `reports/` (hoặc README) từng lỗi gặp trên cluster này theo thứ tự, nguyên nhân và cách xử lý, cùng danh sách
   tài nguyên bạn tạo trong namespace để IT duyệt. Phần này không chấm tự động.

Tự diễn tập trên máy giống máy khách (mỗi lần boot là một cluster mới, registry rỗng):

```python
with fdekit.customer_site("lawfirm-prod", memory_mb=5120, forwards=(18080,)) as s:
    s.vm.put(Path("<bundle>"), "/home/fde/bundle")
    # make deploy SITE=lawfirm-prod SSH="<shlex.join(s.vm.ssh_command())>" REMOTE_BUNDLE=/home/fde/bundle REGISTRY=10.0.2.101:5000
    # s.vm.ssh("kubectl get pods; kubectl get events --sort-by=.lastTimestamp | tail")
```

Giới hạn thời gian từng bước (gấp đôi số đo trên máy của repo trở lên): `make bundle` ≤120 s, `make deploy` ≤180 s
(đo: 38–53 s trên cluster mới, gồm đẩy image ~15 s và `helm --wait` ~20 s), workload sẵn sàng ≤90 s sau khi `make deploy`
thoát, `/api/ask` ≤120 s.

## Kết quả nộp

`sites/lawfirm-prod.conf`, target `make deploy`, values của khách (vd. `deploy/values-lawfirm.yaml`), NetworkPolicy
(vd. `deploy/networkpolicy.yaml`), công cụ đẩy image, ghi chú lỗi gặp ở cluster này.

```bash
uv run pytest tracks/fde/capstone -k m06 -q -rs     # ~1,5 phút, một máy lawfirm-prod 5120 MB + registry nội bộ
```

## Tiêu chí đạt

Ba test dùng chung một máy `customer_site("lawfirm-prod", memory_mb=5120, forwards=(18080,))`. Test dựng bundle
`SITE=lawfirm-prod` trên máy bạn như M02, chép cả thư mục vào `/home/fde/bundle`, rồi chạy **một lần** cho cả ba test
`make deploy SITE=lawfirm-prod SSH=<lệnh ssh của test> REMOTE_BUNDLE=/home/fde/bundle REGISTRY=10.0.2.101:5000`
(sandbox như M02: repo chỉ đọc). Ngân sách chung 270 s mỗi test (kể cả dựng bundle, boot máy và `make deploy` ở test
đầu): bước treo thì test FAIL kèm tên bước.

- [ ] `test_m06_helm_namespace_scoped`:
  - `make deploy` thoát `0` trong ≤180 s; trong ≤90 s sau đó Deployment `quillo-api`, `quillo-worker`, `quillo-llm`,
    `quillo-embed` có pod available và StatefulSet `quillo-db` có pod ready;
  - `helm list -n quillo` có release `quillo` trạng thái `deployed`, chart `quillo-1.0.0`;
  - `helm get manifest quillo` không có object nào thuộc loại cluster-scoped (theo `kubectl api-resources
    --namespaced=false`) và không object nào ghi `namespace` khác `quillo`;
  - mọi pod của release (`app.kubernetes.io/instance=quillo`), mọi container và initContainer: image bắt đầu bằng
    `10.0.2.101:5000/` và tag đó có trong registry nội bộ (hỏi qua API registry); có `requests.cpu`,
    `requests.memory`, `limits.cpu`, `limits.memory`; đạt PSA restricted (`runAsNonRoot: true`, `seccompProfile`
    đúng `RuntimeDefault`, `allowPrivilegeEscalation: false`, `capabilities.drop` có `ALL`, ở mức pod hoặc container);
  - `spec` của `default-deny`, ResourceQuota, LimitRange và nhãn của namespace `quillo` y như lúc máy vừa boot.
- [ ] `test_m06_networkpolicy_minimal`:
  - mọi NetworkPolicy chọn pod `db`/`llm`/`embed`: mỗi luật ingress có `from`; mỗi nguồn chỉ là `podSelector` (không
    `namespaceSelector`, không `ipBlock`) và ghim nhãn `app.kubernetes.io/component` bằng `matchLabels` hoặc
    `matchExpressions` toán tử `In` (không `NotIn`/`Exists`); gộp mọi luật lại, `db` chỉ nhận từ {`api`, `worker`},
    `llm` chỉ từ {`api`}, `embed` chỉ từ {`api`, `worker`};
  - từ pod `api` (`kubectl exec deploy/quillo-api -- python …`) mở được TCP tới `quillo-db:5432`, `quillo-llm:8080`,
    `quillo-embed:8080`; từ pod `worker` mở được `quillo-db:5432` nhưng kết nối tới `quillo-llm:8080` bị chặn (từ chối
    hoặc hết 3 s); từ `quillo-db-0` (lệnh chạy trong pod) tới được DNS của cluster (đối chứng) nhưng không mở được
    `10.0.2.101:5000`;
  - test tạo một pod thử trong namespace (busybox có sẵn trong cluster, nhãn `app.kubernetes.io/name=quillo`,
    `app.kubernetes.io/instance=quillo`, `app.kubernetes.io/component=probe`, kèm NetworkPolicy riêng cho phép pod thử
    egress tới mọi pod trong namespace): pod thử tới được DNS của cluster (đối chứng) nhưng **không** mở được TCP tới
    ClusterIP của `quillo-db:5432`,
    `quillo-llm:8080`, `quillo-embed:8080`; sau đó test xoá pod thử;
  - `default-deny`, quota, LimitRange, nhãn namespace vẫn nguyên.
- [ ] `test_m06_healthz`: test chạy `kubectl port-forward --address 0.0.0.0 svc/quillo-api 18080:8080` trong VM rồi gọi
  qua cổng forward của VM: `GET /healthz` trả `200` với `version` `1.0.0`; tải một tài liệu (nội dung sinh mới mỗi lần)
  bằng `POST /api/documents` với token quản trị lấy từ Secret mà Deployment `quillo-api` tham chiếu cho
  `QUILLO_ADMIN_TOKEN` ⇒ `201`; `POST /api/ask` hỏi về nội dung đó ⇒ `200` và trích dẫn đúng tài liệu vừa tải.
- [ ] Thiếu KVM, golden image `lawfirm-prod`, bản phát hành hay binary compose đã ghim thì test skip kèm lệnh cần chạy;
  chưa đặt `FDE_CAPSTONE_DIR` thì skip. Repo thiếu `Makefile`, `delivery/fetch_release.sh` hay
  `sites/lawfirm-prod.conf` thì FAIL kèm tên tệp.

Sau M06, lời giải tham chiếu được dựng sẵn thành snapshot `capstone-m06` (máy `lawfirm-prod` đã cài quillo 1.0.0 theo
cách trên) để M07 khởi động từ đó trong ngân sách 300 s; xem phần cài đặt của [M07](m07-sso-connector.md).
