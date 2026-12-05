# Lời giải tham chiếu capstone: M00–M08

`project/` là repo riêng mẫu của người học (không phải repo git lồng: test M00 chép nó vào thư mục tạm rồi
`git init` + `git add -A` khi `SOLUTION=1`). Nó tự chứa: không import `testkit`/`fdekit`, không trỏ vào repo học; mọi
đầu vào từ repo học (bản phát hành, binary compose) đi qua biến `make`.

```bash
SOLUTION=1 nice -n 15 uv run pytest tracks/fde/capstone -q -rs --durations=10
uv run pytest tracks/fde/capstone/solutions/project/tests -q        # test riêng của repo mẫu (preflight)
```

`uv run pytest tracks/fde/capstone` **không** thu thập `solutions/project/tests` (`capstone/conftest.py`); validator
`tests/test_fde_track.py` cũng không quét repo mẫu khi tìm lệnh `docker`/`qemu` trần.

## Cấu trúc repo mẫu

| Tệp | Milestone | Vai trò |
| --- | --- | --- |
| `README.md`, `LICENSE`, `.gitignore`, `Makefile` | M00 | Case study, MIT cho script, chặn khoá/`.env`/tar/CUAD, bốn target |
| `survey/site_survey.sh`, `survey/preflight.py`, `survey/REQUIREMENTS.yaml` | M01 | Survey module 01 + `docker_compose`, `insecure_registries`; preflight + check `compose` |
| `reports/site-survey.md`, `reports/*-lawfirm-staging.json` | M01 | Báo cáo khoảng cách cho IT, kết quả thô đo trên VM 5120 MB |
| `sites/lab.conf`, `sites/lawfirm-staging.conf` | M02–M03 | Registry, bind, cổng theo site |
| `delivery/release.lock`, `fetch_release.sh`, `fetch_compose.sh`, `build_bundle.sh` | M02 | Lấy bản phát hành + compose, kiểm sha, dựng bundle tái lập |
| `delivery/install.sh`, `delivery/verify.sh` | M02–M03 | Installer 9 bước, kiểm tra sau cài |
| `tests/test_preflight.py` | M01 | Test riêng của repo |
| `sites/lawfirm-hardened.conf`, `delivery/podman/install.sh` | M04 | Site Podman rootless (`QUILLO_RUNTIME=podman`), installer 10 bước không sudo |
| `sizing/benchmark.sh`, `sizing/render.sh`, `reports/sizing.md` | M05 | Benchmark llama.cpp từ bundle, ghi frontmatter, báo cáo định cỡ |
| `sites/lawfirm-prod.conf`, `delivery/k3s/install.sh`, `delivery/k3s/push_images.py`, `deploy/values-lawfirm.yaml`, `deploy/networkpolicy.yaml` | M06 | Site k3s (`QUILLO_RUNTIME=k3s`), installer 9 bước bằng kubeconfig namespace, đẩy image không Docker |
| `integration/idp-request.json`, `deploy/values-sso.yaml`, `deploy/networkpolicy-integration.yaml`, `deploy/connector.yaml`, `connector/`, `delivery/k3s/secrets_tar.sh`, `reports/lawfirm-prod.md` | M07 | Yêu cầu Keycloak, SSO + ACL, connector CronJob, Secret từ tệp ngoài repo |
| `support/support_bundle.sh`, target `support-bundle`, `reports/incident-m08.md`, `reports/incident-m08-<sự cố>.md` | M08 | Support bundle chỉ đọc đã che secret, báo cáo sự cố (một bản nộp cho seed 7, một bản tham chiếu cho mỗi sự cố) |

## M00

- `.gitignore` chặn `*.pem *.key id_* .env .env.* (trừ .env.example) quillo.env *.tar *.gguf dist/ .cache/ data/ cuad/`.
- `Makefile`: `SSH` là tiền tố lệnh ssh (rỗng = chạy tại chỗ), `REMOTE_BUNDLE` mặc định `bundle` khi có `SSH`. Các biến
  bản phát hành được `export` cho script con. Không có `$(shell …)`, nên `make -n` không chạy gì.

## M01: lawfirm-staging đo thật (2026-11-04)

Survey trên VM 5120 MB: Ubuntu 22.04, kernel 5.15, glibc 2.35, 2 CPU, `MemTotal` 4913 MB, 27,2 GiB trống, không GPU,
không proxy, sudo có, SELinux n/a, Docker, egress none, `docker_compose` null, `insecure_registries` `[]`.
Preflight: không blocker; warning `egress`, `compose`. Với `mem_mb` 2048 (mặc định của hồ sơ) có blocker `mem`
(2048 < 0,9 × 4096), vì vậy test chấm survey ở 5120 MB, cùng RAM mà M03 cài. Báo cáo thêm hai warning không tự động
(`registry`: HTTP chưa có trong `insecure-registries`; `mem`: chỉ đủ cho llm-small) và bốn việc cần IT.

Bộ chấm M01 chống output viết cứng: số đo lấy trong cùng VM; lần chạy hai cài proxy có mật khẩu ngẫu nhiên và một biến
môi trường bí mật, URL phải bị bỏ `user:pass@` và không chuỗi nào lọt ra. Preflight chấm hai bộ facts (5120 → không
blocker, 2048 → blocker `mem`).

## M02: bundle và installer

`make bundle SITE=… BUNDLE_DIR=…`:

