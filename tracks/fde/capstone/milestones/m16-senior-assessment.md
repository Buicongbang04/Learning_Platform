# M16: Đánh giá độc lập mức senior trên khách mới

## Mục tiêu

Công ty bán quillo cử bạn sang một khách mới, lần này **một mình** và không có đề từng bước:

> Công ty bảo hiểm (hư cấu) muốn trợ lý rà soát hợp đồng tái bảo hiểm cho phòng tái bảo hiểm, dữ liệu thử là một phần
> CUAD. IT của họ tự quản máy chủ: họ cấp một VM và một tài khoản dịch vụ `fde` (SSH bằng khoá), cửa sổ bảo trì vào cuối
> tuần. Họ muốn sau hai tuần có quillo chạy được, một runbook họ tự vận hành được, và một buổi bàn giao.

Bạn đi trọn một vòng hợp đồng: khảo sát máy, cài, xử lý sự cố đầu tiên sau bàn giao thử, bàn giao, rồi gói cả repo
capstone thành portfolio. Đề **không** nói máy có gì khác thường: tìm ra là việc của bạn.

**Chấm dựa trên tự giác** (như M08): đừng đọc `setup/fde/profiles/insurer.yaml`, `setup/fde/cloud-init/insurer.sh`,
`setup/fde/README.md` mục `insurer`, hay `tracks/fde/capstone/solutions/` trước khi tự survey và cài xong. Thông báo lỗi
của bộ chấm cũng nói khá nhiều; đọc nó như ticket của khách, không như đáp án.

Dựa trên toàn bộ capstone M00–M15, đặc biệt M01 (survey), M03–M04 (cài, Podman rootless), M08 (support bundle, báo cáo
sự cố), M14 (runbook chạy được), và [module 20](../../modules/20-fde-interview/README.md) (tổng hợp portfolio).

## Cài đặt

```bash
nice -n 15 uv run python -m fdekit prepare insurer                                           # ~90 s, ~1,1 GiB
nice -n 15 uv run python tracks/fde/product/release.py build --version 1.0.0 --out tracks/fde/product/dist
uv run python data/download_dataset.py cuad
nice -n 15 uv run python -m fdekit derive capstone-m16                                       # ~70–90 s, ~2,7 GiB
```

`capstone-m16` là máy của khách sau khi quillo 1.0.0 đã được cài bằng **lời giải tham chiếu** và nạp 4 hợp đồng ngắn: dùng
cho phần sự cố và runbook (bạn không phải cài lại ở đó). Survey và cài luôn bắt đầu từ máy sạch. Lời giải tham chiếu,
bundle, CUAD hay golden đổi thì test skip kèm đúng lệnh `derive`. Judge cần Ollama như M11–M15
([setup/fde/SOFT-SKILLS.md](../../../../setup/fde/SOFT-SKILLS.md)).

## Việc cần làm

1. **Survey.** Chạy `survey/site_survey.sh` của bạn (M01) trên máy khách, kiểm thêm bằng tay những gì survey chưa đo,
   rồi viết **`reports/site-survey-insurer.md`** gửi IT: frontmatter có `blockers` và `warnings` (danh sách, có thể rỗng),
   mỗi mục `{check, detail}`; `detail` ≥20 ký tự nói điểm đó ảnh hưởng gì và bạn xử lý thế nào; `check` là một tên trong
   bảng dưới. Bộ chấm chạy `survey/site_survey.sh` trên một máy sạch và so 13 khoá như M01 (proxy của khách là
   `http://10.0.2.100:3128`), rồi kiểm báo cáo có nêu **mọi** điểm khác thường của máy này mà việc cài và vận hành quillo
   phải tính tới. Nêu thêm điểm không có thật không bị trừ, nhưng IT sẽ hỏi.

   | `check` | Nghĩa |
   | --- | --- |
   | `sudo` | quyền root, sudo |
   | `egress`, `proxy` | đường ra internet, proxy |
   | `tls-inspection` | proxy giải mã TLS, CA nội bộ |
   | `tmp-noexec` | tuỳ chọn mount của `/tmp` |
   | `nofile` | giới hạn số tệp mở |
   | `podman-socket`, `linger` | socket API và user manager của Podman rootless |
   | `selinux`, `runtime`, `registry` | SELinux, container runtime, registry nội bộ |
   | `disk`, `mem`, `cpu`, `glibc`, `gpu` | tài nguyên và thư viện |

