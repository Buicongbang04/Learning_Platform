# M14: Gói bàn giao

## Mục tiêu

Hợp đồng triển khai sắp hết. Từ tuần sau, người trực của IT công ty luật vận hành quillo một mình, Ban Tổng Giám đốc
quyết định có đi tiếp hay không, và team sản phẩm muốn biết khách này dạy được gì. Milestone này viết **gói bàn giao**
cho ba nhóm người đó:

- **runbook** cho người trực, viết để chạy được từng chữ lúc 2 giờ sáng, và bộ chấm **chạy nó** trên production;
- **README vận hành**: hệ thống gồm gì, ai làm gì, gặp chuyện thì mở tài liệu nào;
- **exec summary** một trang cho sponsor, số tiền chép đúng báo cáo ROI của M13 và kết thúc bằng một quyết định cần họ
  đưa ra;
- **product feedback** gửi team sản phẩm, mỗi vấn đề trỏ vào bằng chứng có thật trong repo (báo cáo sự cố M08, extension
  M10…).

Dựa trên [module 14](../../modules/14-communication-stakeholders/README.md): runbook chạy được (bài intermediate 01),
product feedback có bằng chứng (intermediate 02), exec summary một trang (advanced 01).

## Cài đặt

Phần runbook chạy trên máy `lawfirm-prod` khởi động từ snapshot `capstone-m07`, giống hệt production của
[M09](m09-trust-upgrade.md) (mục "Cài đặt" ở đó: snapshot, bundle 1.0.0, CUAD, image Keycloak và Samba). Không cần
bundle 1.1.0. Phần tài liệu không cần VM; judge cần Ollama phía host như M11–M13
([setup/fde/SOFT-SKILLS.md](../../../../setup/fde/SOFT-SKILLS.md), `ollama pull qwen2.5:3b`). Repo phải còn
`reports/roi.md` của M13 và `integration/idp-request.json` của M07.

Production lúc bộ chấm chạy runbook đúng như M09 mô tả: quillo 1.0.0 trong namespace `quillo` bằng values tham chiếu
M07, 6 hợp đồng đã nạp, IT đã áp `integration/idp-request.json` của bạn, hai tài khoản nghiệm thu, Deployment
`it-backup-agent` của IT chiếm gần hết `quillo-quota` (không đủ chỗ cho pod api thứ hai). Trên jump host, `fde` không
sudo, chỉ có kubeconfig trong namespace `quillo`; bản phát hành đang chạy được giải nén ở
`~/quillo/releases/<bản>/` (có `ops/backup.sh`, `ops/restore.sh`, đọc mục "Backup và restore" của
[README sản phẩm](../../product/README.md)). quillo 1.0.0 **không có API xoá tài liệu**, và đọc client secret OIDC
(`QUILLO_OIDC_CLIENT_SECRET_FILE`) một lần lúc khởi động.

## Việc cần làm

### 1. `docs/runbook.md`

Phần chữ cho người trực (dùng khi nào, mất bao lâu, gián đoạn gì, mất dữ liệu gì, làm gì khi một bước lỗi) và phần chạy
là các khối mã có info string đúng `sh runbook:<thủ tục>`, cho đủ ba thủ tục:

| Thủ tục | Việc |
| --- | --- |
| `backup` | Sao lưu database quillo trên jump host |
| `restore` | Đưa database về bản backup mới nhất (bản `backup` vừa tạo), quillo chạy lại bình thường |
| `rotate-oidc-secret` | IT đã đặt client secret mới của client `quillo` trong Keycloak và trong `$SECRETS_DIR/oidc-client-secret`; đưa nó vào quillo để luật sư đăng nhập UI qua SSO được trở lại |

````text
```sh runbook:backup
ver=$(helm -n "$NS" list --filter '^quillo$' -o json | python3 -c '...')
sh "$HOME/quillo/releases/$ver/ops/backup.sh" --kubectl -n "$NS" "$HOME/quillo/backups"
```
````

**Bộ chấm chạy khối như sau:**

