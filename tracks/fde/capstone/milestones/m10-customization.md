# M10: Tuỳ biến cho workflow pháp chế mà không fork

## Mục tiêu

Sau nghiệm thu, luật sư dùng quillo hằng ngày nhưng trưởng phòng muốn thêm một thứ trước buổi họp rà soát hợp đồng tuần
sau: **bảng rà soát điều khoản rủi ro**. Luật sư mở một trang, thấy ngay các đoạn hợp đồng có điều khoản rủi ro theo danh
sách của phòng (độc quyền, chấm dứt không cần lý do, không cạnh tranh…), mỗi dòng có **trích dẫn** về đúng hợp đồng và
đoạn, lọc được theo loại điều khoản. Mỗi phòng chỉ thấy hợp đồng của phòng mình, như mọi chỗ khác của quillo.

Công ty bạn không nhận fork quillo cho từng khách: bản sửa riêng không nâng cấp được (M09 vừa cho thấy nâng cấp đã đủ
khó) và team product không hỗ trợ nó. quillo có **extension** cho đúng việc này (mục "Extension" và "Helm chart" của
README sản phẩm: `QUILLO_EXTENSIONS`, `ExtensionContext`, `extensions.configMap/items/modules`). Mục tiêu là tính năng
chạy thật trên cluster production trong vài ngày, giữ nguyên image của bản phát hành.

Danh sách luật của phòng pháp chế (luật sư sẽ thêm dần; ít nhất phải có các luật sau, cụm từ khớp không phân biệt hoa
thường, một đoạn khớp khi chứa ít nhất một cụm):

| `id` | Nội dung | Cụm từ |
| --- | --- | --- |
| `exclusivity` | Điều khoản độc quyền | `exclusive` |
| `termination-convenience` | Bên kia được chấm dứt không cần lý do | `for convenience`, `without cause`, `for any reason` |
| `non-compete` | Cam kết không cạnh tranh | `non-compete`, `not compete`, `noncompetition` |
| `liability-cap` | Giới hạn trách nhiệm | `limitation of liability`, `in no event shall` |
| `auto-renewal` | Tự động gia hạn | `automatically renew`, `renew automatically`, `automatic renewal` |

Luật sư muốn tự đọc và đề xuất sửa danh sách luật, nên luật nằm trong một tệp YAML dễ đọc cạnh mã extension (không nằm
trong mã Python).

Dựa trên [module 10](../../modules/10-rapid-prototyping/README.md) (extension thay vì fork, `db_query` không áp ACL,
màn hình htmx, phụ thuộc của extension ở máy không mạng) và M06–M09 của bạn.

## Cài đặt

Như M09: snapshot `capstone-m07`, bản phát hành 1.0.0, CUAD, image Keycloak và Samba. Môi trường chấm giống M09 (cùng
`capstonekit.Production`): production như hôm nay, kể cả agent backup của IT trong namespace và Secret đã cập nhật;
quillo chạy **1.0.0** (bộ chấm dựng bundle `VERSION=1.0.0`).

## Việc cần làm

1. **Extension `clause_review`** trong `extensions/clause_review/` của repo (package Python, `register(app, ctx)` ở
   `__init__.py`), nạp bằng `QUILLO_EXTENSIONS=clause_review`:
   - chỉ dùng API công khai của quillo (`ExtensionContext`: `settings`, `ask`, `db_query`, `templates`,
     `require_user`); **không** import mã nội bộ của quillo (`import quillo…`) và không chép mã quillo vào repo;
   - `GET /ui/clauses` (cần đăng nhập: token quản trị, token SSO hay phiên UI; chưa đăng nhập thì không trả dòng nào)
     trả trang HTML có **sẵn** các dòng (không chờ JavaScript): một `<table>`, mỗi dòng điều khoản là
     `<tr data-rule="<id luật>" data-doc-id="<doc_id>" data-chunk="<số đoạn>">` có một ô `<td class="excerpt">` chứa trích
     đoạn **nguyên văn** (≥ 20 ký tự, được rút gọn khoảng trắng và thêm `…` ở hai đầu) của chính đoạn đó, cùng tên tệp
     hợp đồng; một dòng cho mỗi cặp (luật, đoạn khớp);
   - `GET /ui/clauses?rule=<id>` chỉ trả dòng của luật đó; bộ lọc trên trang dùng htmx (htmx đã có sẵn trong quillo);
   - **ACL như quillo:** token quản trị thấy mọi tài liệu; người dùng SSO chỉ thấy dòng của tài liệu có đường dẫn bắt đầu
     bằng thư mục mà `QUILLO_ACL` gán cho nhóm của họ (`db_query` **không** áp ACL);
   - luật đọc từ tệp YAML trong `extensions/clause_review/`.
2. **Không mạng, không fork:** cluster không ra internet và image `quillo-api` chỉ có thư viện của sản phẩm. Mọi thứ
   extension import phải là thư viện chuẩn của Python, thư viện có sẵn trong image quillo (`requirements.lock` của sản
   phẩm), hoặc **đi kèm trong chính `extensions/clause_review/`** (mã vendor hay wheel, ghi nguồn, bản, giấy phép). Không
   dựng lại image quillo, không thêm initContainer/sidecar cài gói.