1. `fetch_release.sh` chép tar vào thư mục tạm cạnh `BUNDLE_DIR`, tính sha256 **trên bản chép** (không phải bản gốc),
   so với `QUILLO_RELEASE_SHA256` hoặc `release.lock`, kiểm `manifest.json` đúng version.
2. `fetch_compose.sh` lấy `COMPOSE_BIN` hoặc tải về `.cache/`, kiểm sha ghim trên bản chép.
3. Thêm `REQUIREMENTS.yaml` lấy từ trong tar, `install.sh`, `verify.sh`, `site.conf`; chmod cố định; `SHA256SUMS` sắp
   theo `LC_ALL=C`, ghi ra `.partial` rồi đổi tên.
4. Chỉ khi mọi bước xong mới thay `BUNDLE_DIR` (từ chối ghi đè thư mục không rỗng mà không có `SHA256SUMS`). Sai sha ⇒
   thư mục tạm bị xoá, `BUNDLE_DIR` không đổi.

`install.sh` (bash, root) — đường lỗi đã truy:

| Bước | Thay đổi máy | Lỗi thì |
| --- | --- | --- |
| 1 `sha256sum -c SHA256SUMS`, kiểm danh sách bắt buộc | không | dừng, nêu tên tệp `FAILED`; tệp lạ ngoài danh sách chỉ cảnh báo |
| 2 preflight: lệnh, Docker, CPU/RAM (chừa 10%)/đĩa theo `REQUIREMENTS.yaml` (cộng 3 × bundle khi bản này chưa giải nén; cài lại cùng bản không đòi chỗ cho bundle lần nữa), registry `/v2/`, cổng | không (đo `df` ở thư mục cha đang có) | dừng |
| 3 đọc luồng tar, sha từng tệp theo `manifest.json`, chặn đường dẫn lạ/symlink | không | dừng, nêu `sha256 sai <đường dẫn>` |
| 4 giải nén vào `releases/.<bản>.partial`, kiểm lại cây, `mv -T`; bản đã có thì kiểm lại cây | `/opt/quillo/releases` | xoá `.partial` (trap), dừng |
| 5 compose vào `/opt/quillo/bin/docker-compose` (chỉ khi khác) | `/opt/quillo/bin` | dừng |
| 6 `insecure-registries` (chỉ site có registry): ghi nguyên tử, `.bak-quillo`; restart Docker chỉ khi đổi | `daemon.json`, Docker | restart lỗi ⇒ trả `daemon.json` cũ (hoặc xoá nếu trước đó chưa có), restart lại, dừng |
| 7 `docker load` → `tag` → `push` | image, registry | dừng |
| 8 `/etc/quillo/quillo.env` (0600, sinh một lần), `compose.site.yaml` ngoài cây release, `inbox` uid 10001 | `/etc/quillo`, `/opt/quillo/site`, `/opt/quillo/data` | dừng |
| 9 `compose up -d --wait`, `/healthz` | container | in `ps -a`, dừng; **không** tự gỡ (một bản duy nhất; rollback ở M09) |

Mọi lần dừng ghi `failed <lý do>` vào `/var/log/quillo-install.log`; thoát bất ngờ (lệnh lỗi dưới `set -e`) cũng ghi
`failed mã N` qua trap. Chạy lại cùng bản: mọi bước kiểm lại, không gì đổi, compose không tạo lại container.

## M03: chỗ hỏng do khách (chỉ ghi ở đây)

Installer tập trên `lab-open` chạy êm; trên `lawfirm-staging` có bốn chỗ hỏng thật do hồ sơ khách:

| Triệu chứng | Nguyên nhân | Xử lý trong installer |
| --- | --- | --- |
| `docker: unknown command: docker compose` | Docker gói Ubuntu, không plugin compose, không mạng để cài | Binary compose ghim trong bundle, gọi trực tiếp ở `/opt/quillo/bin` |
| `http: server gave HTTP response to HTTPS client` khi push | Registry HTTP chưa trong `insecure-registries` | Bước 6; cảnh báo vì `live-restore` tắt ⇒ restart dừng mọi container |
| Mọi thứ healthy trong VM, `/healthz` từ ngoài timeout | `compose.yaml` mặc định bind `127.0.0.1` | `QUILLO_BIND=0.0.0.0` từ `site.conf` |
| `worker` lỗi quyền ghi `/data/inbox` | Image chạy uid 10001, thư mục bind thuộc root | `install -d -o 10001 -g 10001` |

`QUILLO_BIND=0.0.0.0` qua HTTP thường nghĩa là token admin (và cookie phiên) đi trên LAN của khách dạng rõ cho tới khi có
reverse proxy TLS phía trước; ghi điều đó vào bàn giao, và sau proxy TLS phải chạy uvicorn với `--proxy-headers
--forwarded-allow-ips=<IP proxy>` để cookie có cờ `Secure` (README sản phẩm, phần bảo mật).

Hai lớp kiểm toàn vẹn: `SHA256SUMS` bắt byte hỏng trong tar (thông báo `quillo-1.0.0.tar`); khi `SHA256SUMS` bị viết
lại, bước 3 (đọc luồng, chưa ghi ra đĩa) bắt tệp sai trong tar (thông báo `models/qwen2.5-0.5b-instruct-q4_k_m.gguf`).
Cả hai lần máy không có image, container, `daemon.json` hay restart Docker. Cả hai lớp vẫn nằm trong bundle; xác thực
nguồn gốc cần sha của `SHA256SUMS` gửi qua kênh riêng (`build_bundle.sh` in ra) hoặc ký.

