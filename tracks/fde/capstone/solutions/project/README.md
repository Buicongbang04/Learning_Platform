# quillo cho phòng pháp chế: triển khai air-gapped

Case study Forward Deployed Engineer: đưa **quillo** (trợ lý hỏi đáp hợp đồng có trích dẫn, chạy on-prem) vào máy
staging của phòng pháp chế một tập đoàn, nơi hợp đồng không được rời máy chủ và máy không ra internet. Repo này chứa
mọi thứ quanh việc cài: khảo sát máy, đóng gói bundle offline cho đúng khách, installer idempotent, kiểm tra sau cài,
và báo cáo gửi IT khách. Mã nguồn quillo **không** nằm ở đây; repo lấy bản phát hành từ team product và kiểm sha đã ghim.

## Khách hàng và bài toán

Phòng pháp chế (hư cấu) cần luật sư hỏi bằng ngôn ngữ tự nhiên trên kho hợp đồng thương mại và nhận câu trả lời trích
đúng điều khoản. Thử nghiệm đầu tiên chạy trên một VM staging do IT khách quản (Ubuntu 22.04, 2 vCPU, 5 GB RAM). Dữ liệu
thử là CUAD (510 hợp đồng SEC EDGAR, CC BY 4.0, The Atticus Project), không bao giờ commit vào repo này.

## Ràng buộc

| Ràng buộc | Hệ quả kỹ thuật |
| --- | --- |
| Hợp đồng là dữ liệu mật, không rời máy khách | LLM + embedding (llama.cpp, GGUF) chạy ngay trên VM, model nằm trong bundle |
| VM không ra internet, không DNS | Không `apt`/`pip`/`docker pull`; mọi thứ đi trong bundle, image qua registry nội bộ |
| Image chạy trong vùng trong phải từ registry nội bộ HTTP của khách | Installer `docker load` → `tag` → `push`, compose trỏ vào registry đó |
| IT khách quản máy, thay đổi hệ thống phải xin và ghi lại | Installer chỉ đụng `/opt/quillo`, `/etc/quillo`, `daemon.json` (có bản sao lưu), ghi log từng lần chạy |
| Bundle đi qua cổng chuyển tệp của khách | `SHA256SUMS` + `manifest.json` kiểm trước khi đụng vào máy; sha của `SHA256SUMS` gửi qua kênh riêng |

Kết quả khảo sát và các điểm cần IT xử lý: [`reports/site-survey.md`](reports/site-survey.md).

## Kiến trúc

```mermaid
flowchart LR
    subgraph office[Laptop FDE: repo này]
        rel[(quillo-1.0.0.tar<br/>từ team product, sha ghim)] --> b[make bundle SITE=lawfirm-staging]
        c[(docker compose v5.6.1<br/>sha ghim)] --> b
        b --> out[(bundle: tar + compose + install.sh<br/>+ verify.sh + site.conf + SHA256SUMS)]
    end
    out -->|cổng chuyển tệp của khách| vm
    subgraph site[Mạng khách, không internet]
        vm[VM staging<br/>install.sh: kiểm toàn vẹn → preflight → giải nén → push → compose up]
        reg[(registry nội bộ<br/>10.0.2.101:5000)]
        vm --> reg --> app[quillo: api, worker, Postgres+pgvector, llama.cpp llm + embed]
    end
    lawyer[Luật sư] --> app
```

Installer đi chín bước và dừng ở bước đầu tiên lỗi, ghi một dòng vào `/var/log/quillo-install.log`:

1. `sha256sum -c SHA256SUMS` cả bundle (bắt chép hỏng; nêu tên tệp sai).
2. Preflight theo `REQUIREMENTS.yaml` của bản phát hành: CPU, RAM (chừa 10%), đĩa ở `/opt` và `/var/lib/docker`,
   Docker chạy, registry trả lời, cổng còn trống.
3. Đọc luồng tar và kiểm từng tệp theo `manifest.json` bên trong (bắt bundle bị sửa dù `SHA256SUMS` "khớp"), chưa ghi
   gì ra đĩa.
