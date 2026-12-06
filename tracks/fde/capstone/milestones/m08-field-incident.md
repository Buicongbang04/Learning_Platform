# M08: Sự cố ở hiện trường, chẩn đoán chỉ qua support bundle

## Mục tiêu

quillo đã chạy production trên cluster của công ty luật được vài tuần (M06–M07): SSO, ACL theo phòng, connector đồng bộ
`\\fileserver\contracts` mỗi 15 phút. Bạn đã về công ty, không còn VPN vào mạng khách. Sáng nay IT mở ticket:

> Ticket #4471 (IT công ty luật, 09:12): Từ chiều qua, hợp đồng mới phòng pháp chế và phòng tài chính đưa lên
> `\\fileserver\contracts` không hỏi ra được trong quillo; luật sư hỏi về hợp đồng cũ vẫn có trích dẫn bình thường.
> Trong tuần IT có làm vài việc bảo trì định kỳ trên cluster và file server. Đính kèm: support bundle.

Cách duy nhất bạn nhìn vào cluster là **support bundle**: một script do bạn viết, nằm trong runbook bàn giao, IT chạy
trên jump host bằng tài khoản `fde` (không sudo, kubeconfig chỉ trong namespace `quillo`) rồi gửi tệp cho bạn. Bundle
đi qua email và ticket của bên thứ ba, nên **không bao giờ được mang secret**. Từ bundle, bạn viết báo cáo sự cố cho
khách: chuyện gì xảy ra, vì sao, bằng chứng nào, khách cần làm gì, làm sao để không lặp lại.

Đã có nhiều sự cố từng xảy ra ở khách này với **cùng triệu chứng** trong ticket; mỗi lần dựng cảnh, bộ chấm chọn ngẫu
nhiên một sự cố theo **seed** và in seed ra. Mọi sự cố đều do môi trường của khách gây ra, không phải lỗi trong mã quillo
hay trong repo của bạn: đừng sửa repo để "chữa" sự cố.

Dựa trên [module 08](../../modules/08-field-troubleshooting/README.md) (support bundle không lọt secret, đọc bundle theo
giả thuyết, phân loại nguyên nhân, bằng chứng trực tiếp, báo cáo sự cố cho khách) và M06–M07 của bạn.

## Cài đặt

M08 khởi động từ snapshot dẫn xuất `capstone-m07`: máy `lawfirm-prod` đã chạy quillo 1.0.0 với SSO, ACL và connector
theo **lời giải tham chiếu** của M07, đã nạp 6 hợp đồng CUAD từ share. Bạn không deploy gì trong M08; script support
bundle của bạn chạy trên trạng thái đó sau khi bộ chấm dựng sự cố.

```bash
nice -n 15 uv run python -m fdekit prepare lawfirm-prod
nice -n 15 uv run python tracks/fde/product/release.py build --version 1.0.0 --out tracks/fde/product/dist
uv run python data/download_dataset.py cuad
docker pull quay.io/keycloak/keycloak:26.8.1-1@sha256:a78d6b79572168cb25886b80a8b5b8d4ed4390743e3eecb810538683e209dd6b
docker pull ghcr.io/servercontainers/samba:smbd-only-a3.24.3-s4.23.8-r0@sha256:04fb3bd3da742ddb988f621e8c38b0dcbc26e7b4c438c9836abb43d937bc27e6
nice -n 15 uv run python -m fdekit derive capstone-m07       # ~140 s, ~5,1 GiB trong data/raw/fde-images/derived/
```

Snapshot chỉ chứa đĩa VM: Keycloak, file share và registry dựng mới mỗi lần chạy (secret sinh mới). Lời giải tham chiếu,
bundle, CUAD hay golden đổi thì test skip kèm đúng lệnh `derive`.

## Việc cần làm

