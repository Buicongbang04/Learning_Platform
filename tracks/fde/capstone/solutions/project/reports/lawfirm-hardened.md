# Cài trên máy siết bảo mật của phòng pháp chế (lawfirm-hardened)

Rocky Linux 8.10, SELinux enforcing, `fde` không sudo, không internet, Podman 4.9 rootless (linger bật), registry nội
bộ HTTP `10.0.2.101:5000`. Cài bằng `make install SITE=lawfirm-hardened`; unit quản lý: `systemctl --user
{status,restart} quillo.service` bằng `fde`.

## Lỗi gặp khi cài, theo thứ tự

| # | Triệu chứng | Nguyên nhân | Installer xử lý |
| --- | --- | --- | --- |
| 1 | `sudo` đòi mật khẩu | Tài khoản dịch vụ không có sudo (baseline) | Installer Podman chạy bằng `fde`, chỉ ghi trong home |
| 2 | `python3: command not found` | Rocky tối giản chỉ có `/usr/libexec/platform-python` 3.6 | Dò cả hai, mã kiểm manifest viết cho 3.6 |
| 3 | `docker: command not found` | Chỉ có Podman | `podman load`, chuẩn hoá tên image (`localhost/`, `docker.io/library/`) |
| 4 | `server gave HTTP response to HTTPS client` khi push | Registry HTTP chưa khai insecure cho Podman | `~/.config/containers/registries.conf` của user |
| 5 | compose không tìm thấy `/var/run/docker.sock` | `podman.socket` của user chưa bật | `systemctl --user enable --now podman.socket`, `DOCKER_HOST` trỏ socket của user |
| 6 | `llm`/`embed`: `failed to load model` | SELinux: `container_t` không đọc `user_home_t` | `models:/models:ro,z` (hai container dùng chung) |
| 7 | `api` "unexpected health status" | Image OCI mất `HEALTHCHECK` dưới Podman | Healthcheck khai trong `compose.site.yaml` |
| 8 | `worker`: inbox không ghi được với uid 10001 | uid trong user namespace khác uid ngoài host | `podman unshare chown 10001:10001` |
| 9 | Dịch vụ không tự lên lại | Rootless không có daemon | Unit `quillo.service` (`systemd --user`, enabled) |

## Những gì installer ghi ra máy (để IT duyệt)

- `~/quillo/releases/1.0.0/` (bản giải nén, khớp `manifest.json`), `~/quillo/bin/docker-compose`, `~/quillo/site/1.0.0/compose.site.yaml`,
  `~/quillo/data/inbox/`, `~/quillo/current`, `~/quillo/quillo.env` (0600, mật khẩu sinh tại chỗ), `~/quillo/install.log`.
- `~/.config/containers/registries.conf` (thêm một mục `[[registry]]`, có bản `.bak-quillo` nếu tệp đã tồn tại).
- `~/.config/systemd/user/quillo.service` và symlink enable; `podman.socket` của user được bật.
- Image trong kho Podman của `fde` (`~/.local/share/containers`), image trên registry nội bộ.

Không có gì ngoài home của `fde`; SELinux vẫn enforcing, không container nào privileged hay tắt nhãn.