## Thời gian đo (2026-11-04, laptop 16 core, NVMe, máy đang chạy việc khác)

| Test | Thời gian |
| --- | --- |
| `test_m00_layout`, `test_m00_standalone`, `test_m00_no_secrets_committed` | < 0,1 s mỗi test |
| `test_m01_survey_matches_lawfirm` (boot 5120 MB, survey ×2, preflight) | 56 s |
| `test_m01_preflight_report` | 0,1 s |
| `test_m02_bundle_reproducible` (3 lần dựng bundle 1,1 GB) | 7,5 s |
| `test_m02_installer_idempotent` (bundle 2,3 s, boot + chép 14,7 s, cài 64,2 s, cài lại 15,4 s) | 100 s |
| `test_m03_rejects_tampered_bundle` (bundle 2,1 s, boot + chép 18,3 s, hai lần từ chối 4,9 s và 5,9 s) | 39 s |
| `test_m03_airgapped_install` (cài 68,1 s, verify ×2) | 70 s |

Ba VM boot nối tiếp (không bao giờ hai VM cùng lúc), mỗi VM 5120 MB. Hai test M03 dùng chung một máy (fixture
`module`, dựng lười trong test đầu cần nó để lỗi dựng là FAIL chứ không phải ERROR).

## M04: máy siết bảo mật (chỉ ghi ở đây)

`make bundle SITE=lawfirm-hardened` đọc `QUILLO_RUNTIME=podman` trong `sites/lawfirm-hardened.conf` và đặt
`delivery/podman/install.sh` làm `install.sh` của bundle; `Makefile` `-include sites/$(SITE).conf` nên `SUDO` rỗng cho
site Podman (vẫn không có `$(shell …)`). Plan ghi target `install-podman`; lời giải giữ một target `make install` và chọn
installer theo `SITE=lawfirm-hardened`, đúng interface trong đề M04. `verify.sh` dùng chung, tự chọn `docker` hay `podman`.

Installer M03 chạy trên `lawfirm-hardened` gặp lần lượt các chỗ hỏng thật do hồ sơ khách, mỗi chỗ chỉ lộ ra khi chỗ
trước đã sửa:

| Triệu chứng | Nguyên nhân | Xử lý trong `delivery/podman/install.sh` |
| --- | --- | --- |
| `sudo` đòi mật khẩu | `fde` không có sudo | Installer chạy bằng `fde`, từ chối chạy bằng root; mọi thứ dưới `~/quillo`, `~/.config` |
| `python3: command not found` | Rocky 8 tối giản chỉ có `/usr/libexec/platform-python` (3.6) | Dò `python3` rồi `platform-python`; mã Python của installer viết cho 3.6 |
| `docker: command not found` | Không Docker, chỉ Podman | `podman load`; tên image Podman ghi là `localhost/pgvector/…`, `docker.io/library/quillo-api…` nên chuẩn hoá tên trước khi khớp với compose |
| `http: server gave HTTP response to HTTPS client` khi `podman push` | Registry HTTP chưa khai là insecure cho Podman | Thêm `[[registry]] location="10.0.2.101:5000" insecure=true` vào `~/.config/containers/registries.conf` của user (sao lưu, trả lại nếu `podman info` lỗi) |
| `failed to connect to the docker API at unix:///var/run/docker.sock` | `podman.socket` của user chưa bật | `systemctl --user enable --now podman.socket`, `DOCKER_HOST=unix://$XDG_RUNTIME_DIR/podman/podman.sock` |
| `llm`/`embed` thoát ngay: `failed to load model` | Nhãn `user_home_t` của `models/`; `container_t` không đọc được | Ghép volume `models:/models:ro,z` trong `compose.site.yaml`; `z` (dùng chung) vì `llm` và `embed` cùng đọc, `Z` sẽ làm container thứ hai mất quyền |
| `dependency failed to start: container quillo-api-1 had unexpected health status ""` | Image `quillo-api` lưu dạng OCI (Docker 29, containerd store); Podman bỏ `HEALTHCHECK` của image OCI | `healthcheck` của `api` khai trong `compose.site.yaml`. Podman 4.9 qua API compat tách `CMD` theo khoảng trắng (`SyntaxError: invalid syntax`), nên lệnh Python viết không có khoảng trắng |
| `worker`: `/data/inbox không ghi được với uid 10001` | uid 10001 trong container là uid 110000 ngoài host (subuid), thư mục thuộc `fde` | `podman unshare chown 10001:10001 ~/quillo/data/inbox`; xoá thư mục đó về sau cũng phải qua `podman unshare` |
| Mọi thứ dừng khi IT khởi động lại dịch vụ / máy | Podman rootless không có daemon, `restart:` không chạy lại sau reboot | Unit `~/.config/systemd/user/quillo.service` (oneshot, `RemainAfterExit`, `ExecStart` compose up `--wait`, `ExecStop` compose stop, `WantedBy=default.target`); installer kiểm linger và dừng nếu IT chưa bật |

Không chỗ nào cần hạ SELinux: `getenforce` vẫn `Enforcing`, container chạy `container_t`, không `privileged`, không
`label=disable`. Installer ghi ra máy: `~/quillo/{releases,bin,site,data,current,quillo.env,install.log}`,
`~/.config/containers/registries.conf`, `~/.config/systemd/user/quillo.service`, kho image của user.

Chạy lại cùng bản: unit đang active thì installer gọi thẳng `compose up -d --wait` (không tạo lại container), unit chỉ
được ghi lại khi nội dung đổi.