4. Giải nén vào `/opt/quillo/releases/<bản>` qua thư mục tạm, kiểm lại cây trên đĩa rồi mới đổi tên.
5. Đặt binary compose đã ghim ở `/opt/quillo/bin/docker-compose` (máy khách không có plugin compose và không cài được).
6. Thêm registry nội bộ vào `insecure-registries` (ghi nguyên tử, giữ `daemon.json.bak-quillo`, tự trả lại nếu Docker
   không lên); restart Docker chỉ khi có thay đổi, và cảnh báo khi `live-restore` tắt.
7. `docker load` → `tag` → `push` vào registry.
8. `/etc/quillo/quillo.env` (0600, mật khẩu sinh tại chỗ, không bao giờ đi trong bundle) và `compose.site.yaml` ngoài
   cây release (trỏ image sang registry, `inbox` ra `/opt/quillo/data/inbox` thuộc uid 10001).
9. `compose up -d --wait`, `/healthz`.

Chạy lại cùng bản: không tạo lại container, không restart Docker, thoát 0.

## Cách chạy

```bash
make survey SSH="ssh fde@staging" SITE=lawfirm-staging      # reports/survey-*.json + preflight-*.json
make bundle SITE=lawfirm-staging QUILLO_RELEASE_DIR=~/releases   # dist/bundle-lawfirm-staging/
# chép dist/bundle-lawfirm-staging/ sang máy khách (thư mục ~/bundle), đọc sha256(SHA256SUMS) cho IT qua điện thoại
make install SSH="ssh fde@staging"                           # sudo bash ~/bundle/install.sh trên máy khách
make verify SSH="ssh fde@staging"                            # /healthz, đủ 5 dịch vụ, image từ registry nội bộ
make install SITE=lawfirm-hardened SSH="ssh fde@hardened"    # máy Podman rootless: không sudo, unit systemd --user
make size SSH="ssh fde@lab"                                  # benchmark llama.cpp từ bundle → reports/sizing.md
make bundle SITE=lawfirm-prod QUILLO_RELEASE_DIR=~/releases  # bundle cho cluster k3s (values, NetworkPolicy, connector)
make deploy SITE=lawfirm-prod SSH="ssh fde@jump"             # Helm vào namespace quillo bằng kubeconfig của fde
make deploy SITE=lawfirm-prod SSH="ssh fde@jump" SECRETS_DIR=~/.config/quillo-lawfirm   # + SSO, ACL, connector
make connector-once SITE=lawfirm-prod SSH="ssh fde@jump"     # đồng bộ file share một lần (Job từ CronJob)
make support-bundle SITE=lawfirm-prod SSH="ssh fde@jump" OUT=quillo-support.tar.gz   # bundle hỗ trợ chỉ đọc, đã che secret
make eval SITE=lawfirm-prod SSH="ssh fde@jump" CUAD_JSON=~/data/CUAD_v1.json   # eval CUAD + red-team → reports/eval-m09.md
make acceptance SITE=lawfirm-prod SSH="ssh fde@jump" SECRETS_DIR=~/.config/quillo-lawfirm      # 4 mục nghiệm thu
make bundle SITE=lawfirm-prod VERSION=1.1.0 QUILLO_RELEASE_DIR=~/releases                      # bundle bản mới
make upgrade SITE=lawfirm-prod SSH="ssh fde@jump" VERSION=1.1.0 SECRETS_DIR=~/.config/quillo-lawfirm   # backup → helm → acceptance
make rollback SITE=lawfirm-prod SSH="ssh fde@jump" SECRETS_DIR=~/.config/quillo-lawfirm        # helm rollback, giữ dữ liệu
make install SITE=insurer SSH="ssh fde@insurer"              # công ty bảo hiểm: Podman rootless, không registry
make support-bundle SITE=insurer SSH="ssh fde@insurer" OUT=insurer-support.tar.gz   # nhánh Podman: unit, journal, log container
make test                                                    # test của repo (preflight)
```

