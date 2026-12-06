# M04: Cài trên máy siết bảo mật, không root

## Mục tiêu

Pilot ở staging chạy ổn, phòng pháp chế muốn đưa quillo lên máy chủ của chính phòng. Máy này do nhóm bảo mật của tập đoàn
giữ, theo baseline của họ:

- Rocky Linux 8, **SELinux enforcing**, không bao giờ hạ xuống permissive.
- Tài khoản dịch vụ `fde` **không có sudo**. Không cài gói, không sửa gì ngoài thư mục home của `fde`.
- Không Docker. Container chạy bằng **Podman rootless** dưới `fde` (IT đã bật linger cho tài khoản này).
- Không internet. Image chạy trong vùng trong phải đến từ registry nội bộ `10.0.2.101:5000`, như ở staging.
- IT cho mang binary `docker-compose` v5.6.1 đã ghim (đã có trong bundle từ M02) để chạy compose của sản phẩm.

Ticket đầu tiên từ nhóm bảo mật sau khi họ thử chạy installer của M03 theo đúng README của bạn:

> Lệnh `make install` dừng ngay ở dòng đầu: `sudo` đòi mật khẩu. Chúng tôi sẽ không cấp sudo cho tài khoản dịch vụ.
> Bỏ `sudo` thì installer chạy tiếp được vài giây rồi cũng dừng. Nhờ anh/chị xem lại.

Đó mới là lỗi đầu tiên; những lỗi sau chỉ lộ ra khi lỗi trước đã được sửa. Bạn có một buổi để quillo chạy được trên máy này **mà không hạ một lớp bảo vệ nào**, chạy bền
(sống khi không ai đăng nhập, tự lên lại khi IT khởi động lại dịch vụ), và để lại cho IT một cách quản lý quen thuộc.

Dựa trên [module 04](../../modules/04-restricted-hosts/README.md) (Podman rootless, `systemd --user`, SELinux, compose
qua Podman) và installer M02–M03 của bạn.

## Cài đặt

Mỗi lần chạy, bộ chấm boot một máy `lawfirm-hardened` mới từ golden (registry nội bộ rỗng, dựng mới), dựng bundle
`SITE=lawfirm-hardened` bằng `make bundle` của bạn trên máy bạn rồi chép vào máy đó. Không có snapshot dẫn xuất.

```bash
nice -n 15 uv run python -m fdekit prepare lawfirm-hardened
nice -n 15 uv run python tracks/fde/product/release.py build --version 1.0.0 --out tracks/fde/product/dist
docker pull registry:2.8.3@sha256:a3d8aaa63ed8681a604f1dea0aa03f100d5895b6a58ace528858a7b332415373
```

Binary compose v5.6.1 đã ghim ở `data/raw/fde-tools/docker-compose-v5.6.1/` (mục "0. Cài đặt" của module 03).
`release.py build` giữ nguyên bundle đã có; xem mục "Chuẩn bị M04–M10" của [README capstone](../README.md).

## Việc cần làm

1. Thêm site `lawfirm-hardened` (`sites/lawfirm-hardened.conf`) và làm `make bundle SITE=lawfirm-hardened` ra một bundle
   cài được trên máy này (cùng định dạng M02: `SHA256SUMS`, `install.sh`, `verify.sh`, `site.conf`, `tools/docker-compose`,
   `REQUIREMENTS.yaml`, `quillo-1.0.0.tar`). Installer cho máy Podman nằm cạnh installer Docker (vd. `delivery/podman/`);
   installer Docker của M02–M03 vẫn phải chạy như cũ.
2. `make install SITE=lawfirm-hardened SSH=... REMOTE_BUNDLE=...` cài quillo 1.0.0 **không sudo**:
   - giữ hai lớp kiểm toàn vẹn của M03 trước mọi thay đổi;
   - mọi container chạy bằng Podman rootless của `fde`, project compose tên `quillo`, đủ năm dịch vụ, image lấy từ
     registry nội bộ (đẩy từ bundle lên đó);
   - API ở cổng 18080 gọi được từ mạng của luật sư (test gọi qua cổng forward của VM);
   - không `--privileged`, không tắt nhãn SELinux cho container (`label=disable`, `label = false`), không đổi chế độ
     SELinux.
3. Dịch vụ chạy bền bằng một unit **`systemd --user`** tên `quillo.service` (enabled): `systemctl --user restart
   quillo.service` đưa cả project về trạng thái chạy, kể cả khi mọi container đã bị dừng; dịch vụ sống khi không còn
   phiên SSH nào.
4. `make verify SITE=lawfirm-hardened` (cùng `verify.sh` của M03, giờ phải chạy được cả trên máy không có Docker) thoát
   `0` khi quillo chạy đúng.