## M05: định cỡ

Quy tắc: `mem_mb` (`MemTotal`) < 6144 ⇒ `llm-small`, còn lại `llm-medium`. `make size` chạy `sizing/benchmark.sh` qua
`SSH` bằng `sh -s` (không chép script lên máy), tham số `khoá=giá trị` để giá trị rỗng không mất khi `ssh` ghép lệnh.
Benchmark lấy GGUF và image llama.cpp từ chính `quillo-1.0.0.tar` trong bundle, chạy server `--user 65534` (thư mục tạm
`0755` để uid đó đọc được model), đọc `VmHWM`, in chín trường ra stdout; `sizing/render.sh` thay frontmatter của
`SIZING` (hoặc lấy thân từ `reports/sizing.md`) qua tệp `.partial`. JSON của llama.cpp đọc bằng `sed` nên script chạy cả
trên máy không có Python.

Bộ chấm chống số viết cứng: VM boot với RAM ngẫu nhiên 4608–5120 MB (`mem_mb` phải khớp `MemTotal` ±2 MB) và bộ chấm tự
đo lại cùng model/luồng/context trên cùng VM. Số commit trong `reports/sizing.md`: ba lần đo liên tiếp trên `lab-open`
5120 MB được 47,0 / 45,0 / 45,4 tokens/s, `VmHWM` 612–613 MB.

`test_m05_gpu_optional` chạy thẳng `benchmark.sh` trên PC qua `fdekit.PC.ssh` (sandbox của `make` che khoá SSH của người
học); repo chưa có PC GPU nên test này chưa từng chạy, chỉ skip.

## Thời gian đo M04–M05 (2026-12-05, cùng laptop)

| Test | Thời gian |
| --- | --- |
| `test_m04_rootless_install` (bundle 2,2 s, boot + chép 20,2 s, cài 63,9 s) | 76–125 s (dao động theo tải máy) |
| `test_m04_selinux_kept` | 0,5 s |
| `test_m04_survives_relogin` (10 s không phiên SSH, `podman stop`, restart unit tới `/healthz` 200) | 30 s |
| `test_m05_sizing_frontmatter` | < 0,1 s |
| `test_m05_benchmark_reproduces` (bundle 2,4 s, boot + chép 14,1 s, `make size` 17,4 s gồm nạp image, đo lại 8,4 s) | 44 s |
| `test_m05_gpu_optional` | skip (chưa đặt `FDE_PC_SSH`) |

Ba test M04 dùng chung một máy `lawfirm-hardened` 5120 MB (fixture `module`, `make install` một lần). Không cần snapshot
dẫn xuất.

## M06: Helm vào namespace k3s (chỉ ghi ở đây)

`make bundle SITE=lawfirm-prod` đọc `QUILLO_RUNTIME=k3s`: `install.sh` của bundle là `delivery/k3s/install.sh`, thêm
`tools/push_images.py`, `deploy/*.yaml`, `connector/` (mã + hai wheel, kiểm `connector/wheels.sha256` lúc dựng).
`make deploy` = `$(SSH) bash $(REMOTE_BUNDLE)/install.sh --registry $(REGISTRY)`; plan ghi `make deploy SSH=...
REGISTRY=...`, lời giải giữ thêm `SITE=lawfirm-prod` để chọn site như mọi target khác.

Installer (bash, user `fde`, không sudo), đường lỗi đã truy:

| Bước | Thay đổi | Lỗi thì |
| --- | --- | --- |
| 1 `SHA256SUMS` + danh sách bắt buộc (gồm values, NetworkPolicy, connector) | không | dừng, nêu tệp |
| 2 preflight: `kubectl`, `helm`, `python3`; API server `/readyz`; `kubectl auth can-i create` 9 loại tài nguyên trong namespace; registry `/v2/`; đĩa | không | dừng, nêu loại tài nguyên thiếu quyền |
| 3 luồng tar theo `manifest.json` | không | dừng |
| 4 giải nén `~/quillo/releases/<bản>` qua `.partial` (bản có rồi thì kiểm lại cây) | `~/quillo` | xoá `.partial`, dừng |
| 5 `ops/models_image.py` → `push_images.py` (HEAD blob trước, chỉ đẩy cái thiếu) | registry | dừng |
| 6 Secret từ stdin (`--secrets-stdin`, đọc vào bộ nhớ trước mọi bước khác rồi `exec </dev/null`) | Secret | dừng |
| 7 NetworkPolicy (tích hợp khi cả hai Secret tồn tại) | NetworkPolicy | dừng |
| 8 `helm upgrade --install --wait --timeout 150s`; client secret đổi mà pod api không đổi ⇒ `rollout restart` | release | in pod + event, dừng (release ở trạng thái `failed`, chạy lại sau khi sửa) |
| 9 connector: ConfigMap `--server-side`, PVC + CronJob | ConfigMap, CronJob | dừng |

Bốn lớp hỏng do cluster của khách (giống module 06, giờ trên repo của chính mình): LimitRange `max` + quota ⇒ không pod
nào (event `FailedCreate`); PSA restricted; image chưa có trong registry và jump host không có Docker; `default-deny`
⇒ api không `Ready` (`/healthz` 503). Thứ tự, triệu chứng và cách xử lý ở `project/reports/lawfirm-prod.md`.

