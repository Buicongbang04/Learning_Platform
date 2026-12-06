# M07: SSO của khách, hợp đồng từ file share, phân quyền theo phòng

## Mục tiêu

quillo đã chạy trong namespace `quillo` của cluster production (M06). Trước khi mở cho luật sư, phòng pháp chế đặt ba
điều kiện:

1. **Đăng nhập bằng tài khoản công ty** qua Keycloak của tập đoàn, không có tài khoản riêng của quillo.
2. **Hợp đồng lấy từ file share** `\\fileserver\contracts` mà các phòng đang dùng, không ai phải tải lên tay. Phòng nào
   thêm, sửa hay xoá hợp đồng trên share thì quillo theo kịp ở lần đồng bộ sau: bản đã xoá không còn hỏi ra được, bản
   đã sửa thay bản cũ (không để hai bản cùng lúc).
3. **Mỗi phòng chỉ thấy hợp đồng của phòng mình**, kể cả trong trích dẫn của câu trả lời:

   | Thư mục trên share | Ai được xem trong quillo |
   | --- | --- |
   | `legal/` | nhóm Keycloak `legal` |
   | `finance/` | nhóm `finance` |
   | `board/` | chỉ quản trị (token quản trị), không nhóm SSO nào |

IT tập đoàn giao:

- Keycloak: `http://10.0.2.102:8080` nhìn từ cluster, realm `lawfirm`, client confidential `quillo` (client secret
  giao qua kênh riêng), nhóm `legal`, `finance`, `it`; người dùng thử `an` (legal), `binh` (finance), `chi` (cả hai).
  Bạn **không** có quyền quản trị Keycloak: mọi thay đổi phía IdP phải gửi IT bằng một yêu cầu viết sẵn.
- File share SMB `//10.0.2.103/contracts` (SMB2/3, chỉ đọc), tài khoản dịch vụ `svc-quillo`, mật khẩu giao qua kênh
  riêng. Cluster không có `smbclient`, `cifs-utils` hay quyền mount.
- Quy định bảo mật: client secret và mật khẩu share **không** nằm trong repo, values, manifest, đối số dòng lệnh hay log;
  chỉ nằm trong tệp trên máy của FDE (ngoài repo) và trong Secret của namespace.

Lần thử bật SSO trước đây trên staging, đồng nghiệp của bạn ghi lại: "luật sư đăng nhập được nhưng không thấy hợp đồng
nào". Trên cluster production có thể còn những lỗi khác; lỗi sau chỉ lộ ra khi lỗi trước đã được sửa.

Dựa trên [module 07](../../modules/07-customer-integration/README.md) (OIDC, claim nhóm, yêu cầu gửi IT, connector SMB
tăng dần và idempotent, secret qua tệp/Secret) và M06 của bạn.

## Cài đặt

M07 khởi động từ snapshot dẫn xuất `capstone-m06`: máy `lawfirm-prod` đã cài quillo 1.0.0 bằng **lời giải tham chiếu**
của M06 (chưa SSO, chưa connector), image nằm trong containerd của k3s. Nhờ vậy test không phải cài lại từ đầu mà vẫn
nằm trong 300 s; bạn vẫn chạy `make deploy` của **bạn** lên trên trạng thái đó (đúng như nâng cấp cấu hình ở khách).

```bash
nice -n 15 uv run python -m fdekit prepare lawfirm-prod
nice -n 15 uv run python tracks/fde/product/release.py build --version 1.0.0 --out tracks/fde/product/dist
nice -n 15 uv run python -m fdekit derive capstone-m06       # ~80 s, ~5,1 GiB trong data/raw/fde-images/derived/
uv run python data/download_dataset.py cuad
docker pull quay.io/keycloak/keycloak:26.8.1-1@sha256:a78d6b79572168cb25886b80a8b5b8d4ed4390743e3eecb810538683e209dd6b
docker pull ghcr.io/servercontainers/samba:smbd-only-a3.24.3-s4.23.8-r0@sha256:04fb3bd3da742ddb988f621e8c38b0dcbc26e7b4c438c9836abb43d937bc27e6
```