2. **Cài.** Thêm `sites/insurer.conf` và mọi thứ installer của bạn cần để `make bundle SITE=insurer` rồi
   `make install SITE=insurer SSH=<lệnh ssh> REMOTE_BUNDLE=/home/fde/bundle` cài được quillo 1.0.0 trên máy sạch (bộ
   chấm dựng bundle trên máy bạn và chép sang như M03–M04). Sau cài: `/healthz` 200 đúng version; đủ 5 dịch vụ của project
   compose `quillo` chạy dưới Podman rootless của `fde` (không tiến trình quillo nào chạy bằng root); quillo tự lên lại khi
   máy khởi động (unit `systemctl --user` tên `quillo.service`, enabled). **Chạy lại `make install`** cùng bundle phải
   thoát 0 và giữ nguyên container `db` đang chạy (không dựng lại database).

3. **Sự cố sau bàn giao thử.** Tuần đầu, sau đợt bảo trì cuối tuần của IT, ticket đến:

   > Ticket #882 (IT công ty bảo hiểm, thứ Hai 08:40): Sau đợt bảo trì định kỳ cuối tuần (vá hệ điều hành, script tuân
   > thủ, dọn dẹp, khởi động lại dịch vụ), quillo không trả lời: phòng tái bảo hiểm không hỏi được, không nạp được hợp
   > đồng mới. IT không đổi gì của quillo. Đính kèm: support bundle.

   Cách duy nhất bạn nhìn vào máy là **support bundle**: `make support-bundle SITE=insurer SSH=<lệnh ssh> OUT=<tệp>.tar.gz`
   chạy script của bạn trên máy khách bằng `fde`. Script cũ của M08 viết cho k3s; máy này không có `kubectl`. Luật như
   M08: chỉ đọc (không sửa container, unit hay tệp nào; thư mục tạm dọn sạch kể cả khi lỗi; storage và cache của Podman
   dưới `~/.local/share/containers`, `~/.cache`, `~/.config/containers` và tệp tạm tên số của Podman trong `/var/tmp`
   không tính), không root, ≤120 s, **không mang secret** dưới dạng thô hay base64 (giá trị trong `~/quillo/quillo.env`,
   env của container, secret IT để lại trong journal hay lịch sử shell). Điều tra hai bước như M08:
   - **Lần 1** (chưa đặt `FDE_M16_SEED`): `uv run pytest tracks/fde/capstone -k m16_incident -q -rs`. Bộ chấm chọn seed,
     dựng sự cố, chạy `make support-bundle` của bạn, lưu ticket và bundle ở `.fde-lab/capstone-m16/<seed>/run-<n>/`, ghi
     seed vào `.fde-lab/capstone-m16/seeds.jsonl` rồi FAIL kèm hướng dẫn.
   - Viết **`reports/incident-m16.md`** chỉ từ bundle, cùng định dạng M08 (`cause` trong bảng nguyên nhân của M08,
     `evidence` 2–8 dòng có nguyên văn trong bundle, `fix`, `prevention` ≥20 ký tự). Ở khách này IT không gõ lệnh giúp:
     `customer_commands` rỗng hoặc bỏ.
   - **Lần 2**: `FDE_M16_SEED=<seed> uv run pytest tracks/fde/capstone -k m16_incident -q -rs` dựng lại đúng sự cố, thu
     bundle mới và chấm báo cáo trên bundle đó. Seed chưa được cấp trên máy này thì FAIL ngay.

   Mọi sự cố đều do môi trường của khách, không phải lỗi của quillo hay repo của bạn.

4. **Runbook IT tự vận hành.** **`docs/m16/runbook.md`** có khối ` ```sh runbook:backup ` và ` ```sh runbook:restore `
   (luật rào như M14, đọc bằng `fdesoft.runbook_blocks`; khối lạ hay thiếu thì FAIL trước khi boot). Bộ chấm chạy từng khối
   trên `capstone-m16` qua một phiên SSH mới bằng `sh -eu`, env **chỉ có** `HOME`, `PATH`, `LANG` (như cron hay công cụ
   vận hành của IT), mỗi thủ tục ≤150 s:
   - `backup` tạo ít nhất một tệp mới không rỗng dưới `/home/fde` và không thêm database, bảng, view hay large object nào
     trong Postgres;
   - bộ chấm xoá một tài liệu, chạy `restore`; trong 20 s sau khối cuối, `/healthz` phải trả 200 (runbook tự chờ quillo
     chạy lại), số tài liệu, số chunk và `id@created_at` của mọi tài liệu khớp lúc backup.