NetworkPolicy tự viết (`deploy/networkpolicy.yaml`) thay vì bật `networkPolicy.enabled` của chart: cùng luồng, nhưng
nằm trong repo của FDE để M07 thêm luồng tới Keycloak/share mà không đụng values của vendor. Bật NetworkPolicy của chart
cũng đạt test (nguồn chọn theo `app.kubernetes.io/component`, không `namespaceSelector`). Pod thử của bộ chấm mang nhãn
`app.kubernetes.io/name=quillo`, `instance=quillo`, `component=probe`: luật chọn nguồn theo `instance=quillo` (mọi pod
của release) sẽ trượt, đúng ý "chỉ thành phần cần".

Bộ chấm không tạo được pod ở namespace khác (kubeconfig của `fde` chỉ có namespace `quillo`, máy không sudo), nên "không
mở cho namespace khác" chấm bằng phân tích NetworkPolicy đang chạy (không `namespaceSelector`/`ipBlock`, không luật
thiếu `from` trên db/llm/embed) cộng pod thử trong namespace.

## M07: SSO, connector, ACL (chỉ ghi ở đây)

- **Secret:** `make deploy SECRETS_DIR=<dir>` chạy `delivery/k3s/secrets_tar.sh` trên laptop (từ chối thư mục nằm trong
  repo, tệp thiếu/rỗng/symlink, quyền rộng hơn `0600`, stdout là terminal) rồi pipe tar vào `install.sh --secrets-stdin`
  qua SSH. Installer đọc tar vào bộ nhớ bằng `python3 -c` (mã, không phải secret, nằm trong đối số), dựng `List` hai
  Secret `quillo-oidc`, `quillo-connector-smb` và `kubectl apply --server-side -f -` (không annotation
  `last-applied-configuration` chứa giá trị). Không đối số, biến môi trường hay tệp nào trên jump host mang secret.
  Không có `SECRETS_DIR` thì giữ Secret đang có: tích hợp bật khi cả hai Secret tồn tại (M08–M10 deploy lại không cần
  thư mục secret; đổi secret thì chạy lại với `SECRETS_DIR`).
- **SSO + ACL:** `deploy/values-sso.yaml` (issuer `http://10.0.2.102:8080/realms/lawfirm`, `existingSecret: quillo-oidc`,
  `acl: legal:legal/,finance:finance/`); NetworkPolicy `quillo-api-to-idp`. Mapper nhóm qua `integration/idp-request.json`.
  Client secret đổi (mỗi lần chạy test, hay IT xoay) mà spec pod api không đổi thì installer `rollout restart` api: quillo
  đọc tệp secret lúc khởi động.
- **Connector:** CronJob chạy chính image `quillo-api:1.0.0` (đã có trong registry và containerd), mã + wheel
  `smbprotocol 1.17.0`/`pyspnego 0.12.4` (thuần Python, nạp thẳng từ `.whl` qua `PYTHONPATH`, `cryptography`/`psycopg`
  có sẵn trong image) trong ConfigMap; uid 10001 như worker, `readOnlyRootFilesystem`. Thuật toán như bài basic 02
  module 07 (liệt kê một lượt, cổng mtime+size, sha256, ghi `.part` rồi `os.replace`, state ghi sau mỗi tệp) cộng hai
  việc của production: tệp bị xoá ⇒ `DELETE FROM documents WHERE id = <sha[:16]> AND filename = <đường dẫn đã lưu>`
  (chunk theo `ON DELETE CASCADE`; đường dẫn tính bằng `quillo.ingest.document_path` để khớp cách worker làm sạch tên);
  tệp bị sửa ⇒ giao bản mới rồi gỡ bản cũ theo cùng điều kiện. Điều kiện kép tránh gỡ nhầm tài liệu cùng nội dung đã
  chuyển thư mục. State trong PVC riêng `quillo-connector-state` (không để trong inbox của worker). Ghi DB trực tiếp là
  đường vòng có ý thức vì 1.0.0 chưa có API xoá; đã ghi vào product feedback.
- `make connector-once` chờ (trong cùng giới hạn 100 s) mọi Job `quillo-connector-*` đang chạy xong rồi mới
  `kubectl create job --from=cronjob/quillo-connector` (`concurrencyPolicy: Forbid` không áp cho Job tạo tay), chờ
  `Complete`/`Failed`, in
  log; connector còn giữ `flock` trên `.lock` trong PVC trạng thái, lần chạy chồng thoát 3 mà không làm gì; Job lỗi (connector thoát 1 khi có lỗi từng tệp, 2 khi lỗi cả phiên) ⇒ make thoát khác 0.
- Gỡ tài liệu: xoá cả bản đã giao còn chờ trong inbox lẫn bản ở `done/<đường dẫn>` (chỉ khi đúng sha đã giao). Còn
  hai giới hạn ghi vào product feedback: worker đang nạp đúng tệp đó lúc connector xoá dòng DB thì tài liệu có thể quay
  lại (lần chạy sau không gỡ nữa vì đã quên); và connector giữ mật khẩu DB của quillo (env từ `quillo-auth`), quyền rộng
  hơn cần, cho tới khi có API xoá.
- Biên: tệp dưới `done/`, `failed/` ở gốc share, đường dẫn tuyệt đối/chứa `\`, hay sâu hơn `MAX_FOLDER_DEPTH` (8) thư mục
  (worker không quét tới) là lỗi của tệp đó: không giao, báo `errors`, Job thoát 1 ở **mọi** lần chạy cho tới khi khách
  đổi chỗ tệp. Đó là có chủ ý (cron báo động), cần ghi trong runbook.
- Redirect URI: `integration/idp-request.json` thay `localhost:8000` của realm bằng đúng
  `https://quillo.lawfirm.internal/oidc/callback` (tên giả định của reverse proxy TLS). Bộ chấm chỉ bắt `https`
  (trừ localhost), không kiểm host vì không biết tên máy production.