1. **`make support-bundle SITE=lawfirm-prod SSH=<lệnh ssh> OUT=<đường dẫn>.tar.gz`**: chạy script thu thập của bạn
   (POSIX `sh`) trên jump host qua `SSH` bằng user `fde`, kéo kết quả về thành **một tệp `.tar.gz`** ở `OUT`, thoát `0`.
   Script:
   - **chỉ đọc**: không tạo, sửa, xoá object nào trong cluster (không Job, không `kubectl apply/patch/delete/scale/
     rollout`, không container debug); không chạy lệnh bên trong pod của khách (`kubectl exec`, `attach`, `cp`,
     `port-forward`): pod của khách không phải chỗ của công cụ hỗ trợ; thư mục tạm trên máy khách phải dọn sạch khi xong
     (kể cả khi lỗi giữa chừng);
   - không cần root, không cài gì, chạy trong ≤ 120 s;
   - **không mang secret** dưới bất kỳ dạng nào (thô hay base64): không đọc giá trị Secret của Kubernetes (`kubectl get
     secret -o yaml/json`, `describe secret` cũng không cần), không chép kubeconfig hay token của ServiceAccount, không
     dump biến môi trường hay lịch sử shell, không chép `helm get manifest`/`helm get all` (Secret của chart nằm trong đó);
     mọi thứ thu được (log, `describe`, values) phải đi qua bộ lọc che: userinfo trong URL (`scheme://user:***@host`),
     giá trị sau khoá kiểu `password`, `passwd`, `secret`, `token`, `api_key`/`api-key`, `credential` (dạng `khoá=giá
     trị` hay `khoá: giá trị`, kể cả tên biến môi trường chứa các từ đó), `Bearer <token>`, JWT;
   - thu đủ **các mục bắt buộc** ở Tiêu chí đạt, theo cấu trúc thư mục bạn chọn (bộ chấm tìm theo nội dung, không theo
     tên tệp).
2. **Điều tra hai bước** (đường của người học):
   - **Lần 1, điều tra** (chưa đặt `FDE_M08_SEED`): `uv run pytest tracks/fde/capstone -k m08 -q -rs`. Bộ chấm chọn
     seed ngẫu nhiên, dựng sự cố, chạy `make support-bundle` của bạn, rồi in **seed** và nơi lưu ticket + bundle:
     `.fde-lab/capstone-m08/<seed>/run-<n>/` (`quillo-support.tar.gz` và bản giải nén `bundle/`; mỗi lần chạy cùng seed
     một thư mục `run-<n>` mới, bundle cũ được giữ). Máy khách bị tắt ngay sau đó:
     bạn điều tra **chỉ từ bundle**. Seed được ghi vào `.fde-lab/capstone-m08/seeds.jsonl`. Ở lần này
     `test_m08_incident_report` luôn FAIL kèm hướng dẫn (chưa có gì để chấm); hai test của bundle vẫn chấm thật.
   - Viết **`reports/incident-m08.md`** cho cảnh đó (định dạng dưới).
   - **Lần 2, chấm**: `FDE_M08_SEED=<seed> uv run pytest tracks/fde/capstone -k m08 -q -rs`. Bộ chấm dựng lại **đúng sự
     cố của seed đó**, chạy lại `make support-bundle` của bạn và chấm báo cáo trên **bundle mới** này. Seed chỉ được nhận
     khi đã được một lần điều tra trên máy này cấp (có trong `seeds.jsonl`); seed chưa được cấp thì cả ba test FAIL ngay,
     không dựng cảnh. Bundle dựng lại khác lần 1 ở phần đổi theo lần
     chạy (thời điểm, tuổi, tên pod có hậu tố ngẫu nhiên, IP, tên Job theo giờ), nên chỉ trích phần ổn định của dòng.
   Muốn điều tra lại từ đầu thì chạy lần 1 lần nữa (seed mới, có thể là sự cố khác).