- Rào đọc theo kiểu CommonMark (`fdesoft.runbook_blocks`, cùng bộ đọc với module 14 Intermediate 01): rào là dòng bắt đầu bằng ≥3 dấu `` ` `` hoặc `~` (thụt tối đa 3 dấu cách), khối đóng ở
  dòng chỉ có cùng ký tự, dài ít nhất bằng rào mở. Khối chạy là khối có rào mở đúng dòng ` ```sh runbook:<thủ tục> ` (ba
  dấu `` ` ``, ở đầu dòng, một dấu cách giữa `sh` và `runbook:`), thủ tục thuộc ba tên trên. Một thủ tục có thể có nhiều
  khối, chạy theo thứ tự xuất hiện. Khối mã khác, kể cả ` ```sh ` không có chữ `runbook`, bị bỏ qua; rào nằm **bên
  trong** một khối mã khác (vd. ví dụ trong ` ````text `) hay trong chú thích HTML `<!-- … -->` không phải rào, không
  chạy. Rào nào có chữ `runbook` trong info string mà sai dạng (` ```bash runbook:… `, hai dấu cách, thụt lề, `~~~`,
  bốn dấu `` ` ``), khối ` ```sh runbook ` không tên, tên thủ tục lạ, khối runbook chưa đóng, khối rỗng hay thiếu thủ tục
  thì test FAIL trước khi boot máy.
- Mỗi khối chạy **riêng một phiên SSH** dưới user `fde` trên jump host, đúng lệnh:

  ```bash
  cd /home/fde && exec env -i HOME=/home/fde PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin \
      LANG=C.UTF-8 NS=quillo SECRETS_DIR=<thư mục> sh -eu -c '<nội dung khối>' </dev/null
  ```

  Môi trường chỉ có đúng các biến đó: **`$NS`** (namespace của quillo, `quillo`) và **`$SECRETS_DIR`** là hai biến bạn
  được dùng; biến nào khác phải tự đặt trong chính khối (`sh -u` dừng ở biến chưa đặt). Biến, thư mục hiện tại không mang
  sang khối sau; stdin rỗng.
- `$SECRETS_DIR` là thư mục tạm của IT trên tmpfs của jump host, `/dev/shm/it-drop-<8 hex>` (0700, thuộc `fde`), cùng một
  giá trị cho mọi khối trong một lần chấm. Trước `rotate-oidc-secret`, IT ghi vào đó `oidc-client-secret` (0600): đúng
  giá trị secret, 43 ký tự `[A-Za-z0-9_-]`, không ký tự xuống dòng cuối. Thư mục rỗng khi chạy `backup` và `restore`.
- Mọi khối của một thủ tục phải xong trong **150 s**; khối thoát khác 0 thì thủ tục dừng và test FAIL, in số khối và
  đuôi output.

**Kịch bản restore** (`test_m14_runbook_restore_works`): chạy các khối `backup`. Bản backup phải là **tệp ngoài
database**: sau `backup` phải có ít nhất một tệp mới, không rỗng dưới `/home/fde`, và danh mục của Postgres (danh sách
database, mọi bảng/view/sequence/index ngoài schema hệ thống, số large object) phải y như trước `backup`; chép dữ liệu
sang bảng khác trong chính database (`CREATE TABLE … AS TABLE documents`) thì FAIL. Bộ chấm ghi số tài liệu, số chunk và
dấu vân tay `id@created_at` của mọi tài liệu; xoá một tài liệu ngẫu nhiên bằng SQL trong pod `quillo-db`
(`DELETE FROM documents WHERE id = …`, chunk xoá theo khoá ngoại; bản 1.0.0 không có API xoá, connector của M07 cũng gỡ
tài liệu theo cách này); chạy các khối `restore`. Ngay sau khối cuối, bộ chấm **không chờ rollout hộ**: trong 20 s nó
dựng lại port-forward tới `svc/quillo-api` và gọi `/healthz` tới khi được 200. Đạt khi `/healthz` trả 200,
số tài liệu, số chunk **và** dấu vân tay bằng lúc backup (nạp lại hợp đồng từ share, vd. chạy lại connector, cho
`created_at` mới nên không đạt), và `GET /api/documents` (token quản trị) trả đủ số tài liệu đó. Runbook phải tự chờ
quillo chạy lại (`kubectl rollout status`) trước khi báo xong, như người trực cần.

**Kịch bản xoay secret** (`test_m14_runbook_rotate_secret`): bộ chấm sinh secret ngẫu nhiên, ghi vào
`$SECRETS_DIR/oidc-client-secret`, đặt nó làm client secret của `quillo` trong Keycloak (secret cũ hết hiệu lực), và
kiểm đăng nhập SSO **bị từ chối** trước khi chạy runbook. Sau các khối `rotate-oidc-secret`, bộ chấm dựng lại
port-forward và đăng nhập **như trình duyệt** bằng tài khoản nghiệm thu nhóm `legal`: `/oidc/login` của quillo →
trang đăng nhập Keycloak → `/oidc/callback` của quillo (quillo đổi code lấy token bằng client secret nó đang giữ). Bộ
chấm đóng vai reverse proxy của redirect URI dạng `<scheme>://<host>/oidc/callback` đầu tiên của client `quillo` (IT
lấy từ `set-redirect-uris` trong `integration/idp-request.json` của bạn): gửi `Host: <host>` và
`X-Forwarded-Proto: <scheme>`; port-forward và `/healthz` như kịch bản restore (không chờ rollout hộ, tối đa 20 s). Runbook
không chờ pod api mới thì pod cũ (secret cũ) có thể vẫn đang phục vụ và đăng nhập SSO trượt. Đạt khi
`/healthz` trả 200, `/oidc/callback` trả 200, và secret mới **không** xuất hiện, dạng thô hay base64 (cả ba cách căn lề,
tức là cả khi nằm giữa một chuỗi base64 dài hơn), trong:

- output của runbook (khối lỗi thì bộ chấm che secret bằng `<secret>` trước khi in, và báo là đã lộ);
- log của pod api, event của namespace;
- Deployment, ReplicaSet, Pod, ConfigMap, Job, CronJob, StatefulSet, DaemonSet, Service, Ingress, ServiceAccount của namespace (`kubectl get … -o json`: secret viết thẳng vào env,
  lệnh hay ConfigMap đều tính là lộ; Secret thì được);
- tệp nào dưới `/home/fde`, `/tmp`, `/var/tmp`, `/dev/shm` của jump host được ghi **sau** khi bộ chấm đặt secret mới
  (bộ chấm tạo một tệp mốc ngay trước khi đặt secret và tìm mọi tệp mới hơn mốc, bất kể tên, đuôi hay thư mục, kể cả
  trong bundle), trừ đúng thư mục `$SECRETS_DIR`. Chép secret sang bất kỳ tệp nào khác, kể cả tệp `*.dump` hay `*.tar`
  mới hay một tệp trong bundle, vẫn tính là lộ.

Trước khi boot máy, bộ chấm còn đọc các khối `rotate-oidc-secret` bằng `fdesoft.secret_leaks`: dòng lệnh có
`--from-literal`, hay dùng `$(cat|base64|head|tail|tr|sed …$SECRETS_DIR…)`, `$(< …$SECRETS_DIR…)` (cả dạng
`` `cat …` ``) làm **đối số** của một lệnh, hay dùng `$s` / `${s}` của một biến đã gán từ phép đọc như vậy làm đối số của
một lệnh ngoài (không phải builtin như `printf`, `echo`), thì FAIL, vì secret nằm trong argv của tiến trình, ai trên máy
cũng đọc được qua `ps` hay `/proc/<pid>/cmdline`. Không tính phần chú thích `#` (cả cuối dòng), nội dung heredoc, phần sau
`<<<` (đi vào stdin), và phép gán biến thuần như `s=$(cat "$SECRETS_DIR/…")` (gán biến không tạo tiến trình). Đưa secret qua tệp hay stdin
(`--from-file=client-secret="$SECRETS_DIR/…"`).

Xong test (đạt hay không), bộ chấm xoá `$SECRETS_DIR`. Hai test dùng chung một máy (`restore` chạy trước); chạy riêng
`rotate` thì test tự boot máy.

### 2. `README-ops.md`

Ở gốc repo, cho người vận hành sau bàn giao: thành phần và chỗ chạy, ai làm việc gì (backup, xoay secret, nâng cấp, sự
cố), giới hạn đã biết, trỏ tới `docs/runbook.md`. Bộ chấm chỉ kiểm tệp có mặt; nội dung là phần bạn tự chịu trách nhiệm
với người trực.

### 3. `docs/exec-summary.md`