- Inbox là PVC RWO của worker: connector mount được vì cluster một node. Cluster nhiều node cần RWX hoặc tải lên qua
  `POST /api/documents` (field `folder`).

Bộ chấm chống output viết cứng: hợp đồng CUAD thêm mã ngẫu nhiên mỗi lần chạy (doc_id không đoán được), client secret và
mật khẩu share sinh mới mỗi lần (Keycloak/Samba của `fdekit`) và được tìm cả dạng base64 trong release Helm, spec, log
`make` và tệp trên máy khách; chạy connector lần hai so `created_at` và cây inbox thật.

Snapshot `capstone-m06` (`setup/fde/derived/capstone-m06.py`): `customer_site("lawfirm-prod")` + `make bundle` +
`make deploy` của lời giải này, xoá `/home/fde/bundle`, kiểm `/healthz` trong pod api. Khoá gồm `Makefile`,
`delivery/`, `deploy/`, `connector/`, `sites/lawfirm-prod.conf`, bundle 1.0.0 và sha compose: sửa các tệp đó thì M07
skip "snapshot đã cũ" kèm lệnh `derive`. Dựng 2026-12-05: **82 s, 5,12 GiB** (qcow2 chỉ phần khác golden; bundle đã xoá
vẫn chiếm chỗ vì `fde` không có quyền `fstrim`).

## Thời gian đo M06–M07 (2026-12-05, cùng laptop)

| Test | Thời gian |
| --- | --- |
| `test_m06_helm_namespace_scoped` (bundle 2,2 s, boot + k3s sẵn sàng + chép 16–17 s, `make deploy` 38–53 s gồm đẩy image ~15 s, `helm --wait` ~20 s) | 60–91 s |
| `test_m06_networkpolicy_minimal` (exec từ api/worker/db, pod thử) | 9 s |
| `test_m06_healthz` (port-forward, upload, ask) | 5 s |
| `test_m07_sso_acl` (bundle, boot snapshot + Keycloak 23–28 s, IT áp mapper, `make deploy` 34–45 s, connector, worker nạp 6 hợp đồng, 3 user, 2 ask) | 123–152 s |
| `test_m07_connector_idempotent` (connector ×2, chờ 25 s, xoá + sửa, chờ nạp) | 54 s (cả ba lần `make connector-once` tổng 21–23 s) |
| `test_m07_secrets_not_in_values` | 2 s |

Lần chạy cả M06 + M07 sau review (máy đang chạy việc khác): 317 s tổng, test dài nhất 152 s. Mỗi milestone dùng một máy `lawfirm-prod`
5120 MB (M07 thêm Keycloak 1024 MB và Samba 256 MB phía host).

## M08: sự cố hiện trường (chỉ ghi ở đây)

Sự cố, cách dựng, tập nguyên nhân chấp nhận và mẫu dấu vết trực tiếp ở `m08_scenarios.py` (bộ chấm nạp theo đường dẫn,
người học không cần đọc để làm bài). Cả ba do môi trường của khách gây ra trên snapshot `capstone-m07`, cho **cùng một
triệu chứng** (hợp đồng mới không vào, hợp đồng cũ hỏi bình thường), nên báo cáo viết cứng cho một sự cố không đạt ở hai
sự cố kia:

| Sự cố (`reports/incident-m08-<tên>.md`) | IT đã làm gì | Dấu vết trong bundle | `cause` chấp nhận |
| --- | --- | --- | --- |
| `smb-password-rotated` | Xoay mật khẩu `svc-quillo` theo chính sách hết hạn, không ai cập nhật Secret `quillo-connector-smb` | Log Job connector: `đồng bộ thất bại: LogonFailure: ... STATUS_LOGON_FAILURE: 0xc000006d` | `credentials` |
| `share-permission` | Ứng dụng scan mới của phòng tài chính lưu tệp không kế thừa ACL; `svc-quillo` không đọc được tệp mới của `finance/` | Log connector: `không giao được finance/...: SMBOSError: ... 'STATUS_ACCESS_DENIED'`, JSON có `added` (legal) và `errors` (finance) | `permission` |
| `quota-exhausted` | Nâng cấp agent backup `it-backup-agent` trong namespace với limits bộ nhớ bằng đúng phần trống của `quillo-quota` | Event `FailedCreate ... exceeded quota: quillo-quota, requested: limits.memory=256Mi, used: limits.memory=5Gi`, `quota.txt` `limits.memory 5Gi 5Gi` | `resource-limit` |

Vì sao tập chấp nhận chỉ có một giá trị: bảng của đề định nghĩa theo cơ chế gốc và buộc chọn loại cụ thể nhất.
Mật khẩu cũ trong Secret là "thông tin xác thực sai/hết hạn" (`credentials`), không phải `config-error` (cấu hình
connector không đổi, đã chạy đúng tới hôm trước; `config-error` chỉ khi không loại nào khớp). Tệp không đọc được sau khi
đăng nhập thành công (log có `added`) là `permission`, không phải `credentials`. Quota là giới hạn do nền tảng đặt
(`resource-limit`), không phải thiếu RAM thật (`memory-pressure`: không pod nào được tạo, không OOM, node còn trống).
Không có lỗi trong mã nào (`product-bug`) vì cùng bản cài chạy đúng khi môi trường đúng. Người học chọn loại khác cho
một trong ba sự cố thì đề phải sai định nghĩa; nếu review tìm ra cách gọi tên khác bảo vệ được, thêm vào `accepted`.

