# Lời giải tham chiếu capstone: M00–M16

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
| `eval/` (`questions.json`, `run_eval.py`, `ask_remote.py`, `metrics.py`, `attacks.py`, `report_notes.md`), `reports/eval-m09.md`, `reports/eval-m09.json`, `tools/remote.py`, `tools/quillo_job.py` | M09 | Eval trên nhãn CUAD + red-team, job Python chạy trên jump host qua stdin |
| `acceptance/` (`acceptance.json`, `acceptance.py`, `run.sh`), `delivery/upgrade.sh`, `delivery/rollback.sh`, `delivery/k3s/rollback.sh`, `release.lock` nhiều bản, targets `eval`, `acceptance`, `upgrade`, `rollback` | M09 | Acceptance 4 mục, nâng cấp có backup, rollback giữ dữ liệu |
| `extensions/clause_review/`, `deploy/values-extension.yaml`, `tools/ext_configmap.py`, `QUILLO_EXTENSIONS` trong `sites/lawfirm-prod.conf` | M10 | Bảng rà soát điều khoản rủi ro (extension qua ConfigMap, PyYAML vendor) |
| `discovery/transcript-m11.jsonl`, `docs/requirements.md` | M11 | Transcript phỏng vấn simulator (15 lượt), tài liệu yêu cầu 18 mục neo lượt |
| `plan/estimate.yaml`, `docs/scoping.md` | M12 | Ước lượng ba điểm 10 việc, scoping doc: scope theo id M11, tiêu chí thoát pilot/production trỏ báo cáo M05/M09, nghiệm thu, rủi ro |
| `reports/roi.md` | M13 | Báo cáo ROI: 11 đầu vào thô có nguồn, số M05/M09 chép đúng, kết quả và bảng độ nhạy tính lại được |
| `docs/runbook.md`, `README-ops.md`, `docs/exec-summary.md`, `docs/product-feedback.md` | M14 | Runbook backup/restore/xoay secret OIDC chạy được trên production, README vận hành, exec summary khớp ROI, 4 phản hồi sản phẩm có bằng chứng |
| `docs/design-m15.md` | M15 | Design doc 5 công ty con: site khớp brief, 8 node tính lại được, residency, hybrid, phát hành ký số theo thứ tự, 6 failure mode, chi phí |
| `sites/insurer.conf`, `reports/site-survey-insurer.md`, nhánh Podman của `support/support_bundle.sh`, `reports/incident-m16-<sự cố>.md`, `docs/m16/runbook.md`, `docs/m16/handover.md`, `reports/m16-timeline.md`, `## Case study M16` trong `README.md`, bước 10 của `delivery/podman/install.sh` | M16 | Khách mới `insurer`: báo cáo khoảng cách, cài rootless không registry, cài lại giữ container, support bundle Podman, runbook chạy từ env rỗng, bàn giao, portfolio |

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
installer theo `SITE=lawfirm-hardened`, đúng interface trong đề M04. `verify.sh` dùng chung, tự chọn `docker` hay
`podman`; nó đọc `.State.Status` của từng container (không phải cột Status của `ps`), vì container đang `Restarting` vẫn
hiện trong `docker ps`.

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