5. **Bàn giao.** **`docs/m16/handover.md`**: frontmatter

   | Trường | Quy tắc |
   | --- | --- |
   | `site` | `insurer` |
   | `version` | bằng `QUILLO_VERSION` trong `delivery/release.lock` |
   | `runtime`, `port` | bằng `QUILLO_RUNTIME` (mặc định `docker`) và `QUILLO_PORT` của `sites/insurer.conf` |
   | `open_risks` | ≥2 mục `{risk, owner, mitigation}`, chuỗi khác rỗng |
   | `contacts` | ≥2 mục `{role, name}` |
   | `next_steps` | danh sách chuỗi khác rỗng |

   Phần thân 400–3.000 ký tự gửi IT và trưởng phòng tái bảo hiểm, chấm bằng judge. **`reports/m16-timeline.md`**:
   frontmatter `phases` đúng 4 mục theo thứ tự `survey`, `install`, `incident`, `handover`, mỗi mục `{phase, start, end}`
   (ngày `YYYY-MM-DD`), `start ≤ end`, pha sau không bắt đầu trước khi pha trước kết thúc.

6. **Portfolio.** README của repo có phần **`## Case study M16`** kể vòng hợp đồng này và link tới **mọi** báo cáo
   `reports/*.md` đang có trong repo (M01–M16). Kiểm của M00 (repo tự chứa, không secret, `.gitignore` đúng) chạy lại trên
   cả repo.

Rubric phần thân `docs/m16/handover.md` (`tracks/fde/capstone/tests/rubrics/m16-handover.yaml`), nguyên văn:

| Mục | Tiêu chí |
| --- | --- |
| `running_state` | Nêu quillo đang chạy ở máy nào, bản nào, dưới tài khoản và cơ chế nào, kèm ít nhất một con số đo được (thời gian cài, số tài liệu hoặc thời gian khôi phục). |
| `site_quirks` | Nêu ít nhất hai điểm khác thường của máy khách đã ảnh hưởng việc cài hay vận hành, và cách đã xử lý từng điểm. |
| `incident_lesson` | Nêu sự cố đã gặp sau bàn giao thử, nguyên nhân gốc nằm ở môi trường của khách, và việc IT khách cần làm để không lặp lại. |
| `recovery` | Nêu thủ tục backup và restore, tần suất, thời gian chạy và ai chạy. |
| `risk_owner` | Nêu một rủi ro còn mở kèm người theo dõi và hạn xử lý. |
| `next_step` | Nêu bước tiếp theo cụ thể có mốc ngày và người nhận việc. |

## Kết quả nộp

Trong repo capstone: `sites/insurer.conf` (và phần installer bạn sửa), `reports/site-survey-insurer.md`,
`reports/incident-m16.md`, `support/` (nhánh Podman), `docs/m16/runbook.md`, `docs/m16/handover.md`,
`reports/m16-timeline.md`, phần `## Case study M16` trong `README.md`.

```bash
uv run pytest tracks/fde/capstone/tests/test_m16.py -q -rs     # mỗi test ≤300 s; cả file khoảng 4 phút trên máy của repo
```

## Tiêu chí đạt

`tests/test_m16.py` (mỗi test một máy riêng, ngân sách 270 s):

- [ ] `test_m16_survey`: survey khớp máy sạch, báo cáo nêu đủ điểm khác thường (khoảng 10 s).
- [ ] `test_m16_install`: cài trên máy sạch, chạy lại giữ nguyên database (khoảng 70 s).
- [ ] `test_m16_incident`: bundle chỉ đọc, không secret, báo cáo đúng nguyên nhân với dấu vết trực tiếp (khoảng 35 s).
- [ ] `test_m16_handover_runbook`: backup và restore chạy được từ env rỗng, dữ liệu về đúng bản backup (khoảng 35 s).
- [ ] `test_m16_handover_docs`, `test_m16_portfolio`: các quy tắc ở mục 5 và 6 (dưới 5 s).
- [ ] `test_m16_handover_judge`: LLM-judge local theo rubric trên, ngưỡng 3, **chỉ để tham khảo** như M13–M15.
- [ ] `test_m16_judge_bad_control`: chỉ chạy với `SOLUTION=1`, bản bàn giao chung chung phải trượt.

Chưa đặt `FDE_CAPSTONE_DIR` thì mọi test skip. Repo thiếu tệp thì FAIL kèm tên tệp, không ERROR.