Dấu vết trực tiếp (`trace`): `STATUS_LOGON_FAILURE|LogonFailure|attempted logon is invalid|0xc000006d`,
`STATUS_ACCESS_DENIED|access is denied|0xc0000022`, `exceeded quota`. Không chuỗi nào xuất hiện ở bundle của hai sự cố kia,
và triệu chứng chung (`BackoffLimitExceeded`, Job `Failed`, "đồng bộ thất bại") không nằm trong mẫu. Để dấu vết của
`share-permission` có nội dung, connector tham chiếu in cả thông điệp lỗi của từng tệp (`{type}: {error}`), trước đây chỉ
in tên lớp lỗi.

Báo cáo tham chiếu: `evidence` chỉ trích phần ổn định (không thời điểm, tên pod/Job, tên hợp đồng mới vốn đổi theo seed),
nên một bản cho mỗi sự cố đạt với **mọi** seed rơi vào sự cố đó. `reports/incident-m08.md` là bản người học sẽ nộp, viết
cho **seed 7** (rơi vào `share-permission`). Seed 7 không do lần điều tra cấp, nên muốn chấm bản này theo đường của
người học thì thêm tay một dòng vào sổ seed rồi chạy:

```bash
echo '{"seed": 7, "at": "thêm tay"}' >> .fde-lab/capstone-m08/seeds.jsonl
FDE_CAPSTONE_DIR=<bản sao repo tham chiếu> FDE_M08_SEED=7 uv run pytest tracks/fde/capstone -k m08 -q -rs
```

Dựng cảnh (chung): khôi phục share đúng như lúc dựng snapshot (connector thấy mtime đổi nhưng sha như cũ nên không giao
lại), cập nhật `quillo-oidc` bằng client secret của Keycloak lần này (và `quillo-connector-smb`, trừ sự cố mật khẩu),
agent backup busybox của IT (luôn có, chỉ khác requests/limits; mang các secret gieo: mật khẩu trong env, URL có mật
khẩu và `token=` trong log, khoá trong Secret riêng, `agent.conf` trong ConfigMap có URL kèm mật khẩu và `password=`), `~/.bash_history` có token gieo, hai hợp đồng mới theo seed, bỏ suspend
CronJob rồi chạy một Job dựng từ `jobTemplate` với tên đúng như CronJob controller đặt (`quillo-connector-<phút của mốc
15 phút>`), không `ownerReference` để controller không phát event `UnexpectedJob` (dấu hiệu "có người chạy tay" không có
thật ở hiện trường); mốc còn trong `startingDeadlineSeconds` thì dùng Job controller tự tạo.

Snapshot `capstone-m07` (`setup/fde/derived/capstone-m07.py`, đăng ký `SERVICES = ("keycloak", "fileshare")`): dựng từ
golden bằng lời giải này (IT áp `idp-request.json`, share 6 hợp đồng tất định, `make bundle`, `make deploy SECRETS_DIR`,
`make connector-once`, chờ 6 tài liệu), rồi `suspend: true` CronJob và xoá Job của lần dựng: Secret trong snapshot mang
client secret/mật khẩu của lần dựng, CronJob chạy ngay lúc boot sẽ thất bại bằng mật khẩu cũ trước khi bài kịp cập nhật.
`deploy/connector.yaml` thêm `startingDeadlineSeconds: 300` để bỏ suspend sau nhiều ngày không sinh event
`TooManyMissedTimes`. M09/M10 khởi động từ snapshot này phải cập nhật Secret (hay `make deploy SECRETS_DIR=...`, giữ
nguyên `suspend` vì `kubectl apply` phía client không đụng trường không khai) rồi bỏ suspend nếu cần connector. Dựng
2026-12-05: **135–146 s, 5,12 GiB**.

Support bundle (`support/support_bundle.sh`, POSIX `sh`, user `fde`): từ chối stdout là terminal, kiểm tên namespace/
release, `umask 077`, thư mục tạm `mktemp -d` dọn bằng `trap ... EXIT`; mọi lệnh qua `timeout 30` và bộ lọc `sed -E`
(userinfo URL; giá trị sau khoá `password|passwd|secret|token|api_key|credential` khi khoá đứng riêng hay nối bằng `_.-`,
nên `n_tokens = 512` của llama.cpp và `SecretName:` không bị che, còn `BACKUP_TARGET_PASSWORD:` thì có; giữ nguyên
`<set to the key ...>`; `Bearer`; JWT). Thu: hệ điều hành, `df`, RAM; `kubectl version`, `auth can-i --list`, `get ... -o
wide`, event (tất cả và `Warning`), `describe` pod/deploy/sts/job/cronjob/pvc/quota/limitrange/networkpolicy, **tên**
Secret/ConfigMap (không giá trị), log 1000 dòng có timestamp của mọi container kể cả init và `--previous`, `helm list/
history/get values`. Không `kubectl exec` vào pod của khách (bộ chấm không phân biệt được exec chỉ đọc), không
`helm get manifest`, không `-o yaml` của pod
hay Secret, không kubeconfig, không env của shell.