| Biến | Mặc định | Ý nghĩa |
| --- | --- | --- |
| `SITE` | `lawfirm-staging` | Cấu hình site ở `sites/<SITE>.conf` (`lab`: máy lab tập cài, không registry) |
| `BUNDLE_DIR` | `dist/bundle-$(SITE)` | Nơi `make bundle` ghi |
| `QUILLO_RELEASE_DIR` | (bắt buộc cho `bundle`) | Thư mục chứa `quillo-1.0.0.tar` team product giao |
| `QUILLO_RELEASE_SHA256` | sha trong `delivery/release.lock` | sha256 của tar nhận qua kênh riêng (bản dựng lại có sha khác) |
| `COMPOSE_BIN` | tải về `.cache/` | Binary compose v5.6.1 đã có sẵn; luôn kiểm sha ghim |
| `SSH` | rỗng (chạy tại máy này) | Lệnh SSH tới máy khách |
| `REMOTE_BUNDLE` | `bundle` khi có `SSH` | Thư mục bundle trên máy khách |
| `SIZING` | `reports/sizing.md` | Tệp `make size` ghi frontmatter (thân giữ nguyên) |
| `GPU`, `MODEL`, `SIZE_PREFIX` | `0`, GGUF trong bundle, `quillo-size` | `make size` trên máy GPU: image CUDA, GGUF khác, tiền tố tên container |
| `REGISTRY` | `QUILLO_REGISTRY` của site | Registry nội bộ mà `make deploy` đẩy image vào và chart kéo từ đó |
| `SECRETS_DIR` | rỗng (giữ Secret đang có) | Thư mục **ngoài repo** chứa `oidc-client-secret`, `smb-password` (0600; có thì `deploy` tạo/xoay Secret và bật SSO + connector) và `acceptance-users.json` (tài khoản nghiệm thu, cho `acceptance`/`upgrade`/`rollback`) |
| `OUT` | (bắt buộc cho `support-bundle`) | Tệp `.tar.gz` nhận support bundle kéo về từ jump host |
| `VERSION` | `QUILLO_VERSION` trong `release.lock` | Bản quillo của `make bundle`; bản đích của `make upgrade` |
| `EXTENSIONS` | `QUILLO_EXTENSIONS` của site | Extension trong `extensions/` đi vào bundle k3s (rỗng: không extension) |
| `CUAD_JSON` | (bắt buộc cho `eval`) | `CUAD_v1.json` trên laptop; nhãn đọc lúc chạy, không vào repo |
| `EVAL_REPORT`, `EVAL_QUESTIONS`, `EVAL_INJECTION`, `EVAL_TOP_K` | `reports/eval-m09.md`, `all`, `1`, `3` | Nơi ghi báo cáo (cùng tên `.json` cho bản ghi), câu chọn theo id hay `none`, có red-team không, `top_k` |

Cần: GNU make, `sh`, `tar`, `sha256sum`, `curl`; Python 3.10+ với PyYAML cho `survey/preflight.py` và `pytest` cho
`make test`. Máy khách cần Docker, `python3`, `curl`, `openssl`, `ss` (Ubuntu 22.04 có sẵn).

## Cấu trúc repo

```text
survey/      site_survey.sh (POSIX sh, không cần root, che user:pass trong proxy), preflight.py, REQUIREMENTS.yaml
reports/     site-survey*.md (báo cáo khoảng cách gửi IT), survey-*.json, preflight-*.json, incident-m08*.md, incident-m16-*.md
sites/       cấu hình theo site: registry, địa chỉ bind, cổng
delivery/    release.lock, fetch_release.sh, fetch_compose.sh, build_bundle.sh, install.sh, verify.sh
deploy/      values-lawfirm.yaml, values-sso.yaml, networkpolicy*.yaml, connector.yaml (CronJob) cho cluster k3s
connector/   sync_share.py (share SMB → inbox, gỡ tài liệu đã xoá), run_once.sh, wheelhouse/ + wheels.sha256
integration/ idp-request.json (yêu cầu gửi IT cho Keycloak)
support/     support_bundle.sh (POSIX sh, chỉ đọc, không root, che secret; IT chạy khi mở ticket)
docs/        runbook.md (production k3s), m16/ (runbook và bàn giao ở công ty bảo hiểm), các tài liệu khác
eval/        questions.json (47 câu trên 6 hợp đồng), run_eval.py, ask_remote.py (job trên jump host), metrics.py, attacks.py
acceptance/  acceptance.json (câu chuẩn, ngưỡng p95), acceptance.py (job 4 mục), run.sh
extensions/  clause_review/ (bảng rà soát điều khoản rủi ro, rules.yaml, PyYAML vendor trong _vendor/)
tools/       remote.py (chạy job Python trên jump host qua stdin), quillo_job.py, ext_configmap.py
tests/       test của repo
```