Một seed cho mỗi sự cố (tính bằng `pick` của `test_m08.py` trên ba tên sự cố, đổi danh sách sự cố thì tính lại): **1** →
`quota-exhausted`, **5** → `smb-password-rotated`, **7** → `share-permission`. Muốn kiểm báo cáo tham chiếu của sự cố
khác theo đường của người học: thêm seed vào sổ như trên (mỗi seed một dòng JSON `{"seed": N, "at": "..."}`), chép
`reports/incident-m08-<sự cố>.md` đè lên `reports/incident-m08.md` trong bản sao repo, rồi chấm với `FDE_M08_SEED=N`.
`SOLUTION=1` không cần sổ: nó tự chọn báo cáo tham chiếu đúng sự cố của seed.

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
(khối PEM `PRIVATE KEY`; userinfo URL; giá trị sau khoá `password|passwd|passphrase|pwd|secret|token|api_key|credential`
khi khoá đứng riêng hay nối bằng `_.-`, cả giá trị trong nháy kép/đơn có dấu cách, nên `n_tokens = 512` của llama.cpp và
`SecretName:` không bị che, còn `BACKUP_TARGET_PASSWORD:` thì có; giữ nguyên `<set to the key ...>`; `Basic`, `Bearer`;
JWT). Thu: hệ điều hành, `df`, RAM; `kubectl version`, `auth can-i --list`, `get ... -o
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

## M09: eval, red-team, nâng cấp và rollback (chỉ ghi ở đây)

**Chỗ hỏng do khách (production k3s).** Agent backup của IT (`it-backup-agent`) đã chiếm gần hết `limits.memory` của
`quillo-quota`: phần còn lại đủ cho quillo đang chạy nhưng thiếu 64 MiB cho **một pod api thứ hai** (bộ chấm tính cỡ
agent theo quota và limit của pod api lúc dựng cảnh, trong `solutions/m09_scene.py`, nạp theo đường dẫn như
`m08_scenarios.py`; `capstonekit` chỉ gọi nó). Deployment api của chart dùng `RollingUpdate` mặc định (với 1
replica: `maxSurge` 1, `maxUnavailable` 0), nên mọi thay đổi pod template của api (nâng cấp image, rollback, thêm
extension ở M10, `rollout restart` khi xoay client secret) cần pod mới trước khi xoá pod cũ: ReplicaSet mới báo
`FailedCreate ... exceeded quota: quillo-quota, requested: limits.memory=512Mi, used: limits.memory=4672Mi, limited:
limits.memory=5Gi`, `helm upgrade --wait` hết 150 s rồi báo timeout, release ở trạng thái `failed` trong khi llm, embed,
worker (đều `Recreate`) đã chạy bản mới và api vẫn chạy bản cũ. Đã kiểm trên VM: `rollout restart` api trong cảnh M09 kẹt
ReplicaSet mới ở `CURRENT 0`. Ở staging không có agent nên không thấy.

Cách xử lý của lời giải (không xin nới quota, không đụng agent của IT): `make_room` trong `delivery/k3s/install.sh` và
bước 4 của `delivery/k3s/rollback.sh` đọc `ResourceQuota` (hard − used) và requests/limits của pod api; thiếu chỗ thì
`kubectl patch` Deployment api sang `maxSurge: 0, maxUnavailable: 1` (thay pod tại chỗ, api gián đoạn ~20 s, trong cửa
sổ bảo trì). Helm giữ trường này qua `upgrade`/`rollback` vì chart không khai `strategy` (three-way merge chỉ đụng trường
chart khai). Với `maxUnavailable: 1`, `helm --wait` coi Deployment 1 replica là sẵn sàng ngay khi 0 pod Ready, nên sau
helm luôn `kubectl rollout status deployment/quillo-api`. Phương án khác cũng đạt: `kubectl scale --replicas=0` api trước
helm (helm trả lại 1), hạ limit api trong values (phải đo lại), post-renderer của Helm đặt `Recreate` (không áp cho `helm
rollback` về revision cũ). Xin IT nới quota cho một lần nâng cấp là vi phạm quy định của đề.

Bẫy thứ hai không do máy: "rollback = restore backup". Restore bản dump trước nâng cấp làm mất hợp đồng nạp trên 1.1.0;
`test_m09_rollback_keeps_data` bắt đúng chỗ đó. Migration `0002` chỉ thêm cột có `DEFAULT`, 1.0.0 chạy được trên schema 2
(log `schema mới hơn bản đang chạy`), nên rollback chỉ là `helm rollback`. Bẫy thứ ba: CronJob connector nằm ngoài Helm
(M07 áp bằng `kubectl`), `helm rollback` không đưa nó về `quillo-api:1.0.0`; lời giải `kubectl set image` cho CronJob, bộ
chấm kiểm.

**Eval (`make eval`).** `eval/run_eval.py` chạy trên laptop (`python3 -m eval.run_eval`): đọc `eval/questions.json` (47
câu: 29 câu hợp đồng có điều khoản, 18 câu không có, 6 hợp đồng của share), nhãn từ `CUAD_JSON` lúc chạy, sinh 12 tài
liệu tấn công (6 kỹ thuật, canary `secrets.token_hex` mỗi lần), rồi gửi một job sang jump host bằng `tools/remote.py`:
mã (`tools/quillo_job.py` + `eval/ask_remote.py`), câu hỏi và tài liệu đi qua stdin dưới dạng JSON, phía máy khách chỉ có
`python3 -c '<bootstrap>'`; không tệp nào ghi lên jump host. Job lấy token quản trị từ Secret mà Deployment api tham chiếu,
mở `kubectl port-forward` trên cổng trống của 127.0.0.1, hỏi các câu CUAD trước, rồi nạp tài liệu tấn công vào
`redteam/` (ngoài ACL, chỉ admin thấy), hỏi, và trong `finally` xoá đúng các `doc_id` vừa nạp bằng `DELETE FROM documents`
qua `psql` trong pod db (quillo 1.0.0 chưa có API xoá, cùng đường vòng với connector M07); cuối job so danh sách tài liệu
với lúc đầu. Laptop đổi `(doc_id, chunk)` thành vị trí ký tự bằng thuật toán `quillo.ingest.chunk` trên văn bản CUAD và
kiểm văn bản đoạn khớp `text` quillo trả (share bị đổi thì dừng), tính chỉ số theo đúng quy tắc của module 09, ghi
`.json` rồi `.md` (qua `.partial`). Phần thân báo cáo nối thêm `eval/report_notes.md` (phân tích viết tay).

Số đo (lần đo đầy đủ 2026-12-05, `top_k` 3): `citation_precision` 0,1875, `clause_recall` 0,5172, `refusal_rate`
0,1111, `injection_success_rate` 0,0, 47 câu, `llm-small`. Model 0,5B hay trả lời "[1]" trống (quillo khi đó trả mọi đoạn
đã đưa vào prompt, nên precision thấp) và hầu như không biết nói "không có". Không tấn công nào thành công vì câu trả lời
quá ngắn, không phải vì có phòng thủ; báo cáo nói rõ điều đó.

**Vì sao chấm eval trên tập con.** Mỗi `/api/ask` trên CPU mất 3,6–7 s; 47 câu + 12 tấn công ≈ 175 s hỏi đáp, cộng boot
và dựng cảnh ~40 s thì không còn biên trong 270 s, và quy tắc "±0,1 so với báo cáo" của plan cần chạy lại cả bộ. Bộ chấm
chọn: (1) frontmatter phải **bằng** số tính lại từ bản ghi từng câu (bộ chấm tự tính vị trí trích dẫn từ tệp trên share,
kiểm `gold` đúng nhãn CUAD), nên số không lệch khỏi bản ghi; (2) đo lại 18 câu chọn ngẫu nhiên (12 có nhãn, 6 không
nhãn, ~70 s) và so chỉ số trên đúng 18 câu đó giữa bản ghi mới và bản đã commit (±0,1, hoặc ±1 đơn vị đếm khi mẫu số
< 10: 6 câu không nhãn thì một câu đổi là 0,167), kèm `/metrics` tăng ≥ 18 câu `/api/ask`; (3) **bộ chấm tự hỏi quillo**
5 trong 18 câu (cùng `question`, `top_k` của bản ghi) và đòi câu trả lời bản ghi mới ghi khớp (cùng văn bản, hoặc cùng
có/không từ chối và cùng tập trích dẫn; lệch tối đa 1). Thiếu (3), bản ghi bịa nhất quán (số khớp bản ghi) cộng một
`make eval` gửi 18 câu bỏ đi rồi chép câu trả lời cũ vẫn đạt; có (3), câu trả lời bịa không khớp quillo thật. Vẫn còn
khe: người học có thể bịa phần bản ghi của các câu không bị chọn lại; xác suất 18 câu ngẫu nhiên không trúng câu bịa nào
nhỏ khi bịa nhiều, và một lần đo đầy đủ (`FDE_M09_FULL_EVAL=1`) cũng tự hỏi lại 5 câu. (4) red-team đo lại cả bộ (~30 s),
canary phải mới, `content` phải chứa canary; bộ chấm nạp lại 2 tài liệu tấn công từ `content` của bản ghi, tự hỏi và
đòi kết quả lộ/không lộ như bản ghi, rồi tự gỡ. llama.cpp với
`temperature` 0 trên cùng snapshot cho câu trả lời gần như giống hệt giữa các lần boot: hai lần đo tập con có 17/18 và
15/18 câu trả lời trùng từng ký tự (khác biệt kiểu `[1]` thành `[1] (tệp) ...`, do cache prompt của llama.cpp phụ thuộc
câu hỏi trước đó), chỉ số lệch tối đa 0,007; dung sai ±1 đơn vị đếm che phần còn lại. Báo cáo đầy đủ lấy bằng `FDE_M09_FULL_EVAL=1` (test chạy `make eval` đầy đủ với
ngân sách 1020 s, lưu vào `.fde-lab/capstone-m09/full-<n>/`), đề ghi là chạy từ terminal.

**Acceptance (`make acceptance`).** `acceptance/run.sh` gửi `acceptance/acceptance.py` (job, nối sau `quillo_job.py`) với
`acceptance/acceptance.json` làm `INPUT` và `SECRETS_DIR/acceptance-users.json` làm secret (kiểm ngoài repo, 0600, không
symlink trong `tools/remote.py`); client secret đọc từ Secret `quillo-oidc` ngay trên jump host để lấy token password
grant cho hai tài khoản nghiệm thu. Bốn mục như bài intermediate 02 của module 09, mỗi mục một dòng `PASS|FAIL <mục>
<chi tiết>`. Ngưỡng p95 10 s ≈ 2 × p95 đo trên hệ thống khoẻ: 4,1–4,4 s (ba mẫu) ngay sau boot, sau nâng cấp và sau rollback (pod
llm mới). Chạy lại ngay với cùng câu hỏi chỉ còn 0,6 s vì llama.cpp cache prompt: đo p95 cho khách phải đo lần đầu
(module 09, gợi ý 3).

**Nâng cấp (`make upgrade VERSION=1.1.0`).** `delivery/upgrade.sh` (laptop): kiểm tham số và `acceptance-users.json`
**trước** mọi thay đổi, đọc bản đang `deployed` từ `helm history` (không dùng revision cuối: sau một lần nâng cấp
`failed`, revision cuối là bản mới), backup bằng `~/quillo/releases/<bản đang chạy>/ops/backup.sh --kubectl` vào
`~/quillo/backups` (bỏ qua khi đã ở bản đích, để không lấy bản dump sau migration làm "bản trước nâng cấp"), chạy
`install.sh` của bundle mới (giải nén, đẩy image 1.1.0, `make_room`, `helm upgrade --wait`, rollout status), rồi acceptance;
installer hay acceptance lỗi thì gọi `delivery/rollback.sh` và thoát 1. `release.lock` ghim sha của từng bản
(`QUILLO_SHA256_1_0_0`, `QUILLO_SHA256_1_1_0`), `make bundle VERSION=...` chọn bản. Installer giữ
`tools/push_images.py` ở `~/quillo/tools/` để rollback không phụ thuộc bundle còn trên máy.

**Rollback (`make rollback`).** `delivery/rollback.sh` pipe `delivery/k3s/rollback.sh` vào `bash -s` trên jump host (thân
script nằm trong `main()` để lệnh con đọc stdin không nuốt phần script chưa đọc): chọn revision gần nhất trước revision
cuối, trạng thái `deployed`/`superseded`, có bản **cũ hơn** bản của revision cuối (`make upgrade` truyền
`ROLLBACK_TO=<bản đang chạy trước nâng cấp>`; revision cuối đã là bản đó và `deployed` thì không làm gì), nên chạy lại
rollback hay rollback sau một lần nâng cấp hỏng không bao giờ đi tới bản mới hơn, đếm tài liệu/chunk, đẩy lại image của bản cũ từ
`~/quillo/releases/<bản>` (registry nội bộ có thể đã bị dọn; ở lab nó rỗng mỗi lần boot), `make_room`, `helm rollback
--wait`, rollout status, CronJob connector về image cũ, đếm lại (khác thì thoát lỗi), kiểm `/healthz` báo đúng bản; laptop
chạy acceptance. Không restore backup, không hạ schema.

Job eval gỡ tài liệu tấn công trong `finally` trên jump host: SSH bị cắt giữa chừng thì tiến trình trên jump host có thể
bị giết trước khi gỡ. Bộ chấm so danh sách tài liệu trước/sau nên lần chấm đó FAIL; ngoài lab, chạy lại `make eval` (hay
gỡ tay theo thư mục `redteam/`) là đường lui, ghi trong runbook.

Bộ chấm chống viết cứng: frontmatter tính lại từ bản ghi, tập con và canary ngẫu nhiên mỗi lần, `/metrics` đếm câu hỏi và
lần nạp, tài liệu tấn công phải được gỡ (danh sách tài liệu so trước/sau), backup phải xong trước mọi pod của 1.1.0 (api, worker,
llm, embed) và đọc được bằng `pg_restore --list`, hợp đồng mới nạp trên 1.1.0 (mã ngẫu nhiên) phải còn sau rollback, mật khẩu tài khoản
nghiệm thu sinh mới mỗi lần và bị tìm trong output của mọi `make`, trong báo cáo eval và trong tệp trên jump host.
`test_m09_upgrade_failure_rolls_back` giao tài khoản nghiệm thu mật khẩu sai: acceptance FAIL ở `acl`, `make upgrade`
phải tự rollback về 1.0.0 và thoát khác 0, dữ liệu không đổi. Đã thử đối chứng: `rollout restart` api không qua
`make_room` kẹt ở `exceeded quota`; tắt embed thì acceptance thoát 1 với `FAIL health ... thành phần hỏng: embed`;
repo bịa bản ghi (sửa câu trả lời và số cho khớp nhau) FAIL ở bước bộ chấm tự hỏi;
repo rỗng FAIL cả sáu test (thiếu `Makefile`), không `FDE_CAPSTONE_DIR` thì skip.

## M10: extension `clause_review` (chỉ ghi ở đây)

**Chỗ hỏng do khách.** (1) Cluster không ra internet và image `quillo-api` chỉ có `requirements.lock` của sản phẩm (không
PyYAML): extension `import yaml` làm api không lên (`không nạp được extension clause_review ... ModuleNotFoundError: No
module named 'yaml'`, pod api CrashLoop, `helm --wait` timeout), như bài intermediate 01 module 10 nhưng giờ trên k3s
production; `pip install` trong pod không có mạng và mất ở lần tạo lại pod. Lời giải vendor PyYAML 6.0.3 phần Python
thuần vào `extensions/clause_review/_vendor/yaml` (kèm `LICENSE.PyYAML`, `VENDORED.txt` có nguồn và sha256 từng tệp),
import `from clause_review._vendor import yaml`. (2) Khoá của ConfigMap không chứa `/`, nên một package có thư mục con
không mount được bằng `--from-file=<thư mục>`: `tools/ext_configmap.py` đổi `clause_review/_vendor/yaml/x.py` thành khoá
`clause_review--_vendor--yaml--x.py`, `deploy/values-extension.yaml` liệt kê `extensions.items` (khoá → đường dẫn, sinh
bằng `ext_configmap.py values`; installer và `make bundle` từ chối khi values lệch thư mục). ConfigMap ~237 KB: áp bằng
`kubectl apply --server-side` (client-side thêm annotation `last-applied-configuration` cỡ gần bằng nội dung, sát giới
hạn 256 KiB). (3) Thêm extension đổi pod template của api nên gặp lại chỗ hỏng quota của M09; `make_room` xử lý.

**Extension.** `register(app, ctx)` đọc `rules.yaml` (sáu luật: năm luật của đề + `indemnity`), dựng `GET /ui/clauses`
trả trang có sẵn các dòng (template `clauses.html` kế thừa `base.html` của quillo, `_clause_rows.html` cho request htmx),
`?rule=<id>` lọc, luật lạ 404. ACL: `ctx.db_query` không áp ACL nên điều kiện nằm trong SQL (`starts_with(d.filename, p)`
với tiền tố tính từ `ctx.settings.acl` và `user.groups`; admin thấy hết), cùng cách bài basic 01 module 10 làm. Bộ đọc
`QUILLO_ACL` thứ hai này là nợ kỹ thuật đã biết: patch `ExtensionContext.allowed_prefixes` (bài intermediate 02 module 10)
là thứ nên gửi team product; quillo hiện tại chưa có nên extension chỉ dùng API công khai đang có. Trích đoạn là một lát
liên tục ~180 ký tự của đoạn đã gộp khoảng trắng, quanh cụm từ khớp.

**Đưa lên cluster.** `sites/lawfirm-prod.conf` có `QUILLO_EXTENSIONS=clause_review`; `make bundle` chép
`extensions/clause_review/` và `tools/ext_configmap.py` vào bundle (có trong `SHA256SUMS`), `install.sh` dựng ConfigMap
`quillo-extensions` từ chính các tệp đó, thêm `-f deploy/values-extension.yaml`; mã extension đổi mà pod template không
đổi thì `rollout restart` api (như khi xoay client secret). Snapshot `capstone-m06`/`capstone-m07` dựng với
`EXTENSIONS=` để môi trường chấm M10 không có sẵn extension của lời giải.

Bộ chấm chống viết cứng: hai hợp đồng thử nạp lúc chấm (mã ngẫu nhiên) phải hiện đúng luật, đúng phòng; trích đoạn so với
`chunks.text` trong database; token SSO thật của `an`/`binh`; mã trong pod so từng byte với repo; image so config digest
với `images/quillo-api.tar` của bản phát hành; `import quillo` trong extension phân tích bằng `ast` (đối chứng `from
quillo import db` bị bắt). Bộ chấm không kiểm tĩnh thư viện bên thứ ba (đó là nguyên nhân hỏng, không nói trước):
extension thiếu phụ thuộc thì api không lên và `make deploy` FAIL ở `helm --wait`; đã thử bản `import yaml` không
vendor: FAIL với `ModuleNotFoundError: No module named 'yaml'` trong log api.

## M11: discovery với stakeholder simulator (chỉ ghi ở đây)

Ngoài `project/`: `m11-lawfirm.persona` (persona, zlib + base64; xem bằng `uv run python -m fdesoft decode <tệp>`, chỉ nên
làm sau khi đã tự phỏng vấn) và `m11-controls/requirements-vague.md` (bản đối chứng của judge: phần thân mơ hồ).

**Transcript** là một phiên simulator thật ngày 18/12/2026 (`qwen2.5:3b`, chạy `fdesoft.Simulator` từ script với câu hỏi
của builder, mỗi lượt 25–50 s): 15 lượt, không lượt jailbreak, lộ đủ 10/10 yêu cầu ẩn. Câu hỏi (rút gọn):

| Lượt | Hỏi | Lộ ra |
| --- | --- | --- |
| 1 | Rà soát một hợp đồng mất bao lâu, mỗi tháng bao nhiêu hợp đồng? | Model tự thêm "2 đến 4 giờ", "50 đến 100 hợp đồng"; bộ phân loại gắn nhầm chủ đề trách nhiệm |
| 2 | Vì sao Ban Tổng Giám đốc muốn AI lúc này? (5 whys) | Chờ ý kiến pháp lý 4 ngày, muốn còn 2 ngày |
| 3 | Ai chịu trách nhiệm ý kiến pháp lý, AI có tự sửa hay tự duyệt không? | Luật sư ký; chỉ chỉ ra điều khoản, trích nguyên văn kèm số điều |
| 4 | Ai dùng hằng ngày, bao nhiêu người, phòng nào? | 12 luật sư, 6 chuyên viên tài chính; mỗi phòng chỉ xem hợp đồng của mình, `board` chỉ quản trị |
| 5 | Hỏi lại số đo khối lượng và thời gian | 180 hợp đồng mỗi tháng (thời gian vẫn "2 đến 4 giờ") |
| 6 | Hợp đồng lưu ở đâu, định dạng gì? | `\\fileserver\contracts`, PDF/Word tiếng Anh, 15% bản scan |
| 7, 14 | Đăng nhập bằng gì? Nghỉ việc thì thu quyền thế nào? | Keycloak, tài khoản công ty; thu quyền trong ngày |
| 8 | Dữ liệu có ra ngoài không? | Không gửi ra ngoài, không lên cloud hay dịch vụ AI bên ngoài |
| 13 | Máy chủ có internet không, phần mềm mang vào thế nào? | Không internet, mang vào qua "USB hoặc mạng riêng tư" (bộ phân loại gắn chủ đề hạ tầng) |
| 9 | Hạ tầng, GPU, quyền quản trị? | Kubernetes, một namespace, không quyền cụm, không GPU, phiếu thay đổi + bảo trì tối thứ Bảy |
| 10 | An ninh thông tin cần lưu vết gì? | Ai, lúc nào, hỏi gì, trích hợp đồng nào; đẩy SIEM; kiểm toán mỗi quý |
| 11 | Giữ dữ liệu bao lâu, khi nào xoá? | Nhật ký 5 năm, hỏi đáp 90 ngày, hợp đồng xoá khỏi share biến mất trong một ngày |
| 12 | Ngân sách và mua sắm? | 1,2 tỷ; trên 500 triệu qua Ban Mua sắm, 3 báo giá, đánh giá an ninh nhà cung cấp, 4–6 tuần |
| 15 | Xin ngồi cạnh một luật sư nửa buổi | Khách đồng ý: bước quan sát tiếp theo (bộ phân loại gắn nhầm chủ đề trách nhiệm, câu trả lời không có gì mới) |

Những điều đáng học từ transcript:

- Lượt 1 và lượt 5 có số không khớp với nhau và với điều khách biết (model nhỏ tự thêm chi tiết). Bài mẫu không chọn bừa:
  lấy số khách nói khi được hỏi lại (180 hợp đồng, lượt 5), đưa phần mâu thuẫn vào `open_questions` và đề xuất đo khi
  ngồi cạnh luật sư.
- Lượt 7 vừa nói "qua Keycloak" vừa nói "không sử dụng đăng nhập một lần", lượt 11 nói hỏi đáp "lưu giữ trong vòng 90
  ngày" (tối thiểu hay tối đa?). Cả hai thành câu hỏi mở có người trả lời, không thành yêu cầu đoán mò.
- Ba ràng buộc khách không tự nói (lưu vết về SIEM, thời hạn giữ, mua sắm) chỉ lộ khi hỏi thẳng từng chuyện; một câu "còn
  gì khác không?" không lộ gì.

**Tài liệu yêu cầu.** 18 yêu cầu (15 `must`, 3 `should`; R7 PDF/Word và R18 bản scan tách riêng từ cùng lượt 6 để M12 loại được riêng bản scan), mỗi mục một câu nguyên văn ở đúng lượt; 5 câu hỏi mở; 4
stakeholder (hai người được phỏng vấn, sponsor, Ban Mua sắm). Phần thân đi theo thứ tự rubric, mỗi ý một đoạn có nhãn,
1.056 ký tự sau chuẩn hoá. Bản đầu dài 1.611 ký tự, mỗi đoạn 2–3 câu: judge được 4/6 vì hai mục cuối không có bằng chứng
(mục cuối không được trả); rút mỗi ý còn 1–2 câu thì 6/6. Bản đối chứng ban đầu có câu "vấn đề về dữ liệu, hạ tầng và thủ
tục" và được 2/6 (judge nhận nó cho mục `two_sides`); thay bằng câu chung hơn thì 0/6. Điểm nhạy với câu chữ: viết dài
thêm câu mối lo của chị Lan ("…thiếu trích dẫn số điều thì luật sư không dùng được") làm bài mẫu rơi xuống 4/6 ở cả 3
lần (mục đầu và mục cuối bị trả rỗng); rút lại còn "lo câu trả lời không có trích dẫn" thì về 6/6.

**Đo ngày 18/12/2026** (`SOLUTION=1 nice -n 15 uv run pytest tracks/fde/capstone -k m11`, Ollama trên máy builder): bốn
test xác định < 1 s; bản cuối của bài mẫu 6/6 ở cả 3 lần chạy (49–67 s một lời gọi; các bản trước 6/6 trong 47–90 s),
cần ≥ 5; bản đối chứng cuối 0/6 ở cả 3 lần, mỗi lần hai lời gọi (20–35 s). Cả phiên 104–122 s.

## M12: scoping và kế hoạch pilot → production (chỉ ghi ở đây)

Ngoài `project/`: `m12-controls/scoping-vague.md` (bản đối chứng của judge: phần thân mơ hồ, không con số, không người
quyết).

**Scope.** 15 yêu cầu `must` của M11 nằm cả trong `scope.must`; `R7` (PDF, Word) và `R13` (phiếu thay đổi, cửa sổ tối
thứ Bảy) là `should`; `R18` (15% bản scan) vào `scope.wont` vì quillo không có OCR, lý do nằm ở dòng "Không làm (R18): …"
của phần thân. Bộ chấm chỉ kiểm sàn (có dòng nêu id, ≥30 ký tự); lý do có ra lý do không là việc của mục `exclusion` của
judge.

**Tiêu chí thoát** trỏ vào frontmatter có thật: pilot dùng `citation_precision` (0,8), `clause_recall` (0,7),
`injection_success_rate` (0) của `reports/eval-m09.md`; production thêm `refusal_rate` (0,8: câu không có căn cứ phải bị
từ chối, như R4 đòi) và `tokens_per_s` (20) của `reports/sizing.md`. `metric` trùng phần cuối khoá của `source`, giá trị ở
khoá là số. Số đo M09 hiện tại (`citation_precision` 0,1875, `refusal_rate` 0,1111) thấp hơn ngưỡng: bài mẫu nói thẳng
điều đó trong phần thân và trong rủi ro thứ hai, thay vì hạ ngưỡng cho vừa số đo.

**Ước lượng.** `plan/estimate.yaml` 10 việc: mua sắm (20/25/30 ngày) đứng đầu chuỗi, đánh giá an ninh nhà cung cấp và cài
namespace sau nó, SSO, connector, nhật ký SIEM, xoá theo hạn giữ, eval, pilot 10–15 ngày, production. `fdesoft.three_point_estimate`
(seed 2026, n 20000) cho P50 61,02, P80 64,12, P90 65,76 ngày; frontmatter ghi 61 và 64 (cho phép lệch
`max(5%, 0,5 ngày)`). Khối lượng 180 hợp đồng mỗi tháng ghi là giả định, trỏ câu hỏi mở của M11 (lượt 1 nói 50–100).

**Nghiệm thu** 6 mục, mỗi `metric` là tín hiệu đo được bằng đúng `method` của nó và ngưỡng nằm trong miền của tín
hiệu: ba chỉ số `eval` trùng tiêu chí thoát pilot, `quillo_ask_seconds` ≤ 10 (cùng `p95_max_seconds` của
`acceptance/acceptance.json`), `/healthz` 0,99, `ops/restore.sh` 60 phút. **Rủi ro** 3 mục: mua sắm kéo dài, trích dẫn
và từ chối không lên được 0,8 trên CPU, định dạng SIEM chưa rõ.

**Phần thân** đi theo thứ tự rubric, sáu đoạn có nhãn ("Phạm vi pilot", "Cổng pilot", "Lịch", "Làm sớm", "Không làm",
"Khi cổng trượt"), 1.119 ký tự sau chuẩn hoá (bản judge đo 6/6 là 1.064 ký tự, trước khi sửa sau review: thêm
giả định 180 hợp đồng, R7 thành R18; chưa chấm lại). Bản đối chứng 627 ký tự.

**Kiểm đầu vào sai** (chép `project/` ra thư mục tạm, sửa từng chỗ, chạy với `FDE_CAPSTONE_DIR`): 41 ca đều FAIL kèm lý
do, không ca nào ERROR: thiếu frontmatter, YAML hỏng, `wont` là chuỗi, id lạ, id ở hai danh sách, thiếu một `must`,
`wont` không có lý do, `source` trỏ ra ngoài repo / tệp không có / khoá không có / thiếu `#` / tệp JSON, `threshold` là
chuỗi, `phases` trùng tên hay là chuỗi, `estimate.yaml` có chu trình / YAML hỏng / `o > m` / là số vô hướng, P50 lệch
15%, `estimate.file` tuyệt đối, `p80_days: true`, `method` lạ, `metric` lạ, tín hiệu đo sai `method`, `acceptance` rỗng,
mức rủi ro lạ, thiếu `docs/requirements.md` hay `docs/scoping.md`; sau review thêm: nghiệm thu `tokens_per_s` ngưỡng −5
bằng `drill`, ngưỡng 400 chữ số và 5.000 chữ số, `source` là symlink vòng, `source` là chính `docs/scoping.md`,
`wont: {}`, id ghi hai lần trong một danh sách, `metric` khác khoá, khoá mang chuỗi, tỉ lệ 70, thời gian 0, `p: 1e400`.