Bộ chấm chống bundle hay báo cáo viết cứng: secret gieo mới mỗi lần chạy cộng mọi giá trị Secret thật của namespace
(kể cả token ServiceAccount `fde`), tìm cả base64; mục bắt buộc đo ngay trước khi thu (tên pod có hậu tố mới, dòng log
cuối, event mới); báo cáo chấm trên bundle của lần chấm, seed phải do lần điều tra cấp. Đã thử đối chứng: script đọc
`kubectl get secrets -o yaml` và để lại `/tmp/leftover-bundle` FAIL cả hai test bundle; script ghi `kubectl get configmaps
-o yaml` không qua bộ lọc FAIL ở secret gieo trong ConfigMap (qua bộ lọc thì đạt: URL userinfo và `password=` bị che);
báo cáo `permission` với bằng chứng chung (dòng của agent) FAIL trên seed `quota-exhausted`; `cause` đúng mà không có dấu
vết trực tiếp FAIL (cùng một thông báo với `cause` sai, để các lần thử không lộ đáp án); seed chưa cấp FAIL cả ba test
trong ~0,1 s, không boot; repo rỗng FAIL (thiếu `Makefile`), không `FDE_CAPSTONE_DIR` thì skip.

## Thời gian đo M08 (2026-12-05, cùng laptop)

| Seed (sự cố) | Test đầu (boot snapshot + Keycloak, quillo `Ready` lại, dựng sự cố, `make support-bundle`) | Cả M08 |
| --- | --- | --- |
| 5 (`smb-password-rotated`) | 55 s (boot 20 s, sẵn sàng 18 s, sự cố 9 s, bundle 2,4 s) | 57 s |
| 7 (`share-permission`) | 52 s (boot 20 s, sẵn sàng 15 s, sự cố 9 s, bundle 2,4 s) | 54 s |
| 1 (`quota-exhausted`) | 46 s (boot 21 s, sẵn sàng 15 s, sự cố 2,4 s, bundle 2,3 s) | 48 s |

Một máy `lawfirm-prod` 5120 MB, Keycloak 1024 MB và Samba 256 MB phía host.

## Lỗi hay gặp

- Kiểm `SHA256SUMS` rồi giải nén thẳng vào `/opt` trước khi kiểm `manifest.json`: bundle bị sửa đã nằm trên đĩa khách.
- Sửa `compose.yaml` trong cây release bằng `sed`: cây không còn khớp manifest, lần chạy lại tưởng bản bị sửa.
- Cài plugin compose vào `/usr/local/lib/docker/cli-plugins`: đổi hành vi `docker` của mọi người dùng khác trên máy IT quản.
- `make bundle` ghi thẳng vào `BUNDLE_DIR` rồi lỗi giữa chừng: còn lại một bundle thiếu tệp mà vẫn có tên hợp lệ.
- `verify.sh` chỉ `curl /healthz`: báo đạt khi `worker` đã chết (không ai nạp tài liệu mới).
- `verify.sh` đọc cột Status của `docker ps`: container `Restarting` vẫn nằm trong `docker ps`, `worker` không có
  healthcheck nên không bao giờ `unhealthy`; lời giải kiểm `.State.Status == running` bằng `docker inspect` cho từng dịch vụ.
- M04: thêm `:Z` cho `models/` dùng chung giữa `llm` và `embed`: container tạo sau đổi nhãn MCS, container kia mất quyền
  đọc model ở lần restart kế tiếp.
- M04: `chcon`/`setenforce`/`label=disable` để "chạy cho được": nhãn mất khi IT `restorecon`, hoặc vi phạm baseline.
- M04: unit `systemd --user` chạy `compose up` không `--wait`: `restart` trả về trước khi dịch vụ khoẻ, IT tưởng đã lên.
- M05: chia tổng token cho tổng thời gian request (gồm prompt eval, tải model) thay vì dùng `timings.predicted_*`.
- M06: `helm install` không `--wait`: "deployed" trong khi không pod nào được tạo; script báo thành công.
- M06: NetworkPolicy "allow all trong namespace" cho nhanh: api lên, nhưng mọi pod (kể cả pod lạ) vào được database.
- M06: xin IT gỡ `default-deny` hay hạ PSA: vi phạm chính sách, và IT có ValidatingAdmissionPolicy chặn sửa
  `default-deny`.
- M07: `--set oidc.clientSecret=...` hoặc client secret trong values: nằm trong Secret release của Helm (`helm get
  values`) và lịch sử shell.
- M07: `kubectl apply` ConfigMap chứa wheel: annotation `last-applied-configuration` vượt 256 KiB.
- M07: connector không trạng thái, chép cả share mỗi lần: worker nạp lại mọi tệp (quillo thay cùng `doc_id`, `created_at`
  đổi, tốn embed), còn tệp đã xoá ở nguồn vẫn hỏi ra được.
- M08: support bundle chạy `kubectl get pods -o yaml` hay `describe` mà không lọc: env viết thẳng của pod (kể cả của
  workload không phải của bạn) đi theo email; `kubectl get secret -o yaml` thì giá trị chỉ là base64, không phải đã che.
- M08: chép kubeconfig "để tiện debug": token ServiceAccount của khách nằm trong bundle.
- M08: bằng chứng trích nguyên dòng log có timestamp hay tên pod: lần chấm dựng lại cảnh, dòng đó không còn y hệt.
- M08: ghi `cause` theo triệu chứng ("connector lỗi" → `config-error`) thay vì cơ chế gốc.