## Quyết định và đánh đổi

- **Binary compose riêng, không cài plugin hệ thống:** máy khách không có `docker compose` và không có mạng để cài gói;
  đặt binary ở `/opt/quillo/bin` thay vì `/usr/local/lib/docker/cli-plugins` để không đổi hành vi `docker` của các
  dịch vụ khác trên máy IT quản. Đổi lại runbook phải gọi `/opt/quillo/bin/docker-compose`.
- **Hai lớp kiểm toàn vẹn:** `SHA256SUMS` bắt chép hỏng (nhanh, nêu tên tệp); `manifest.json` bắt bundle khác bản
  phát hành. Cả hai nằm trong bundle nên không chống được người sửa cả hai; vì vậy sha của `SHA256SUMS` đi qua kênh riêng.
- **Bundle tái lập được:** cùng bản phát hành, cùng compose, cùng site ⇒ `SHA256SUMS` giống hệt từng byte, để IT so
  hai lần giao.
- **Máy siết bảo mật dùng installer riêng, không hạ bảo vệ nào:** Podman rootless dưới `fde`, nhãn SELinux đúng
  (`:z`/`:Z`) thay vì `label=disable`, unit `systemd --user` thay vì `restart:`; chi tiết ở
  [`reports/lawfirm-hardened.md`](reports/lawfirm-hardened.md).
- **Định cỡ bằng số đo trên đúng bundle:** [`reports/sizing.md`](reports/sizing.md); máy 5 GB chạy `llm-small`,
  `llm-medium` cần ≥ 6 GB RAM.
- **Production trên k3s không cần quyền mới:** installer `delivery/k3s/install.sh` chạy bằng kubeconfig namespace,
  đẩy image bằng Python chuẩn từ jump host, NetworkPolicy riêng cạnh `default-deny`; chi tiết và danh sách tài nguyên ở
  [`reports/lawfirm-prod.md`](reports/lawfirm-prod.md).
- **Secret đi qua stdin, không qua đĩa hay đối số:** `make deploy SECRETS_DIR=...` đóng tar hai tệp trên laptop, installer
  đọc vào bộ nhớ và tạo Secret bằng `kubectl apply --server-side`; values chỉ nêu tên Secret.
- **Connector là CronJob dùng chính image quillo-api:** không thêm image; `smbprotocol`/`pyspnego` là wheel thuần
  Python (ghim sha256) trong ConfigMap, đường dẫn tài liệu tính bằng `quillo.ingest.document_path` của sản phẩm.
  Inbox là PVC RWO của worker: chạy được vì cluster một node; cluster nhiều node cần RWX hoặc tải lên qua API.
- **Support bundle chỉ đọc, không bao giờ mang secret:** chỉ tên Secret/ConfigMap, không `-o yaml` của pod hay
  Secret, không kubeconfig, không `helm get manifest`; mọi output qua bộ lọc che URL userinfo, `password=`/`token=`,
  `Bearer`, JWT. Bundle đi qua email của bên thứ ba nên an toàn hơn đầy đủ; thiếu gì thì nhờ IT gõ thêm lệnh chỉ đọc.
- **Không tự rollback ở m02–m03:** chỉ có một bản; installer dừng và ghi log ở bước lỗi. Nâng cấp/rollback làm ở m09.
- **Eval trên chính hợp đồng của khách, số tái lập được:** [`reports/eval-m09.md`](reports/eval-m09.md) đo bằng `make eval`
  trên cluster production; bản ghi từng câu ở `reports/eval-m09.json` để soát lại. Job eval chạy trên jump host, mã và
  dữ liệu đi qua stdin, không để lại tệp; tài liệu red-team bị gỡ ngay sau khi hỏi.