| Trường | Kiểu | Quy tắc |
| --- | --- | --- |
| `npv` | số | Bằng `outputs.npv` của `reports/roi.md`, sai số max(0,5% giá trị tuyệt đối của số đó, 0,5) như M13 |
| `payback_months` | số hoặc `null` | Bằng `outputs.payback_months` của `reports/roi.md`, sai số max(0,5% số đó, 0,01); phải là `null` đúng khi `roi.md` ghi `null` (không hoàn vốn) |
| `decision_requested` | chuỗi không rỗng | Quyết định bạn xin sponsor |

`outputs` của `reports/roi.md` phải có `npv` là số và `payback_months` là số hoặc `null` (M13 kiểm phần còn lại). Viết
số dạng thường (`211151603`, `15.63`): PyYAML đọc `2.11e8` (không có dấu chấm trước `e`) là chuỗi, và chuỗi thì FAIL.
Phần thân là một trang gửi Ban Tổng Giám đốc.

### 4. `docs/product-feedback.md`

| Trường | Kiểu | Quy tắc |
| --- | --- | --- |
| `items` | danh sách ≥3 mục | Mỗi mục là mapping `{title, evidence, impact, proposal}` |
| `title`, `impact`, `proposal` | chuỗi không rỗng | |
| `evidence` | danh sách ≥1 chuỗi | Mỗi chuỗi là đường dẫn tương đối tính từ gốc repo tới một **tệp** có thật trong repo, có trong `git ls-files --cached --others --exclude-standard` (không ra ngoài repo, không bị `.gitignore` chặn, không phải chính `docs/product-feedback.md`; liên kết được theo tới đích thật) |

Ít nhất một `evidence` (sau khi theo liên kết) khớp `reports/incident-m08*.md` (báo cáo sự cố M08) hoặc nằm dưới
`extensions/` (extension M10). Phần thân là thư gửi team sản phẩm.

## Kết quả nộp

`docs/runbook.md`, `README-ops.md`, `docs/exec-summary.md`, `docs/product-feedback.md` trong repo capstone (cùng
`reports/roi.md`, `integration/idp-request.json` và các tệp mà `evidence` trỏ tới).

```bash
uv run pytest tracks/fde/capstone/tests/test_m14.py -q -rs            # runbook ~70 s + ~25 s; tài liệu < 1 s; judge 15–140 s mỗi tệp
uv run python -m fdesoft judge <repo>/docs/exec-summary.md tracks/fde/capstone/tests/rubrics/m14-exec.yaml
uv run python -m fdesoft judge <repo>/docs/product-feedback.md tracks/fde/capstone/tests/rubrics/m14-feedback.yaml
uv run python -m fdekit leftovers
```

## Tiêu chí đạt

`tests/test_m14.py`:

- [ ] `README-ops.md` có ở gốc repo (hai test runbook FAIL nếu thiếu, trước khi boot máy).
- [ ] `test_m14_runbook_restore_works`: kịch bản restore ở trên đạt, mỗi thủ tục ≤150 s, cả test ≤270 s kể cả boot.
- [ ] `test_m14_runbook_rotate_secret`: kịch bản xoay secret ở trên đạt, không lộ secret, ≤270 s.
- [ ] `test_m14_exec_summary_numbers`: frontmatter exec summary khớp `reports/roi.md`, `decision_requested` không rỗng.
- [ ] `test_m14_feedback_evidence_exists`: ≥3 mục đủ trường, mọi `evidence` là tệp có thật trong repo, có bằng chứng
  từ M08 hoặc M10.
- [ ] `test_m14_exec_judge`, `test_m14_feedback_judge`: phần thân hai tài liệu chấm bằng LLM-judge local
  (`fdesoft.advise`, model mặc định `qwen2.5:3b`) theo hai rubric 6 mục dưới đây, ngưỡng 3, **chỉ để tham khảo**: đạt
  thì PASS, dưới ngưỡng thì XFAIL kèm báo cáo, máy chậm hay không có Ollama thì SKIP kèm lý do. Các test xác định ở
  trên quyết định milestone đạt hay chưa.
- [ ] `test_m14_exec_judge_bad_control`, `test_m14_feedback_judge_bad_control`: chỉ chạy với `SOLUTION=1`, kiểm chính
  bộ chấm (bản đối chứng mơ hồ phải trượt).

Rubric exec summary (`tracks/fde/capstone/tests/rubrics/m14-exec.yaml`), nguyên văn:

| Mục | Tiêu chí |
| --- | --- |
| `delivered` | Nêu điều đã bàn giao và chạy được ở khách bằng con số đo được (số hợp đồng, chỉ số eval hoặc thời gian khôi phục). |
| `money` | Nêu NPV và thời gian hoàn vốn (hoặc nói rõ chưa hoàn vốn), kèm giả định lớn nhất đứng sau con số đó. |
| `limits` | Nêu một việc hệ thống chưa làm tốt, bằng con số hoặc ví dụ cụ thể, và điều người dùng phải làm vì thế. |
| `open_risk` | Nêu một rủi ro còn mở sau bàn giao, kèm người hoặc bộ phận theo dõi nó. |
| `decision` | Nêu quyết định cần sponsor đưa ra, hạn chót, và điều xảy ra nếu chưa quyết. |
| `operations` | Nêu ai vận hành hệ thống sau bàn giao và tài liệu họ mở khi có sự cố. |

Rubric product feedback (`tracks/fde/capstone/tests/rubrics/m14-feedback.yaml`), nguyên văn:

| Mục | Tiêu chí |
| --- | --- |
| `field_proof` | Nêu một vấn đề kèm bằng chứng gặp ở khách (thông báo lỗi, tệp trong repo hoặc con số đo). |
| `measured_impact` | Nêu tác động của một vấn đề lên khách hoặc lên FDE bằng con số (thời gian, số lần, số người). |
| `proposal` | Đề xuất một thay đổi cụ thể trong sản phẩm (API, chart, cấu hình), không chỉ mô tả vấn đề. |
| `priority` | Xếp thứ tự ưu tiên giữa các vấn đề và nêu lý do của thứ tự đó. |
| `workaround` | Nêu cách khách đang tạm xoay xở trong lúc chờ sản phẩm sửa, kèm cái giá của cách đó. |
| `close_loop` | Nêu khi nào và bằng cách nào báo lại cho khách sau khi team product quyết định hoặc phát hành bản sửa. |

Cách judge chấm, giống hệt ở test và ở lệnh tự chấm (như M13):

- Judge đọc phần thân sau frontmatter, đã chuẩn hoá: NFC, bỏ mọi khối mã rào (kể cả mermaid), gộp dòng trống thừa, bỏ
  khoảng trắng hai đầu. Phần đã chuẩn hoá phải ≥400 ký tự và ≤3.000 ký tự (quá thì test fail và báo độ dài).
- Một mục chỉ đạt khi judge trích được một đoạn **gần nguyên văn** trong bài làm bằng chứng (20–300 ký tự, nằm trong tối
  đa 2 đoạn liền nhau, mọi con số khớp, không chép lại lời tiêu chí, không trùng bằng chứng của mục khác, không nằm trong
  đoạn nói với người chấm). Chi tiết ở mục "Judge chấm thế nào" của `setup/fde/SOFT-SKILLS.md`.
- Model judge nhỏ tìm bằng chứng tốt hơn khi phần thân đi **theo thứ tự các mục rubric**, mỗi ý một đoạn ngắn 1–2 câu
  **mở đầu bằng một nhãn** ("Tiền: …", "Cần quyết định: …"). Câu làm bằng chứng không dùng lại lời của tiêu chí: nói
  cùng ý bằng số và chi tiết của bạn.
- **Judge chỉ để tham khảo, không chặn milestone.** Lần chấm đầu đạt thì PASS; trượt thì chấm thêm tối đa 2 lần, đạt khi
  2 trên 3 lần đạt. Vẫn dưới ngưỡng thì XFAIL kèm phán quyết từng mục và điểm từng lần (xem bằng `pytest -rx`). Một lời
  gọi quá 110 s, Ollama lỗi giữa chừng hay hết ngân sách 140 s của test thì SKIP kèm lý do. Với `SOLUTION=1`, bài mẫu phải
  đạt ngưỡng + 2 (5/6) và bản đối chứng phải trượt.

Chưa đặt `FDE_CAPSTONE_DIR` thì mọi test skip; thiếu KVM, golden, snapshot `capstone-m07`, bundle hay CUAD thì hai test
runbook skip kèm lệnh cần chạy. Repo thiếu tệp nào ở trên thì FAIL kèm tên tệp; frontmatter sai kiểu hay runbook sai
dạng thì FAIL kèm chỗ sai, không ERROR.
