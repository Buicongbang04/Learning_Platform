# Runbook: khôi phục quillo từ bản backup đêm (Bệnh viện, máy `hospital`)

Dùng khi: quillo trả `/healthz` 503 vì database mất hoặc hỏng (volume dữ liệu Postgres bị xoá, đĩa hỏng), và có bản
backup đêm do `ops/backup.sh` ghi ở `/home/fde/backups`. Không dùng khi database vẫn còn dữ liệu đúng: khi đó gọi nhóm
triển khai trước, vì `restore.sh --force` ghi đè toàn bộ.

- Người chạy: trực vận hành của Phòng CNTT bệnh viện, tài khoản `fde` trên máy chạy quillo.
- Thời gian: khoảng 2 phút. Trong lúc chạy, bác sĩ và Phòng Vật tư không dùng được quillo.
- Mất dữ liệu: những gì nạp sau bản backup gần nhất (tối đa một ngày). Ghi lại để báo người dùng ở bước 5.

## 1. Chọn bản backup và kiểm nó trước khi chạm vào gì

Lấy bản mới nhất theo tên (tên chứa giờ UTC lúc backup), kiểm sha256. Sai sha256 thì **dừng**, gọi nhóm triển khai; không
thử bản cũ hơn khi chưa ai quyết định mất thêm dữ liệu.

```sh runbook
cd /home/fde/backups
latest=$(ls -1 quillo-*.dump | sort | tail -n 1)
echo "bản backup sẽ dùng: $latest"
sha256sum -c "$latest.sha256"
```

## 2. Dừng api và worker, dựng lại container database

Dừng api và worker để không ai ghi vào database trong lúc khôi phục. Database mới khởi tạo trên volume rỗng; chờ tới khi
Postgres nhận kết nối TCP (lúc khởi tạo, Postgres chạy tạm một bản chỉ nghe socket nội bộ rồi khởi động lại).

```sh runbook
cd /home/fde/quillo-1.0.0
docker compose stop api worker
docker compose up -d db
i=0
until docker compose exec -T db pg_isready -q -h 127.0.0.1 -U quillo -d quillo; do
    i=$((i + 1))
    [ "$i" -lt 60 ] || { docker compose logs --tail 30 db; exit 1; }
    sleep 2
done
```

## 3. Khôi phục

`ops/restore.sh` kiểm sha256 lần nữa, từ chối nếu database đang có tài liệu (không dùng `--force` ở runbook này) và
chạy `pg_restore` trong một transaction: lỗi giữa chừng thì database giữ nguyên.

```sh runbook
cd /home/fde/quillo-1.0.0
latest=$(ls -1 /home/fde/backups/quillo-*.dump | sort | tail -n 1)
ops/restore.sh "$latest"
```

## 4. Bật lại và kiểm như người dùng

Kiểm bằng đúng đường người dùng đi: `/healthz` qua cổng 18080, rồi danh sách tài liệu qua API phải bằng số tài liệu
trong database. Máy có proxy công ty trong `/etc/environment`; `--noproxy '*'` giữ lệnh kiểm không đi vòng qua proxy kể cả
khi IT đổi `no_proxy`.

```sh runbook
cd /home/fde/quillo-1.0.0
docker compose up -d api worker
i=0
until curl -fsS --noproxy '*' -m 5 -o /dev/null http://127.0.0.1:18080/healthz; do
    i=$((i + 1))
    [ "$i" -lt 45 ] || { docker compose ps; docker compose logs --tail 30 api; exit 1; }
    sleep 2
done
token=$(sed -n 's/^QUILLO_ADMIN_TOKEN=//p' .env)
db=$(docker compose exec -T db psql -X -q -At -U quillo -d quillo -c 'SELECT count(*) FROM documents')
api=$(curl -fsS --noproxy '*' -m 20 -H "Authorization: Bearer $token" http://127.0.0.1:18080/api/documents \
    | python3 -c 'import json, sys; print(len(json.load(sys.stdin)))')
echo "database: $db tài liệu, api: $api tài liệu"
[ "$db" -gt 0 ] && [ "$db" = "$api" ]
```

## 5. Sau khi chạy

- Báo Phòng Vật tư: quillo chạy lại lúc nào, dữ liệu khôi phục tới giờ của bản backup (tên tệp), những hợp đồng nạp sau
  giờ đó cần nạp lại.
- Giữ nguyên `/home/fde/backups`: không xoá, không đổi tên bản đã dùng.
- Mở ticket với nhóm triển khai kèm `docker compose logs --since 2h db api` để tìm vì sao volume mất.

## Nếu một bước lỗi

| Bước | Dấu hiệu | Làm gì |
| --- | --- | --- |
| 1 | `sha256sum: WARNING: 1 computed checksum did NOT match` | Dừng. Gọi nhóm triển khai; quyết định dùng bản cũ hơn là quyết định mất thêm dữ liệu |
| 2 | Hết 60 lần thử mà Postgres chưa nhận kết nối | Xem log in ra; thường là đĩa đầy (`df -h /`) |
| 3 | `restore: database quillo đang có ... tài liệu` | Database không rỗng: không phải sự cố runbook này xử lý. Dừng, gọi nhóm triển khai |
| 4 | `/healthz` không lên sau 45 lần thử | `docker compose ps`; api phụ thuộc db, llm, embed đều healthy |