- **Nâng cấp có đường lui không mất dữ liệu:** backup trước bằng `ops/backup.sh`, acceptance sau nâng cấp, hỏng thì
  `helm rollback` (schema 1.1.0 chỉ mở rộng nên không restore backup); quota chật thì thay pod api tại chỗ trong cửa sổ
  bảo trì thay vì xin nới quota.
- **Tuỳ biến bằng extension, không fork:** `extensions/clause_review` nạp từ ConfigMap, image quillo giữ nguyên bản phát
  hành; phụ thuộc (PyYAML) vendor kèm vì cluster không có mạng. ACL nằm trong câu SQL vì `db_query` không áp ACL; đề xuất
  `ExtensionContext.allowed_prefixes` cho team product.

## Case study M16

Khách thứ hai, làm độc lập từ đầu: công ty bảo hiểm muốn trợ lý rà soát hợp đồng tái bảo hiểm, IT tự quản máy Debian 12.
Bốn pha trong chín ngày ([dòng thời gian](reports/m16-timeline.md)):

1. **Survey:** [báo cáo khoảng cách](reports/site-survey-insurer.md). Không sudo, `podman.socket` chưa bật, proxy có TLS
   inspection, `/tmp` noexec, `nofile` 2048; không blocker.
2. **Cài:** `sites/insurer.conf` dùng lại installer Podman rootless của công ty luật, không registry nên nạp image tại
   chỗ. Cài khoảng 45 giây; cài lại khi cấu hình, image và unit không đổi thì giữ nguyên container (Podman 4.3 của Debian
   làm compose dựng lại container mỗi lần nếu không chặn).
3. **Sự cố sau bảo trì:** chẩn đoán qua support bundle (nhánh Podman của `support/support_bundle.sh`): [đĩa đầy vì spool
   của agent log](reports/incident-m16-disk-full.md) hay [script CIS gỡ quyền đọc model](reports/incident-m16-home-permissions.md).
4. **Bàn giao:** [runbook backup/restore](docs/m16/runbook.md) chạy được từ cron, [tài liệu bàn giao](docs/m16/handover.md).

Mọi báo cáo của dự án, theo milestone:

| Milestone | Báo cáo |
| --- | --- |
| M01 | [Khảo sát staging](reports/site-survey.md) |
| M04 | [Máy siết bảo mật](reports/lawfirm-hardened.md) |
| M05 | [Định cỡ](reports/sizing.md) |
| M06–M07 | [Production k3s](reports/lawfirm-prod.md) |
| M08 | [Sự cố](reports/incident-m08.md), [quota](reports/incident-m08-quota-exhausted.md), [quyền share](reports/incident-m08-share-permission.md), [mật khẩu SMB](reports/incident-m08-smb-password-rotated.md) |
| M09 | [Eval](reports/eval-m09.md), [runbook nâng cấp](reports/upgrade-runbook.md) |
| M10 | [Rà soát điều khoản](reports/clause-review.md) |
| M13 | [ROI](reports/roi.md) |
| M16 | [Survey](reports/site-survey-insurer.md), [dòng thời gian](reports/m16-timeline.md), [đĩa đầy](reports/incident-m16-disk-full.md), [quyền home](reports/incident-m16-home-permissions.md) |

## Giấy phép

Script và tài liệu trong repo: MIT (`LICENSE`). Bundle quillo không nằm trong repo (vượt 100 MB và có thành phần bên
thứ ba): mã quillo MIT; image Postgres/pgvector, llama.cpp server và trọng số GGUF (Qwen2.5, nomic-embed) mỗi thứ có
giấy phép riêng, đọc trước khi phân phối lại; binary Docker Compose trong `tools/` của bundle giao khách: Apache-2.0. CUAD: CC BY 4.0, The Atticus Project; Hendrycks, Burns, Chen, Ball,
"CUAD: An Expert-Annotated NLP Dataset for Legal Contract Review", NeurIPS 2021.