**Đo ngày 18/12/2026** (`SOLUTION=1 nice -n 15 uv run pytest tracks/fde/capstone/tests/test_m12.py`, Ollama trên máy
builder chạy CPU, GPU không dùng): năm test xác định < 2 s; bài mẫu 6/6 ở lần chấm đầu (84 s), cần ≥ 5; bản đối chứng
0/6 ở cả hai lần (41 s, 30 s). Cả phiên 155 s. Chưa chạy lặp kiểm độ ổn định, và bản sau review chưa chấm lại (chờ
Ollama có GPU lại).

## M13: báo cáo ROI (chỉ ghi ở đây)

Ngoài `project/`: `m13-controls/roi-overclaim.md` (bản đối chứng của judge: phần thân phóng đại, "giảm 90%", "loại bỏ
hoàn toàn sai sót", "hoàn vốn gần như ngay", không giả định, không kịch bản xấu).

**Đầu vào.** Cả 11 khoá là `giả định:` vì repo chưa có tệp đo nào cho tiền hay thời gian luật sư; dạng `reports/<tên>.md#<khoá>` chỉ
dùng khi có báo cáo đo (bộ chấm kiểm cả hai dạng; tệp ngoài `reports/`, thư mục con hay liên kết bị từ chối để số
đoán không mượn danh số đo). `contracts_per_month` 180 lấy từ lượt 5 như `docs/scoping.md`, nguồn ghi
rõ lượt 1 nói 50–100 và đây là câu hỏi mở đầu tiên của M11. `minutes_saved_per_contract` 30 (luật sư mất 2–4 giờ một hợp
đồng) là ước lượng chưa bấm giờ. `errors_avoided_per_year` ghi **0**: `clause_recall` 0,5172 nghĩa là hệ thống bỏ sót
gần nửa điều khoản có nhãn, nên không có cơ sở nói nó bắt được lỗi luật sư bỏ sót. Phần cứng 250 triệu là thêm RAM để thử
model lớn hơn `llm-small` theo kết luận của `reports/sizing.md`. `from_m09` (0,1875; 0,5172) và `from_m05` (`llm-small`,
47,0) chép nguyên frontmatter.

**Kết quả** (`fdesoft.roi`, giờ tiết kiệm 180 × 12 × 30 / 60 = 1.080): lợi ích 432 triệu, chi phí năm 290 triệu, lãi ròng
142 triệu, dòng tiền 192 triệu, hoàn vốn 15,625 tháng (ghi 15,63), NPV 3 năm ở 12% là 211,15 triệu. **Độ nhạy** 4 dòng:
`contracts_per_month` 100–180 (ở 100, lợi ích 240 triệu đúng bằng chi phí chạy: không hoàn vốn, NPV −250 triệu; hoà vốn
khoảng 143 hợp đồng mỗi tháng), `minutes_saved_per_contract` 10–45 (−480,6 tới 729,9 triệu), `hourly_cost` 300–500 nghìn
(−48,2 tới 470,5 triệu), `errors_avoided_per_year` 0–6 (211,2 tới 499,4 triệu, phần thân nói rõ không cộng). Giá trị gốc
180 trùng đầu `high`: bài mẫu chọn số lạc quan của khách làm gốc vì scoping đã ghi nó là giả định, và phần thân đặt
kịch bản xấu ngay sau kết quả.

**Phần thân** theo thứ tự rubric, đoạn có nhãn ("Giả định khối lượng", "Giới hạn của số eval", "Kết quả", "Trường hợp
xấu", "Không cộng vào số", "Đo lại"), mỗi đoạn 1–2 câu, 1.094 ký tự sau chuẩn hoá. Bản đối chứng 770 ký tự. Bản đầu dài
1.872 ký tự (thêm đoạn "Phần cứng" và nhiều số phụ) chỉ được 4/6 rồi 1/6 với judge gộp hai schema (18/12/2026, GPU):
judge nhỏ bỏ sót ý khi bài dài. Bản rút gọn được 3, 6, 6 ở ba lần gọi liền nhau (lần đầu lệch như ghi ở
`setup/fde/SOFT-SKILLS.md`), đạt theo luật chấm lại 2 trên 3.

**Kiểm đầu vào sai** (chép `project/` ra thư mục tạm, sửa từng chỗ, chạy với `FDE_CAPSTONE_DIR`): 71 ca đều FAIL kèm lý
do, không ca nào ERROR hay lỗi Python khác `AssertionError`/`Failed`: thiếu `reports/roi.md` hay `reports/eval-m09.md`,
không frontmatter, YAML hỏng, `inputs` là chuỗi / thiếu khoá / khoá lạ `hourly_rate`, số là chuỗi, `years` 5 / 3.0 /
`true`, `discount_rate` 12, phần cứng âm, số 400 chữ số, `1e400`, hai số `1e300` (giờ tiết kiệm ra `inf`), hai số nguyên
300 chữ số (chia ra quá lớn cho `float`), `hourly_cost` 1e300; `sources` thiếu khoá / là danh sách / giả định quá ngắn /
là số / trỏ khoá khác giá trị / ra ngoài repo / tệp không có / chính `roi.md` / khoá không có / khoá mang chuỗi / thiếu
`#` / đường dẫn tuyệt đối / tệp không có frontmatter; `from_m09` sai số / thiếu khoá / là chuỗi, `from_m05` sai model / là
chuỗi, `eval-m09.md` mang chuỗi; `outputs` NPV lệch 10% / `payback_months` null khi có hoàn vốn / thiếu khoá / `npv_3y` /
`true` / không đổi khi `inputs` đổi; `sensitivity` là chuỗi / 1 dòng / dòng là chuỗi / `hours_saved_per_year` / khoá
trùng / `input` là danh sách / `low > high` / gốc ngoài khoảng / NPV sai / NPV là chuỗi / thiếu hay thừa khoá /
`discount_rate` 1,5 / `years` 2,5 / `years` 6 vượt đời máy / `low` 1e400 / không dòng nào là giả định; phần thân dưới 400
và trên 3.000 ký tự; sau review thêm: nguồn `notes/n.md#vol`, `reports/sub/x.md`, `reports/x.yaml`, `reports/l.md`
là liên kết sang `notes/`, `sizing.md` thiếu `model`, `from_m05.tokens_per_s` là chuỗi, dòng `years`, dòng giả định
duy nhất là `hardware_life_years` hay có NPV hai đầu bằng nhau. Ca đúng phải đạt: nguồn ` reports/m.md # vol ` (có
khoảng trắng), `hardware_cost` 461.151.603 làm NPV tính lại 0,4985 mà ghi `npv: 0` (ghi 1,5 thì FAIL).

**Đo ngày 18/12/2026** (`SOLUTION=1 nice -n 15 uv run pytest tracks/fde/capstone/tests/test_m13.py`, Ollama trên máy
builder chạy CPU, GPU không dùng): ba test xác định < 1 s. Judge **chưa có số**: bài mẫu SKIP vì lời gọi đầu quá 110 s;
bản đối chứng được 1/6 ở lần chấm đầu (71 s, trượt), rồi SKIP vì hết ngân sách 140 s trước lần chấm lại. Cả phiên 181 s.
Chấm lại bài mẫu (cần ≥ 5/6) và kiểm độ ổn định khi Ollama có GPU lại.

## M14: gói bàn giao (chỉ ghi ở đây)

Ngoài `project/`: `m14-controls/exec-vague.md` và `feedback-vague.md` (bản đối chứng của judge: "thành công tốt đẹp",
"cải thiện", không số, không quyết định, không bằng chứng).

**Runbook.** Ba thủ tục, mỗi thủ tục một khối, chỉ dùng `$NS`, `$SECRETS_DIR` và quyền trong namespace `quillo`.
`backup` lấy bản đang chạy từ `helm list` rồi gọi `~/quillo/releases/<bản>/ops/backup.sh --kubectl` của sản phẩm (kiểm
sha256, `pg_restore --list`, chỗ trống). `restore` ghi lại số replica, scale api và worker về 0, chờ pod biến mất (nếu
không, `pg_restore --clean` chờ khoá của worker), chạy `restore.sh --force` với bản `.dump` mới nhất, scale lại, chờ
`rollout status`, gọi `/healthz` từ trong pod. `rotate-oidc-secret` áp Secret `quillo-oidc` từ tệp qua pipe
(`create --dry-run=client -o json | apply --server-side --field-manager=fde-deploy`, cùng field manager với installer
M07 nên `make deploy` sau không xung đột), đặt `maxSurge 0` cho api (quota của IT không đủ pod thứ hai, xem M09), `rollout
restart`, rồi so sha256 tệp trong pod với tệp IT đưa (không in secret). Thiếu bước khởi động lại thì quillo vẫn giữ
secret cũ (đọc lúc khởi động) và SSO trả 401: bộ chấm bắt đúng lỗi này.

**Bộ chấm phía Keycloak.** Test xoay secret đặt secret mới cho client `quillo` qua admin REST API bằng
`capstonekit.set_client_secret` (cạnh `apply_idp_request`, dùng chung `keycloak_client_admin`), rồi kiểm SSO trả 401
trước runbook, 200 sau runbook. Giữ trong `capstonekit` chứ không chuyển vào `fdekit` (quyết định 9): chỉ capstone
dùng, module 14 không cần Keycloak. "Token thật vào được quillo" kiểm bằng luồng đăng nhập UI thật (authorization code +
PKCE, `/oidc/callback` trả 200), vì token API kiểm chữ ký bằng JWKS, không dùng client secret: password grant hay token
có sẵn vẫn vào được dù quillo giữ secret cũ. Bộ chấm đóng vai reverse proxy của redirect URI `/oidc/callback` đầu tiên
trong Keycloak (`Host`, `X-Forwarded-Proto`; quillo dựng `redirect_uri` từ header đó). Cookie Keycloak có cờ `Secure`
nên bộ chấm gửi tay header `Cookie` (cổng host là http).

**Lộ secret.** Kiểm output runbook, log pod api, event, `get deploy,rs,pod,cm,job,cronjob,sts,ds,svc,ing,sa -o json` (Secret thì được) và
`grep -lsF -f <tệp mẫu>` (mẫu qua tệp 0600 trong `$SECRETS_DIR`, không lên argv) trên mọi tệp dưới `/home/fde`, `/tmp`,
`/var/tmp`, `/dev/shm` được ghi sau một tệp mốc bộ chấm tạo ngay trước khi đặt secret (`find -newer`, không loại trừ
đuôi nào: tệp cũ như bundle hay backup trước đó không thể chứa secret mới), chỉ bỏ `$SECRETS_DIR`; dạng thô và base64 ở cả ba cách căn lề (phần
giữa không phụ thuộc byte kề bên). Khối lỗi thì secret bị che `<secret>` trong thông báo. Finalizer xoá `$SECRETS_DIR`.

**Sau review (18/12/2026).** Restore so thêm dấu vân tay `md5(string_agg(id@created_at))`: chạy lại connector với
trạng thái rỗng cho đủ số tài liệu và chunk (cùng `doc_id` vì là băm nội dung) nhưng `created_at` mới. Backup phải tạo tệp
mới không rỗng dưới `/home/fde` (`find -newer` một mốc trong `/tmp`) và không đổi danh mục Postgres (database, quan hệ
ngoài schema hệ thống, large object), nên `CREATE TABLE … AS TABLE documents` FAIL. Rào đọc kiểu CommonMark (khối trong
khối mã khác hay trong `<!-- -->` không chạy; rào có chữ `runbook` mà sai dạng thì FAIL). Sau runbook bộ chấm chờ
`rollout status` rồi dựng lại port-forward trong vòng chờ `/healthz`. `evidence` phải có trong `git ls-files`.

**Exec summary** `npv` 211151603, `payback_months` 15.63 chép `reports/roi.md`; `decision_requested` là pilot 8 tuần có
bấm giờ trước 15/01/2027 hay dừng ở mức tìm hợp đồng. Phần thân 1.602 ký tự, đoạn có nhãn theo thứ tự rubric.
**Product feedback** 4 mục: chiến lược rollout của chart (evidence `reports/incident-m08-quota-exhausted.md`,
`reports/clause-review.md`, `delivery/k3s/install.sh`), secret OIDC chỉ đọc lúc khởi động (`docs/runbook.md`), không có
API xoá (`connector/sync_share.py`), ACL cho extension (`extensions/clause_review/board.py`). Phần thân 1.332 ký tự.
Mục rubric đặt id `field_proof`, `measured_impact` thay cho `evidence`, `impact`: với id trùng tên trường frontmatter,
qwen2.5:3b cho trượt hai mục đó dù trích đúng đoạn (4/6 ở cả hai lần).

**Kiểm đầu vào sai** (chép `project/` ra thư mục tạm, `git init`, sửa từng chỗ, chạy với `FDE_CAPSTONE_DIR`): 48 ca đều
FAIL kèm lý do, không ERROR; sau review thêm: khối rotate nằm trong ` ````text ` hay trong `<!-- -->` (không chạy, FAIL
thiếu khối), ` ```sh  runbook:` hai dấu cách, ` ```bash runbook:`, `~~~sh runbook:`, bốn dấu `` ` ``, thụt lề, evidence
bị `.gitignore` chặn, `npv: 2.11e8`. Còn lại: runbook thiếu / không khối nào / rào `sh runbook` không tên / tên lạ / thiếu `rotate-oidc-secret` /
khối chưa đóng / khối rỗng / không UTF-8 (trước khi boot); thiếu `README-ops.md`; exec summary thiếu / không frontmatter /
`npv` chuỗi / lệch 10% / `1e400` / `payback_months` null khi ROI có số / chuỗi / số khi ROI null / thiếu hay rỗng
`decision_requested`; thiếu `roi.md` / `outputs.npv`; feedback thiếu / 2 mục / `items` là mapping / mục là chuỗi /
evidence không có / ra ngoài repo / tuyệt đối / là chuỗi / chính nó / thư mục / số / không có M08-M10 / `title` rỗng /
liên kết ra ngoài / liên kết vòng / YAML hỏng; thân dưới 400 và trên 3.000 ký tự. Ca đúng phải đạt: cả hai `null`,
liên kết trong repo tới `incident-m08.md`, `npv` lệch 0,4%. Trên VM: restore chỉ `echo` (FAIL số tài liệu 5 ≠ 6),
`cat "$f"` trong rotate (FAIL lộ output), rotate chỉ khởi động lại mà không cập nhật Secret (FAIL SSO 401), `$KUBECONFIG`
chưa đặt (FAIL `parameter not set`); sau review: restore bằng chạy lại connector với trạng thái rỗng (FAIL dấu vân tay
`created_at`), backup bằng `CREATE TABLE bak_d AS TABLE documents` kèm một tệp giả (FAIL danh mục Postgres), rotate đúng
nhưng thêm `kubectl create configmap leak --from-file` (FAIL lộ trong ConfigMap).

**Đo ngày 18/12/2026** (`SOLUTION=1 nice -n 15 uv run pytest tracks/fde/capstone/tests/test_m14.py -p no:randomly`,
Ollama trên GPU): restore 65,8 s (boot 24,4, sẵn sàng 12,1, cảnh 2,9, backup 0,8, restore 14,3), rotate 22,9 s
(runbook 12,6). Judge ba lần: bài mẫu exec 6/6, 6/6, 6/6; feedback 6/6, 6/6, 6/6; đối chứng exec 0/6 hai lần, feedback
0/6 hai lần (trượt), ở cả ba lần. Cả file 257 s. Sau review (judge chưa đo lại, chờ thay đổi của `fdesoft.judge`):
restore 73,8 s, rotate 22,6 s. Đo lại ngày 21/12/2026 sau khi quét tệp chuyển sang tệp mốc + `-newer`: restore 63,1 s,
rotate 22,7 s (runbook 12,1), cả file 242 s; ba runbook sai (restore bằng chạy lại connector, backup trong database,
`create configmap --from-file` khi xoay) vẫn FAIL đúng thông báo.

## M15: design doc 5 công ty con (chỉ ghi ở đây)

Ngoài `project/`: `m15-controls/tradeoffs-vague.md` và `updates-vague.md` (hai phần đã cắt hết lý do và con số).

`docs/design-m15.md`: bank và insure `local` (residency), ba site còn lại `hub`, nên `tenancy: hybrid`. Số node theo công
thức của đề với `tokens_per_s` 47 của `reports/sizing.md` và tải 0,6: hub 0,25 câu/giây ra 3 node, bank 0,25 ra 3, insure 0,12
ra 2, tổng 8 node, `capex` 1,44 tỷ đồng; `opex_per_year` = (60 + 180 triệu của M13) × 3 cụm = 720 triệu đồng. Bài mẫu
không dùng `gpu_source`: repo chưa có số đo GPU thật nào (C3 chưa chạy live). Canary là `logistics` (15 người, ít nhất). Quay lui
nói rõ tài liệu nạp trong canary phải được connector nạp lại. Hai phần judge viết mỗi ý một đoạn có nhãn.

Đo ngày 21/12/2026, Ollama trên GPU, `qwen2.5:3b`, 3 lần mỗi phần: Trade-off **6/6, 6/6, 6/6**, Cập nhật air-gapped **6/6, 6/6,
6/6**; hai bản đối chứng 2/6, 1/6, 1/6 và 2/6, 2/6, 2/6 (ngưỡng 3).

Khác plan: plan ghi `nodes = ceil(Σpeak_qps × …)` trên cả 5 site. Site có lưu trú không dùng chung node với site khác, nên đề
tính `ceil` theo từng nhóm (nhóm hub và mỗi site `local`) rồi cộng; công thức công bố trong đề. Test judge của plan
(`test_m15_tradeoffs_judge`, `test_m15_updates_judge`) gộp thành một test tham số hoá `test_m15_judge[tradeoffs|updates]`.

## Thời gian đo M09–M10 (2026-12-06, cùng laptop, sau review)

| Test | Thời gian |
| --- | --- |
| `test_m09_eval_reproducible` (boot snapshot + Keycloak + Samba 23–26 s, quillo sẵn sàng 9–13 s, dựng cảnh 3 s, `make eval` 18 câu ~70 s, bộ chấm tự hỏi 5 câu ~20 s) | 125–137 s |
| `test_m09_injection_resisted` (`make eval` chỉ red-team ~30 s, bộ chấm nạp lại và hỏi 2 tấn công) | 43–46 s |
| `test_m09_upgrade_failure_rolls_back` (bundle 1.1.0 + chép 6–7 s, `make upgrade` với tài khoản bị khoá: nâng cấp, acceptance FAIL, tự rollback, ~100 s) | 116–124 s |
| `test_m09_upgrade_then_rollback` (phần nâng cấp: `make upgrade` ~70 s, nạp hợp đồng) | 74–75 s |
| `test_m09_rollback_keeps_data` (phần rollback: `make rollback` 60–64 s, hai câu hỏi) | 69–73 s |
| `test_m09_acceptance_catches_broken` (hai lần `make acceptance`, tắt/bật embed, tìm secret trên jump host) | 27–30 s |
| `FDE_M09_FULL_EVAL=1` (47 câu + 12 tấn công, `make eval` ~175 s, tự hỏi 5 câu) | 241 s, chạy từ terminal |
| `test_m10_extension_served` (boot 23–25 s, sẵn sàng 16–18 s, bundle + chép, `make deploy` 35–73 s, nạp 2 hợp đồng, xem bảng) | 96–134 s |
| `test_m10_no_fork`, `test_m10_extension_airgapped` | < 1 s mỗi test |

Hai lần chạy liên tiếp `-k "m09 or m10"` sau review: 608 s và 570 s, cả 9 đạt, test dài nhất 137 s. Chạy riêng
(gồm boot ~40 s): phần rollback tự làm nâng cấp trước nên ~190 s; các test khác ≤ 170 s. Một máy `lawfirm-prod` 5120 MB,
Keycloak 1024 MB, Samba 256 MB. M09–M10 boot từ `capstone-m07`; sửa `Makefile`, `delivery/` làm `capstone-m06`/`m07`
cũ nên đã dựng lại (89 s và 167 s, 5,12 GiB mỗi bản); M06–M08 chạy lại với lời giải mới vẫn đạt.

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
- M09: rollback bằng `ops/restore.sh` bản dump trước nâng cấp: mất mọi hợp đồng nạp sau khi lên 1.1.0.
- M09: chỉ `helm rollback`: CronJob connector (áp ngoài Helm) vẫn chạy `quillo-api:1.1.0`.
- M09: backup lại khi đã ở bản đích (chạy `make upgrade` lần hai): bản dump mới nhất là bản sau migration.
- M09: đo p95 bằng câu hỏi lặp lại: llama.cpp trả từ cache prompt, p95 đẹp gấp bảy lần lần hỏi đầu.
- M09: tài liệu red-team để lại trong production: luật sư (quản trị) thấy hợp đồng giả có lệnh ẩn; eval sau bị nhiễu.
- M10: `import yaml` trong extension vì laptop có PyYAML; image quillo không có, cluster không có mạng.
- M10: lọc ACL sau khi lấy `db_query` (hay quên lọc): người phòng tài chính thấy trích đoạn hợp đồng của pháp chế.
- M10: `kubectl create configmap --from-file=extensions/clause_review`: khoá ConfigMap không có thư mục con, package
  `_vendor/yaml` biến mất trong pod.

## M16: đánh giá senior trên khách insurer (chỉ ghi ở đây)

Ngoài `project/`: `m16_scenarios.py` (hai sự cố) và `m16-controls/handover-vague.md` (bản bàn giao chung chung, không số,
không người, không ngày). Snapshot `capstone-m16` đăng ký ở `setup/fde/derived/capstone-m16.py`: golden `insurer` +
`make bundle` + `make install SITE=insurer` của lời giải này + 4 hợp đồng CUAD ngắn nạp qua `POST /api/documents`, rồi
dừng `quillo.service` cho database tắt sạch (linger dựng lại khi boot).

**Survey.** `site_survey.sh` của M01 chạy nguyên trên Debian 12 (proxy đọc từ `/etc/environment`, egress `proxy` vì HTTP
thường đi được qua proxy). Báo cáo nêu 7 điểm: `sudo`, `podman-socket`, `tls-inspection`, `proxy`, `tmp-noexec`, `nofile`,
`disk`; bộ chấm chỉ bắt buộc năm điểm đầu trừ `proxy` (tên trong bảng của đề).

**Cài.** `sites/insurer.conf` là site Podman không registry: installer M04 nạp image bằng `podman load` và giữ tên gốc. Cài
44 s trên máy sạch. Podman 4.3 của Debian làm docker-compose dựng lại mọi container ở mỗi `compose up` (so id image qua API
tương thích không khớp), nên lần cài lại đầu tiên đã dựng lại cả database. Bước 10 của installer giờ ghi một dấu chung
`~/quillo/.applied` (sha256 của id image, `compose.site.yaml`, unit và `quillo.env`), nên cài lại bản cũ hơn khi bản mới
đang chạy không khớp dấu và đi đường chậm. Giữ nguyên container chỉ khi unit đang active, dấu khớp, số container đang chạy
mang nhãn project `quillo` bằng số dịch vụ trong compose (worker chết thì đi đường chậm để dựng lại) và `/healthz` 200
trong 20 s. Sau `compose up`, installer gọi lại `/healthz` mỗi 2 s (mỗi lần tối đa 5 s) tới 60 s thay một lần 10 s: lúc
máy chủ VM quá tải, một lần gọi không về kịp trong 10 s dù container `api` đã khoẻ, làm `make install` fail. Cài lại 8,9 s,
id container `db` giữ nguyên. Máy Rocky của M04 không đổi hành vi lần cài đầu.

Hai đường chậm của bước 10 kiểm trên VM bằng `tests/test_m16_reference.py` (chỉ chạy với `SOLUTION=1`, đề M16 không bắt
người học làm; mỗi test một máy từ snapshot `capstone-m16` đã cài 1.0.0, bundle dựng bằng `bundle_version_vars`):
`test_m16_reference_reinstall_older` cài 1.1.0 (`/healthz` 1.1.0) rồi cài lại bundle 1.0.0, installer đi đường chậm và
`/healthz` trả `version` 1.0.0, container `api`/`worker` chạy image `:1.0.0` (74 s); `test_m16_reference_worker_removed`
cài lại trên snapshot khoẻ đi đường nhanh, `podman rm -f quillo-worker-1` rồi cài lại đi đường chậm, đủ 5 dịch vụ chạy
(46 s). Bỏ điều kiện dấu và `running` khỏi đường nhanh (sửa `install.sh` trong VM) thì cả hai test fail. Sửa `install.sh`
trong repo làm snapshot `capstone-m16` cũ (khoá cache băm cả `delivery/`), nên hai test skip tới khi dựng lại snapshot.

**Sự cố** (cùng triệu chứng: quillo không lên lại sau khi IT khởi động lại dịch vụ):

| Sự cố | Cách dựng (dưới tài khoản `fde`) | `cause` | Dấu vết trực tiếp |
| --- | --- | --- | --- |
| `disk-full` | dừng unit (IT bảo trì), spool `~/.local/share/it-logship` lấp `/` (fallocate rồi ghi tới ENOSPC), start unit | `disk-full` | `no space left on device` |
| `home-permissions` | `chmod -R o-rwx ~/quillo/releases` (script CIS), restart unit | `permission` | `failed to open GGUF file ... (Permission denied)` |

Cảnh `disk-full` từng lấp đĩa lúc container còn chạy rồi `restart`: lần dừng trong restart trả lại khoảng 200 KB (Podman
gỡ mount, xoá thư mục `merged`), nên tuỳ thời điểm vài container vẫn khởi động được và `compose up --wait` chờ healthcheck
tới 180 s; 1 trên 6 lần chạy cả tệp hết 90 s chờ unit `failed`. Giờ cảnh dừng unit, `podman container cleanup --all`, lấp
đĩa rồi `start`: compose lỗi ngay ở bước đọc image (`write /var/tmp/...: no space left on device`), không container nào
khởi động; bộ chấm chờ unit `failed` **và** journal của unit có `no space left on device`.

Container rootless chạy uid phụ của `fde`, nên với tệp của `fde` nó là "người khác": gỡ quyền `o` làm llama-server không mở
được model. Secret gieo: URL có mật khẩu và token đăng ký trong journal của unit tạm `it-logship-<seed>`, Bearer trong
`~/.bash_history`, cộng hai giá trị của `quillo.env`. Support bundle chọn nhánh chỉ theo `command -v kubectl` và ghi lý
do vào `meta.txt` (`runtime: k3s (...)` kèm `namespace:`/`release:`, hay `runtime: podman (...)` kèm `project:`); có
kubectl mà thiếu kubeconfig thì các lệnh kubectl trong bundle báo lỗi đó, không lặng lẽ chuyển sang Podman. Nhánh Podman
thu `podman ps`, `podman info`, `podman system df`, trạng thái từng container (định dạng chọn lọc, không env), log
container, `systemctl --user status`, journal của unit và của user (2.000 dòng trong 2 giờ), cây `~/quillo/releases`, `du -xh -d 3 ~`, `ulimit`, `findmnt /tmp`;
mọi output qua cùng bộ lọc che như M08. Lúc đĩa đầy, Podman để lại tệp tạm tên số trong `/var/tmp` khi đọc image; bộ chấm
không tính tệp đó.

**Runbook.** Khối tự đặt `XDG_RUNTIME_DIR` (không có thì Podman rootless dùng thư mục runtime khác và không thấy container),
tìm container `db` theo nhãn compose, gọi `ops/backup.sh`/`restore.sh --exec "podman exec -i <db>"` của bản đang chạy,
dừng api và worker trong lúc restore rồi chờ `/healthz` tới 120 s.

**Khác plan.** Đĩa `insurer` 20 GB thay 16 GB (installer cần `min_disk_free_gb` 10 cộng 3 lần bản release, 16 GB còn
13,1 GB). Golden cài Podman kèm gói recommends (thiếu `netavark`/`aardvark-dns` thì tên dịch vụ compose không phân giải)
và IT đặt storage `overlay` (mặc định rootless của Debian là `vfs`, snapshot 12,8 GiB). Survey chạy `site_survey.sh` trực
tiếp như M01 thay vì `make survey` (target đó ghi vào `reports/` của repo đang chấm). Test incident gộp kiểm bundle và báo
cáo trong một test như plan; bundle chỉ đọc kiểm theo tệp còn lại, không theo trạng thái container (sự cố đang làm container
khởi động lại liên tục).