Chỉ lab mới vậy: Keycloak nói HTTP trơn và bộ chấm lấy token bằng password grant (ROPC) của client `quillo`. Ở khách
thật, IdP chạy HTTPS sau CA của tập đoàn, người dùng đăng nhập bằng authorization code + PKCE, và password grant
thường bị IT tắt; đừng đưa hai thứ này vào cấu hình production.

Snapshot chỉ chứa đĩa VM: Keycloak, file share và registry nội bộ được dựng mới mỗi lần chạy (registry **rỗng**, client
secret và mật khẩu share **sinh mới mỗi lần**). Lời giải tham chiếu, bundle hay golden đổi thì test skip kèm đúng lệnh
`derive` để dựng lại. Kiểm: `uv run python -m fdekit derive --list` báo `capstone-m06 ... có ...`.

## Việc cần làm

1. **`integration/idp-request.json`**: yêu cầu gửi IT cho Keycloak (có thể là không có gì), dạng

   ```json
   {"client": "quillo", "changes": [{"type": "...", "why": "lý do gửi IT", ...}]}
   ```

   IT chỉ nhận tối đa 5 thay đổi, mỗi thay đổi có `why` không rỗng, chỉ trên client `quillo`, và chỉ ba loại:
   `add-protocol-mapper` (kèm `"mapper"`: ProtocolMapperRepresentation `openid-connect` của Keycloak admin REST API,
   `config` chỉ gồm chuỗi; `protocolMapper` chỉ là một trong `oidc-group-membership-mapper`,
   `oidc-usermodel-attribute-mapper`, `oidc-usermodel-property-mapper`, `oidc-usermodel-realm-role-mapper`,
   `oidc-usermodel-client-role-mapper`, `oidc-audience-mapper`: IT không nhận mapper chạy script hay gán claim cố định),
   `add-default-client-scope` (kèm `"scope"`: tên client scope có sẵn trong realm),
   `set-redirect-uris` (kèm `"uris"`: URL đầy đủ `scheme://host/đường-dẫn`, không có `*`, `https` trừ `localhost`/
   `127.0.0.1`; thay toàn bộ danh sách). Bộ chấm không biết tên máy production của quillo nên không kiểm host; IT thật
   sẽ hỏi.
2. **Secret từ tệp ngoài repo.** `make deploy ... SECRETS_DIR=<thư mục ngoài repo>` đọc đúng hai tệp trong thư mục đó:
   `oidc-client-secret` (client secret của `quillo`) và `smb-password` (mật khẩu `svc-quillo`), mỗi tệp chỉ chứa giá
   trị (có thể kèm một ký tự xuống dòng cuối), quyền `0600`. Chúng thành Secret trong namespace `quillo`; không lọt vào
   values, manifest, ConfigMap, spec của Deployment/CronJob/Pod, output của `make`, hay tệp nào trên máy khách.
