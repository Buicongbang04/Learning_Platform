---
title: "Kiểm bundle cập nhật air-gapped: chữ ký ngưỡng, chống hạ bản, hạn dùng"
level: basic
services: []
files:
  - path: starter/verify_update.py
    note: Hàm verify_update cần viết
  - path: tests/test_verify_update.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/18-system-design-fde/exercises/basic/02-verify-update -q
---

## Mục tiêu

Site air-gapped nhận bản cập nhật qua USB hay ổ chia sẻ nội bộ. Ai cầm được USB đều có thể thay tệp, chép manifest cũ
(hạ bản về bản có lỗ hổng), đưa vào một gói cũ đã quá hạn, hay ghép chữ ký của bản này với manifest của bản khác. Module 02
bài basic 01 đã kiểm sha256 của bundle sản phẩm; bài này thêm phần chữ ký ngưỡng, phiên bản đơn điệu và hạn dùng. Bài này viết bước kiểm của installer theo tinh thần TUF (The Update Framework): chữ ký **ngưỡng** k trên n khoá, phiên
bản đơn điệu, hạn dùng, sha256 của từng tệp.

## Đề bài

Viết `verify_update(bundle, trusted, threshold, installed, now, product="quillo")` trong `starter/verify_update.py`, dùng
`cryptography` (đã có trong môi trường):

- `bundle`: thư mục gồm `manifest.json`, `signatures.json` và các tệp. `trusted`: dict `key_id → khoá công khai Ed25519`
  (32 byte raw). `threshold`: số nguyên (không phải `bool`) trong `1 … len(trusted)`, sai thì `ValueError`. `installed`:
  phiên bản đang cài. `now`: `datetime` có múi giờ.
- `manifest.json`: object `{"product", "version": "X.Y.Z", "expires": "<ISO 8601 có múi giờ>", "artifacts": {"<đường dẫn
  tương đối>": {"sha256", "size"}}}`. `signatures.json`: list `{"key_id", "sig": <base64 của chữ ký Ed25519 trên **đúng
  các byte** của manifest.json>}`.
- Hạn dùng ở đây chặn việc **cài** một gói đã quá hạn. Nó không tự phát hiện "freeze" (khách bị giữ mãi ở một bản vì không
  ai đưa gói mới vào): việc đó cần hệ thống đang chạy tự báo động khi manifest của bản **đang cài** quá `expires`.
- Kiểm **theo đúng thứ tự** dưới đây; bước đầu tiên hỏng thì raise `UpdateRejected(reason, detail)` (có sẵn, lớp con của
  `ValueError`, giữ `reason`), không làm các bước sau:
  1. `signature`: số **khoá tin cậy khác nhau** có chữ ký hợp lệ < `threshold`. Khoá lạ, chữ ký hỏng, chữ ký không phải
     base64, mục không phải object thì bỏ qua (không lỗi); một khoá ký hai lần tính một.
  2. `product`: manifest không phải của `product`.
  3. `expired`: `now ≥ expires`.
  4. `rollback`: `version` **không lớn hơn hẳn** `installed` (so theo số: `1.10.0 > 1.9.9`).
  5. `artifact`: tên tệp lạ (phải là các đoạn `[A-Za-z0-9._-]+` nối bằng `/`, không có `..`), tệp thiếu, là symlink, sai
     `size` hay `sha256`, hoặc thư mục có tệp không nằm trong manifest (ngoài `manifest.json`, `signatures.json`).
  - `format` (ở bước nào gặp thì raise ở bước đó): `manifest.json` hay `signatures.json` không đọc được, `signatures.json`
     không phải list (vd. object `{key_id: sig}`), `version`/`installed` không đúng dạng `X.Y.Z` (vd. `"1.4"`), `expires`
     sai hay thiếu múi giờ.
- Hợp lệ thì trả manifest (dict).

Kiểm chữ ký **trước** khi tin bất cứ thứ gì trong manifest: một manifest chưa xác thực có thể nói dối về hạn dùng hay
phiên bản.

## Tiêu chí đạt

`tests/test_verify_update.py` dựng bundle bằng khoá sinh mới mỗi lần chạy:

- Hợp lệ: 2/3 và 3/3 chữ ký; so phiên bản theo số.
- `signature`: dưới ngưỡng, một khoá ký hai lần, khoá lạ, chữ ký rác, manifest sửa sau khi ký, ghép chữ ký của manifest
  1.4.1 với manifest 1.4.2, và bundle vừa thiếu chữ ký vừa hết hạn (chữ ký được kiểm trước).
- `product` (kể cả manifest vừa sai sản phẩm vừa hết hạn: sản phẩm được kiểm trước), `expired` (đúng lúc hết hạn và sau
  đó), `rollback` (bằng, lớn hơn theo số, lớn hơn bậc major).
- `artifact`: tệp bị sửa, thiếu, tệp thừa, tên `../outside.txt`, đường dẫn tuyệt đối `/etc/hostname`, tệp là symlink.
- `format`: `signatures.json` là object, phiên bản `"1.4"`, `expires` không có múi giờ.
- `threshold` 0, 4, `True` là `ValueError`.

## Gợi ý

### Gợi ý 1

`Ed25519PublicKey.from_public_bytes(raw).verify(signature, data)` raise `InvalidSignature` khi sai. Đọc manifest bằng
`read_bytes()` và kiểm chữ ký trên đúng các byte đó, trước khi `json.loads`.

### Gợi ý 2

Phiên bản: `tuple(int(x) for x in v.split("."))` so được thẳng.