3. **Đưa lên cluster bằng ConfigMap/values**: `deploy/values-extension.yaml` (values của chart cho extension) và mã
   extension đi trong bundle của bạn; `make bundle SITE=lawfirm-prod VERSION=1.0.0 ...` rồi
   `make deploy SITE=lawfirm-prod SSH=... REMOTE_BUNDLE=... REGISTRY=10.0.2.101:5000` (target của M06, không cần
   `SECRETS_DIR`: Secret đang có được giữ) bật extension: mã nằm trong một ConfigMap mount vào pod api ở
   `/opt/quillo/extensions` (giống từng byte với `extensions/clause_review/` của repo), pod api chạy đúng image
   `quillo-api` của bản phát hành. Giữ mọi quy định của M06–M09 (namespace, PSA, quota, `default-deny`, agent của IT).
4. Ghi vào `reports/` (hoặc README): những gì gặp khi đưa extension lên cluster theo thứ tự, và phần nào nên đề xuất
   thành tính năng của sản phẩm (patch/issue gửi team product). Phần này không chấm tự động.

Giới hạn thời gian từng bước (gấp đôi số đo trên máy của repo trở lên): `make bundle` ≤120 s, `make deploy` ≤180 s (đo:
~36 s từ snapshot, gồm đẩy lại image vào registry rỗng).

## Kết quả nộp

`extensions/clause_review/` (mã, template, tệp luật, phụ thuộc đi kèm), `deploy/values-extension.yaml`, `make deploy`
bật extension, ghi chú.

```bash
uv run pytest tracks/fde/capstone -k m10 -q -rs     # ~2 phút, một máy lawfirm-prod 5120 MB + Keycloak + Samba
```

## Tiêu chí đạt

Ba test dùng chung một môi trường, dựng **một lần** ở test đầu cần nó (ngân sách chung 270 s mỗi test): môi trường
production như M09; bộ chấm dựng bundle `SITE=lawfirm-prod VERSION=1.0.0` của bạn, chép vào `/home/fde/bundle`, chạy
`make deploy SITE=lawfirm-prod SSH=... REMOTE_BUNDLE=/home/fde/bundle REGISTRY=10.0.2.101:5000` ⇒ thoát `0` trong
≤180 s, rồi nạp (token quản trị) một hợp đồng thử vào `legal/` có cụm `exclusive` và một vào `finance/` có cụm
`in no event shall`, nội dung có mã ngẫu nhiên mỗi lần chạy. Client secret, mật khẩu share và mật khẩu tài khoản nghiệm
thu không được có trong output của `make`.

- [ ] `test_m10_extension_served`:
  - `/ui/clauses` (token quản trị) trả `200`, có `<table>` và ít nhất một dòng `<tr data-rule data-doc-id data-chunk>`;
    mọi `data-doc-id` là tài liệu có trong quillo; có dòng `exclusivity` cho hợp đồng thử của `legal/` và dòng
    `liability-cap` cho hợp đồng thử của `finance/`;
  - trích đoạn (bỏ `…`, gộp khoảng trắng) của hai dòng đó và của tối đa 4 dòng chọn ngẫu nhiên là một đoạn liên tục ≥ 20
    ký tự của chính đoạn `data-chunk` trong database;
  - `?rule=exclusivity` chỉ trả dòng `exclusivity`, có hợp đồng thử của `legal/`;
  - token SSO thật của `an` (nhóm legal) chỉ thấy dòng của tài liệu `legal/` (có hợp đồng thử của legal, không có của
    finance); của `binh` (finance) chỉ thấy `finance/`, có hợp đồng thử của finance;
  - không token thì không trả dòng nào.
- [ ] `test_m10_no_fork`:
  - không tệp nào của repo (đã commit hoặc chưa bị `.gitignore` chặn) giống hệt một tệp `.py`/`.html`/`.css` (≥ 200
    byte) trong `tracks/fde/product/src/quillo/`, và repo không có cây `src/quillo/` hay `quillo/app.py`…;
  - pod api chỉ có container `api` (không initContainer, không sidecar), chạy image `10.0.2.101:5000/quillo-api:1.0.0`, và
    config digest của image đó trong registry (theo tag và theo `imageID` của pod) bằng config digest của
    `images/quillo-api.tar` trong bản phát hành;
  - `QUILLO_EXTENSIONS` của container api có `clause_review`; `/opt/quillo/extensions` là volume ConfigMap.
- [ ] `test_m10_extension_airgapped`:
  - mọi `import` tuyệt đối trong `extensions/clause_review/**/*.py` là thư viện chuẩn, thư viện có trong image quillo,
    hoặc package/module có trong chính `extensions/clause_review/` (thư mục có `__init__.py`, tệp `.py`, hay nằm trong một
    `.whl`/`.zip` ở đó); không có `import quillo`;
  - trong pod api, mọi tệp dưới `/opt/quillo/extensions/clause_review/` giống từng byte tệp cùng đường dẫn trong
    `extensions/clause_review/` của repo (không thiếu tệp nào của repo, không thừa tệp `.py`);
  - log của pod api có dòng `đã nạp extension clause_review`.
- [ ] Thiếu KVM, golden `lawfirm-prod`, snapshot `capstone-m07` (hoặc đã cũ), bản phát hành, binary compose, CUAD hay
  image Keycloak/Samba thì skip kèm lệnh; chưa đặt `FDE_CAPSTONE_DIR` thì skip. Repo thiếu `Makefile`,
  `delivery/fetch_release.sh`, `sites/lawfirm-prod.conf`, `integration/idp-request.json`, `deploy/values-extension.yaml`
  hay `extensions/clause_review/__init__.py` thì FAIL kèm tên tệp.