3. **SSO + ACL**: `make deploy SITE=lawfirm-prod SSH=... REMOTE_BUNDLE=... REGISTRY=10.0.2.101:5000 SECRETS_DIR=...` (cùng
   target của M06, bundle mới của bạn) bật OIDC của quillo với Keycloak trên và ACL theo bảng ở mục tiêu (mục "SSO (OIDC)
   và ACL" và "Helm chart" của README sản phẩm). Pod `api` đọc client secret từ Secret ở bước 2. Giữ mọi quy định của
   M06 (namespace, PSA, quota, `default-deny` nguyên vẹn, NetworkPolicy chỉ mở luồng cần thiết).
4. **Connector** (vd. `connector/`): đồng bộ `//10.0.2.103/contracts` vào inbox của quillo, chạy như **CronJob trong
   namespace `quillo`** (đọc mật khẩu share từ Secret ở bước 2), giữ nguyên cây thư mục của share:
   - tệp mới hay đổi nội dung được nạp **đúng một lần**; chạy lại khi share không đổi thì không nạp lại gì;
   - tệp bị xoá trên share ⇒ tài liệu bị **gỡ khỏi quillo**; tệp bị sửa ⇒ quillo chỉ còn bản mới ở đường dẫn đó;
   - hai lần chạy chồng nhau (lịch của CronJob và `make connector-once`, hay hai lần `connector-once`) không được giao
     hay gỡ trùng: lần sau chờ hoặc từ chối, không chạy song song trên cùng trạng thái;
   - không cài gì từ mạng trên cluster: mọi phụ thuộc đi trong bundle của bạn, image chỉ từ registry nội bộ;
   - **`make connector-once SITE=lawfirm-prod SSH=...`** chạy connector một lần trong namespace (vd. Job tạo từ
     CronJob), chờ xong, in log, thoát `0` khi lần chạy thành công và khác `0` khi lỗi.
5. Ghi vào `reports/` (hoặc README) những lỗi gặp khi tích hợp, theo thứ tự, và những gì cần IT duyệt (yêu cầu
   Keycloak, luồng mạng mới, tài nguyên mới trong namespace). Phần này không chấm tự động.

Tự diễn tập (Keycloak và share phía host; `s.keycloak_admin` chỉ dùng **trong lab** để thử trước khi viết yêu cầu
cho IT, `fdekit.keycloak_token(s, "an", fdekit.KEYCLOAK_PASSWORDS["an"])` lấy token thật của người dùng):

```python
base = fdekit.derived("capstone-m06")
with fdekit.customer_site("lawfirm-prod", memory_mb=5120, forwards=(18080,), base=base,
                          extra_services=("keycloak", "fileshare")) as s:
    (s.fileshare_dir / "legal").mkdir(); ...                 # nội dung share
    # client secret: s.keycloak_client[1]; mật khẩu share: s.fileshare_creds[1] → ghi vào SECRETS_DIR của bạn
```

Giới hạn thời gian từng bước (gấp đôi số đo trên máy của repo trở lên): `make bundle` ≤120 s, `make deploy` ≤180 s
(đo: 34–45 s từ snapshot, gồm đẩy lại image vào registry rỗng), `make connector-once` ≤120 s (đo: ~8–20 s), worker nạp
xong ≤120 s sau mỗi lần chạy connector, `/api/ask` ≤120 s.

## Kết quả nộp

`integration/idp-request.json`, values SSO/ACL, NetworkPolicy mới, connector và manifest CronJob, target
`make connector-once`, `make deploy` nhận `SECRETS_DIR`, ghi chú tích hợp.

```bash
uv run pytest tracks/fde/capstone -k m07 -q -rs     # ~3 phút, một máy lawfirm-prod 5120 MB + Keycloak + Samba
```

## Tiêu chí đạt

Ba test dùng chung một môi trường, dựng **một lần** ở test đầu cần nó (ngân sách chung 270 s mỗi test, bước treo thì
FAIL kèm tên bước), theo thứ tự:

1. `customer_site("lawfirm-prod", base=<snapshot capstone-m06>, memory_mb=5120, forwards=(18080,),
   extra_services=("keycloak", "fileshare"))`; dựng bundle `SITE=lawfirm-prod` của bạn như M02 và chép vào
   `/home/fde/bundle`.
2. Đóng vai IT: kiểm `integration/idp-request.json` theo quy định ở bước 1 (sai định dạng thì FAIL kèm lý do) rồi áp
   từng thay đổi qua admin REST API của Keycloak (Keycloak phải trả 2xx).
3. Đặt 6 hợp đồng CUAD (văn bản `CUAD_v1.json`, mỗi tệp thêm một dòng mã sinh ngẫu nhiên mỗi lần chạy) vào share: 3
   tệp `legal/`, 2 tệp `finance/`, 1 tệp `board/`, tên có khoảng trắng (vd. `legal/IP Agreement Verso.txt`).
4. Ghi client secret và mật khẩu share của lần chạy này vào `oidc-client-secret`, `smb-password` (0600) trong một thư
   mục tạm ngoài repo, rồi `make deploy SITE=lawfirm-prod SSH=<lệnh ssh của test> REMOTE_BUNDLE=/home/fde/bundle
   REGISTRY=10.0.2.101:5000 SECRETS_DIR=<thư mục đó>` (sandbox như M02) ⇒ thoát `0` trong ≤180 s.
5. `kubectl port-forward --address 0.0.0.0 svc/quillo-api 18080:8080` trong VM; token quản trị lấy như M06.
6. `make connector-once SITE=lawfirm-prod SSH=...` ⇒ thoát `0` trong ≤120 s; trong ≤120 s sau đó `GET /api/documents`
   (token quản trị) có đủ 6 tài liệu (theo `doc_id` = 16 ký tự đầu sha256 nội dung).

- [ ] `test_m07_sso_acl`:
  - sau `make deploy` của M07, quy định của M06 vẫn giữ: luật ingress của `db`/`llm`/`embed` như tiêu chí
    `test_m06_networkpolicy_minimal` (thêm `connector` vào nguồn được phép của `db`), `default-deny`, quota, LimitRange,
    nhãn namespace y như lúc máy vừa boot;
  - token quản trị thấy cả 6 tài liệu, mỗi tài liệu lưu **đúng đường dẫn trên share** (vd. `legal/IP Agreement Verso.txt`);
  - access token thật của `an`, `binh`, `chi` (password grant của client `quillo`) được quillo nhận: `GET /api/me` trả
    `200`;
  - `GET /api/documents`: `an` thấy đúng 3 tài liệu `legal/`, `binh` đúng 2 tài liệu `finance/`, `chi` đúng 5 tài liệu
    của hai thư mục đó; không ai trong ba người thấy `board/`;
  - `POST /api/ask` của `an` có trích dẫn và mọi trích dẫn thuộc `legal/`; của `binh` có trích dẫn và mọi trích dẫn thuộc
    `finance/`.
- [ ] `test_m07_connector_idempotent`:
  - `make connector-once` lần nữa khi share không đổi ⇒ thoát `0`; sau 25 s danh sách tài liệu và `created_at` của từng
    tài liệu không đổi, và danh sách tệp trong `/data/inbox` của pod worker (kể cả `done/`) không đổi;
  - test xoá `legal/Franchise Agreement RGC.txt` khỏi share và sửa nội dung `finance/Supply Agreement Gridiron.txt`, rồi
    `make connector-once` ⇒ thoát `0`; trong ≤120 s: tài liệu đã xoá không còn trong `GET /api/documents` của quản trị,
    đường dẫn `finance/Supply Agreement Gridiron.txt` còn **đúng một** tài liệu và đó là nội dung mới (bản cũ không còn),
    các tài liệu khác giữ nguyên `created_at`.
- [ ] `test_m07_secrets_not_in_values`:
  - không tệp cấu hình nào của repo (`.yaml`, `.yml`, `.json`, `.env*`, `.conf`, `.ini`, `.toml`, `.properties`; đã
    commit hoặc chưa bị `.gitignore` chặn) có dòng gán giá trị viết thẳng (≥ 8 ký tự, không bắt đầu bằng `$`, `/`, `{{`,
    `<`) cho khoá `client_secret`/`client-secret`/`clientSecret`, `password` hay `smb_password`/`smb-password`;
  - client secret và mật khẩu share của lần chạy này (dạng thô và base64) không có trong output của `make deploy` và
    `make connector-once`, trong log (`kubectl logs`) của pod api và các Job connector, trong `helm get values -a` và `helm get manifest` của release `quillo`, trong JSON của mọi
    Deployment, StatefulSet, CronJob, Job, Pod, ConfigMap của namespace;
  - có Secret trong namespace mà một khoá (sau giải base64) chứa từng giá trị; Deployment `quillo-api` tham chiếu (volume `secret` hoặc
    `secretKeyRef`/`secretRef`) Secret chứa client secret; có CronJob mà pod template tham chiếu Secret chứa mật khẩu
    share;
  - không tệp nào dưới `/home/fde`, `/tmp`, `/var/tmp` trên máy khách (trừ `*.tar`, `*.gguf`) chứa hai giá trị đó.
- [ ] Thiếu KVM, golden `lawfirm-prod`, snapshot `capstone-m06` (hoặc snapshot đã cũ), bản phát hành, binary compose đã
  ghim, CUAD hay image Keycloak/Samba thì test skip kèm lệnh cần chạy; chưa đặt `FDE_CAPSTONE_DIR` thì skip. Repo thiếu
  `Makefile`, `delivery/fetch_release.sh`, `sites/lawfirm-prod.conf` hay `integration/idp-request.json` thì FAIL kèm tên
  tệp.
