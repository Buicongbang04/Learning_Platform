# Runbook vận hành quillo ở công ty bảo hiểm (insurer)

Dành cho người trực của IT công ty bảo hiểm và FDE kế nhiệm. quillo chạy bằng Podman rootless dưới tài khoản dịch vụ
`fde` (không sudo), compose do unit `systemctl --user` tên `quillo.service` quản, tự lên lại khi máy khởi động (linger đã
bật). Mọi lệnh chạy bằng user `fde`, không cần root.

Mỗi khối ` ```sh runbook:<thủ tục> ` là một bước chạy được nguyên văn, kể cả từ cron hay công cụ vận hành không mang biến
môi trường của phiên đăng nhập (chỉ có `HOME`, `PATH`, `LANG`): khối tự đặt `XDG_RUNTIME_DIR`, vì thiếu biến này Podman
rootless tìm container ở chỗ khác và báo "không có container nào". Khối nào thoát khác 0 thì dừng, đọc mục "Khi một bước
lỗi".

```bash
ssh fde@quillo-insurer "sh -eu -s" < khoi.sh
```

## Backup database

Chạy hằng đêm và trước mọi thay đổi có rủi ro dữ liệu (nâng cấp, restore, sửa tay database). Mất dưới 10 giây, không
gián đoạn người dùng. Bản backup là `~/quillo/backups/quillo-<giờ UTC>.dump` kèm `.dump.sha256`, mode 0600: nó chứa toàn
văn hợp đồng tái bảo hiểm, không chép ra khỏi máy. `backup.sh` của sản phẩm từ chối chạy khi đĩa trống dưới hai lần cỡ
database.

```sh runbook:backup
export XDG_RUNTIME_DIR="/run/user/$(id -u)"
db=$(podman ps -q --filter label=com.docker.compose.project=quillo --filter label=com.docker.compose.service=db)
[ -n "$db" ] || { echo "container db của quillo không chạy (systemctl --user status quillo.service)" >&2; exit 1; }
sh "$HOME/quillo/current/ops/backup.sh" --exec "podman exec -i $db" "$HOME/quillo/backups"
ls -l "$HOME/quillo/backups" | tail -n 4
```

## Restore từ bản backup mới nhất

Dùng khi tài liệu trong quillo bị xoá hay hỏng. Restore **ghi đè toàn bộ** database bằng bản backup mới nhất: hợp đồng nạp
sau giờ của bản đó sẽ mất và phải nạp lại. Người dùng không dùng được quillo khoảng 30 giây (api và worker dừng trong lúc
restore). Báo phòng tái bảo hiểm trước khi chạy.

```sh runbook:restore
export XDG_RUNTIME_DIR="/run/user/$(id -u)"
dump=$(ls -1 "$HOME"/quillo/backups/quillo-*.dump | sort | tail -n 1)
echo "restore từ $dump"
cid() { podman ps -aq --filter label=com.docker.compose.project=quillo --filter "label=com.docker.compose.service=$1"; }
db=$(podman ps -q --filter label=com.docker.compose.project=quillo --filter label=com.docker.compose.service=db)
[ -n "$db" ] || { echo "container db của quillo không chạy" >&2; exit 1; }
podman stop -t 20 $(cid api) $(cid worker) > /dev/null
sh "$HOME/quillo/current/ops/restore.sh" --force --exec "podman exec -i $db" "$dump"
podman start $(cid worker) $(cid api) > /dev/null
port=$(sed -n 's/^QUILLO_PORT=//p' "$HOME/quillo/quillo.env")
n=0
until curl -q -fsS --noproxy '*' -m 5 -o /dev/null "http://127.0.0.1:$port/healthz"; do
    n=$((n + 1))
    [ "$n" -le 60 ] || { echo "quillo chưa trả /healthz 200 sau 120 s" >&2; exit 1; }
    sleep 2
done
echo "quillo đã chạy lại trên bản backup $dump"
```

## Khi một bước lỗi

- `backup.sh` báo thiếu chỗ: xem `df -h /` và `du -xh -d 3 ~`. Đĩa đầy vì thư mục không thuộc quillo (spool của agent
  log, tệp tạm của IT) thì báo IT dọn, đừng tự xoá; dọn bản backup cũ trong `~/quillo/backups` (giữ ít nhất 3 bản).
- Restore dừng ở `restore.sh` (sha256 sai, `pg_restore` lỗi): database giữ nguyên như trước (một transaction). api và
  worker đang dừng: chạy `podman start` hai container đó (dòng `podman start` của khối) rồi gọi FDE.
- `/healthz` không lên sau restore: `systemctl --user status quillo.service`, `podman ps -a`, `podman logs --tail 50
  quillo-api-1`; nếu llm hay embed báo `Permission denied` khi mở model thì quyền thư mục `~/quillo` đã bị đổi (xem
  `docs/m16/handover.md`, mục rủi ro).