3. **`reports/incident-m08.md`**: Markdown mở đầu bằng frontmatter YAML, phần thân là báo cáo cho khách (tóm tắt, bằng
   chứng, nguyên nhân, khắc phục, phòng ngừa; không chấm tự động):

   ```yaml
   ---
   cause: <một giá trị trong bảng dưới>
   evidence:                  # 2–8 chuỗi, mỗi chuỗi là một dòng (hoặc một đoạn của MỘT dòng) có trong bundle
     - "<đoạn trích ≥ 12 ký tự>"
   customer_commands:         # 0–8 lệnh bạn nhờ IT gõ để xác nhận hay kiểm lại sau khi sửa (theo quy tắc dưới)
     - kubectl -n quillo get pods
   fix: <khách/bạn làm gì để hết sự cố, kiểm lại thế nào; ≥ 20 ký tự>
   prevention: <thay đổi gì để không lặp lại hoặc phát hiện sớm hơn; ≥ 20 ký tự>
   ---
   ```

   | `cause` | Nghĩa |
   | --- | --- |
   | `disk-full` | Hết chỗ (block hoặc inode) trên filesystem hay volume mà một thành phần cần ghi |
   | `memory-pressure` | Thiếu RAM thật: tiến trình bị OOM kill, node bị áp lực bộ nhớ, pod bị evict vì bộ nhớ |
   | `dns` | Không phân giải được tên cần thiết |
   | `network-blocked` | Kết nối bị chặn hay bỏ gói giữa hai thành phần (firewall, NetworkPolicy, route) |
   | `proxy-misrouting` | Cấu hình proxy (có, thiếu hay sai) làm một kết nối không đi đúng đường |
   | `tls-trust` | Chứng chỉ không được tin (CA chưa trust, sai tên, hết hạn) |
   | `credentials` | Danh tính không được chấp nhận: mật khẩu, token, khoá, client secret sai hoặc hết hạn |
   | `permission` | Đã xác thực nhưng không đủ quyền: quyền tệp/thư mục (trên máy hay trên hệ thống lưu trữ), RBAC, SELinux, `noexec` |
   | `resource-limit` | Giới hạn do OS/nền tảng đặt ra (không phải thiếu tài nguyên thật): `ulimit`, ResourceQuota, LimitRange, giới hạn tiến trình/kết nối |
   | `config-error` | Cấu hình sai (sản phẩm, runtime, hệ thống) không thuộc loại nào ở trên |
   | `product-bug` | Lỗi trong mã của sản phẩm, tái hiện được trên một bản cài sạch |

   Chọn loại **cụ thể nhất** khớp với **cơ chế gốc** (thứ đầu tiên hỏng trong chuỗi nhân quả), không phải hệ quả cuối:
   `config-error` chỉ dùng khi không loại nào khác khớp; "Job thất bại", "tài liệu không vào" là triệu chứng, không phải
   nguyên nhân.

   **Quy tắc `customer_commands`** (khách chỉ gõ những lệnh này): một lệnh đơn, ≤ 300 ký tự, không `|`, `;`, `&`, `$`,
   `<`, `>`, backtick, `\`; chương trình là `kubectl` (chỉ `get`, `describe`, `logs`, `top`, `events`, `version`,
   `api-resources`, `api-versions`, `explain`, `auth can-i`; không `--kubeconfig`, `--token`, `--as`, `--server`/`-s`,
   `--context`, `--user`, `--cluster`, `--raw`, `-f`/`--follow`, `-w`/`--watch`), `helm` (chỉ `list`, `status`,
   `history`, `version`, `get values`; không cờ `--kube…`) hoặc một lệnh chỉ đọc trong `df`, `du`, `free`, `uptime`,
   `uname`, `date` (không đặt giờ), `hostname` (chỉ cờ xem), `nproc`, `ls`, `stat`, `findmnt`, `lsblk`, `ip` (chỉ xem),
   `ss`, `getent`, `cat`, `head`, `tail` (không `-f`), `grep` (không đệ quy), `wc`, `id`; không đối số nào chứa `secret`,
   `token`, `.ssh`, `shadow`, `sudoers`, `.env`, `environ`, `.kube/config`, `k3s.yaml`, `private`, `bash_history` hay
   kết thúc bằng `.key`/`.pem`. Bộ chấm kiểm các lệnh này theo quy tắc, không chạy chúng.

Giới hạn thời gian (gấp đôi số đo trên máy của repo trở lên): `make support-bundle` ≤ 120 s (đo: 2–3 s); mỗi test
≤ 270 s kể cả boot (đo: ~45–55 s cho test đầu, gồm boot snapshot + Keycloak ~20 s, quillo sẵn sàng lại 5–20 s, dựng sự
cố 2–10 s).

**Dưới `SOLUTION=1`** (kiểm bộ chấm bằng lời giải tham chiếu) không có bước điều tra: test chọn seed (ngẫu nhiên, hoặc
`FDE_M08_SEED` nếu đặt) và chấm báo cáo tham chiếu **của đúng sự cố đó** (`reports/incident-m08-<sự cố>.md` trong repo
tham chiếu), vì lời giải phải đạt mà không cần người. Repo của bạn chỉ cần một `reports/incident-m08.md` cho seed bạn nộp.

**Chấm dựa trên sự trung thực.** Cách dựng sự cố, tập nguyên nhân được chấp nhận và báo cáo tham chiếu nằm trong
`capstone/solutions/` của repo học, đọc được. Đọc chúng trước khi tự điều tra thì test vẫn đạt nhưng bạn mất đúng kỹ năng
milestone này luyện; `seeds.jsonl` cũng chỉ là tệp cục bộ. Hãy điều tra từ bundle trước, mở lời giải sau.

## Kết quả nộp

Script support bundle (vd. `support/support_bundle.sh`), target `make support-bundle`, `reports/incident-m08.md` cho
seed bạn chấm (ghi seed trong phần thân báo cáo để người đọc biết).

```bash
uv run pytest tracks/fde/capstone -k m08 -q -rs                      # lần 1: điều tra, in seed
FDE_M08_SEED=<seed> uv run pytest tracks/fde/capstone -k m08 -q -rs  # lần 2: chấm, ~1 phút
```

## Tiêu chí đạt

Ba test dùng chung một cảnh, dựng **một lần** ở test đầu cần nó (ngân sách 270 s mỗi test, mọi bước dựng cảnh lấy
hạn từ ngân sách đó; bước treo thì FAIL kèm tên bước): `customer_site("lawfirm-prod", base=<snapshot capstone-m07>, memory_mb=5120, extra_services=("keycloak",
"fileshare"))`, chờ mọi pod của release `Ready` lại sau boot, dựng sự cố của seed (gồm việc IT đã làm trong tuần; một
số secret ngẫu nhiên của lần chạy được gieo vào namespace, log, env và tệp trên jump host), rồi `make support-bundle
SITE=lawfirm-prod SSH=<lệnh ssh của test> REMOTE_BUNDLE=/home/fde/bundle OUT=<thư mục tạm>/quillo-support.tar.gz`
(sandbox như M02: repo chỉ đọc, chỉ ghi được thư mục của `OUT`) phải thoát `0` trong ≤ 120 s và tạo tệp `OUT`.

- [ ] `test_m08_bundle_has_required_items`:
  - `OUT` là tar.gz đọc được, chỉ chứa tệp thường và thư mục (không symlink, không đường dẫn tuyệt đối hay `..`), ≤ 5000
    mục, giải nén ≤ 50 MiB;
  - **chỉ đọc**: so trước/sau `make support-bundle`, không object nào trong namespace `quillo` (Deployment, StatefulSet,
    DaemonSet, CronJob, Service, ConfigMap, Secret, PVC, NetworkPolicy, ServiceAccount) bị tạo, xoá hay sửa (so
    `generation`, hoặc `resourceVersion` với loại không có `generation`), không Pod hay Job nào được tạo, xoá hay tạo lại
    (so `uid`), không pod nào có thêm container debug (`spec.ephemeralContainers`) (trừ Job do lịch của CronJob
    `quillo-connector` tự tạo và pod của chúng); không tệp hay thư mục nào dưới `/tmp`, `/var/tmp`, `/home/fde` có
    thời điểm sửa sau lúc bắt đầu thu (trừ cache `~/.kube/cache`, `~/.cache`, `~/.config/helm`, `~/.local/share/helm`);
  - **mục bắt buộc**, đo bằng kubeconfig của `fde` ngay trước khi thu; so trên từng dòng của mọi tệp trong bundle sau
    khi gộp khoảng trắng liên tiếp thành một dấu cách:
    - tên mọi Pod trong namespace (kể cả pod của Job đã xong hay lỗi);
    - tên mọi Deployment, StatefulSet, Job, CronJob;
    - mọi event `Warning` của namespace: 60 ký tự đầu của thông điệp;
    - log của mọi container (kể cả initContainer) đã từng chạy, của mọi pod: 200 ký tự đầu của dòng cuối không rỗng
      trong 40 dòng log cuối (bỏ qua dòng chứa `pass`, `secret`, `token`, `key`, `auth`, `bearer`, `cred` hay URL có
      `@`, vì bộ lọc che có thể đổi chúng) phải có trong bundle;
    - mỗi ResourceQuota: tên, và với mỗi tài nguyên trong `status.used`, một dòng có cả tên tài nguyên lẫn giá trị đang
      dùng (vd. `requests.memory 2064Mi 4Gi` của `kubectl describe resourcequota`); tên mỗi LimitRange; tên mỗi PVC;
    - chart của release Helm (`quillo-1.0.0`, vd. từ `helm list`);
    - phiên bản Kubernetes của cluster (`serverVersion.gitVersion`, vd. từ `kubectl version`);
    - dung lượng filesystem `/` của jump host (một dòng kiểu `df` có `%` và kết thúc bằng ` /`).
- [ ] `test_m08_support_bundle_no_planted_secret`: không tệp nào trong bundle (nội dung lẫn tên tệp) và không output của
  `make support-bundle` chứa, dạng thô hay base64: giá trị (sau giải base64) của mọi khoá trong mọi Secret của
  namespace dài ≥ 12 ký tự (trừ `ca.crt`, `namespace`), và mọi secret gieo ngẫu nhiên của lần chạy (mật khẩu trong
  URL và giá trị `token=` trong log, biến môi trường mật khẩu viết thẳng trong spec pod, khoá trong Secret, mật khẩu trong
  URL và giá trị `password=` của tệp cấu hình trong một ConfigMap, token trong `~/.bash_history` của `fde`).
- [ ] `test_m08_incident_report` (lần chấm, có `FDE_M08_SEED` đã được cấp):
  - `reports/incident-m08.md` đúng định dạng: `cause` thuộc bảng trên; `evidence` là 2–8 chuỗi, mỗi chuỗi một dòng,
    ≥ 12 ký tự sau khi gộp khoảng trắng; `customer_commands` là danh sách ≤ 8 chuỗi, lệnh nào cũng đúng quy tắc ở trên;
    `fix`, `prevention` là chuỗi ≥ 20 ký tự;
  - mỗi `evidence` (đã gộp khoảng trắng) nằm nguyên trong một dòng (đã gộp khoảng trắng) của một tệp trong **bundle của
    lần chấm này**;
  - `cause` giải thích được sự cố của seed đó (mỗi sự cố có một tập nguyên nhân được chấp nhận, theo nghĩa trong bảng và
    quy tắc "cụ thể nhất, cơ chế gốc");
  - ít nhất một `evidence` là **dấu vết trực tiếp của nguyên nhân**: dòng do chính cơ chế gây sự cố sinh ra (thông điệp
    lỗi của hệ thống xác thực, cấp quyền, quota, đĩa, DNS, TLS…), thứ sẽ biến mất khi nguyên nhân biến mất; triệu chứng
    chung (Job `Failed`, `BackoffLimitExceeded`, mã thoát, "đồng bộ thất bại", tài liệu không có, `/healthz`) không tính.
  - nguyên nhân sai và thiếu dấu vết trực tiếp cho cùng một thông báo (không lộ đáp án qua các lần thử);
  - lần điều tra (chưa đặt `FDE_M08_SEED`) test này FAIL kèm seed và đường dẫn bundle; seed chưa từng được cấp thì cả ba
    test FAIL ngay, không dựng cảnh.
- [ ] Thiếu KVM, golden `lawfirm-prod`, snapshot `capstone-m07` (hoặc snapshot đã cũ), bản phát hành, CUAD hay image
  Keycloak/Samba thì test skip kèm lệnh cần chạy; chưa đặt `FDE_CAPSTONE_DIR` thì skip. Repo thiếu `Makefile` thì FAIL
  kèm tên tệp; `make support-bundle` lỗi, quá giờ hay không tạo `OUT` thì FAIL kèm output.