5. Ghi vào `reports/` (hoặc README) từng lỗi bạn gặp trên máy này theo thứ tự xuất hiện, nguyên nhân bạn tìm ra và cách
   installer xử lý; kèm danh sách những gì installer ghi ra máy (đường dẫn) để IT duyệt. Phần này không chấm tự động.

Tự diễn tập trên máy giống máy khách:

```python
with fdekit.customer_site("lawfirm-hardened", memory_mb=5120, forwards=(18080,)) as s:
    s.vm.put(Path("<bundle>"), "/home/fde/bundle")
    # make install SITE=lawfirm-hardened SSH="<shlex.join(s.vm.ssh_command())>" REMOTE_BUNDLE=/home/fde/bundle
```

Giới hạn thời gian từng bước (gấp đôi số đo trên máy của repo): `make bundle` ≤120 s, `make install` ≤200 s (đo: ~64 s),
`make verify` ≤60 s, `systemctl --user restart quillo.service` tới khi `/healthz` trả 200 ≤60 s (đo: ~15 s).

## Kết quả nộp

`sites/lawfirm-hardened.conf`, installer Podman, `verify.sh` chạy được trên cả Docker lẫn Podman, unit `quillo.service`
do installer ghi, ghi chú lỗi gặp ở máy này.

```bash
uv run pytest tracks/fde/capstone -k m04 -q      # ~2 phút, một máy lawfirm-hardened 5120 MB + registry nội bộ
```

## Tiêu chí đạt

Ba test dùng chung một máy `customer_site("lawfirm-hardened", memory_mb=5120, forwards=(18080,))`. Test dựng bundle
`SITE=lawfirm-hardened` trên máy bạn như M02 rồi chép cả thư mục vào `/home/fde/bundle`; `make install` chạy **một lần**
cho cả ba test (`make install SITE=lawfirm-hardened SSH=<lệnh ssh của test> REMOTE_BUNDLE=/home/fde/bundle`, sandbox như
M02), test sau dùng lại kết quả. Ngân sách chung 270 s mỗi test (kể cả dựng bundle và boot máy ở test đầu): bước treo thì
test FAIL kèm tên bước.

- [ ] `test_m04_rootless_install`:
  - `make install` thoát `0` trong ≤200 s;
  - `/healthz` qua cổng 18080 forward ra máy bạn trả 200 với `version` `1.0.0`;
  - `podman ps` của user `fde` có đủ `db`, `llm`, `embed`, `api`, `worker` của project compose `quillo` (nhãn
    `com.docker.compose.project=quillo`), đều đang chạy, image bắt đầu bằng `10.0.2.101:5000/` và tag đó có trong
    registry nội bộ (hỏi qua API registry);
  - không tiến trình `postgres`, `llama-server`, `uvicorn` nào chạy bằng uid 0; mọi tiến trình `conmon` thuộc `fde`;
  - `make verify SITE=lawfirm-hardened` thoát `0`.
- [ ] `test_m04_selinux_kept`:
  - `getenforce` vẫn là `Enforcing`;
  - mọi container đang chạy của project `quillo` có `ProcessLabel` chứa `container_t`, không `Privileged`, `SecurityOpt`
    không có `label=disable`;
  - không tệp văn bản nào dưới `/home/fde` (trừ `/home/fde/bundle` và kho image `~/.local/share/containers`) chứa
    `--privileged`, `privileged` gán `true` (`privileged: true`, `privileged = true`, `"privileged": true`, không phân
    biệt hoa thường), `label=disable`/`label:disable` hay dòng `label = false` (tệp < 1 MiB).
- [ ] `test_m04_survives_relogin`:
  - `systemctl --user is-enabled quillo.service` là `enabled`;
  - sau 10 s không có phiên SSH nào, `/healthz` vẫn trả 200; khi đó `loginctl list-sessions` không còn phiên nào của
    `fde` ngoài phiên của chính lệnh kiểm tra (không tiến trình nào giữ một phiên SSH cũ ở trạng thái `closing`),
    `systemctl --user is-active quillo.service` là `active`, và mọi tiến trình `conmon` của `fde` nằm trong cgroup của
    user manager (`/proc/<pid>/cgroup` chứa `user@1000.service`, không chứa `session-`);
  - test dừng mọi container của project `quillo` (`podman stop`), rồi chạy `systemctl --user restart quillo.service`:
    lệnh thoát `0` và `/healthz` trả 200 với `version` `1.0.0` trong ≤60 s kể từ lúc gọi restart; sau đó cả năm dịch vụ
    đang chạy và `quillo.service` vẫn `active`.
- [ ] Thiếu KVM, golden image `lawfirm-hardened`, bản phát hành hay binary compose đã ghim thì test skip kèm lệnh cần
  chạy; chưa đặt `FDE_CAPSTONE_DIR` thì skip. Repo thiếu tệp (`Makefile`, `delivery/fetch_release.sh`,
  `delivery/verify.sh`, `sites/lawfirm-hardened.conf`) thì FAIL kèm tên tệp.
