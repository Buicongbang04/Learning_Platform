# Lời giải: bảng rà soát điều khoản rủi ro trên máy staging

## Chẩn đoán

`docker compose logs api` sau khi bật extension:

```text
{"ts": "…", "level": "ERROR", "logger": "quillo.extensions", "msg": "không nạp được extension riskreview.board", "extension": "riskreview.board", "error": "ModuleNotFoundError(\"No module named 'yaml'\")"}
```

`board.py` dùng `import yaml`. Trên laptop, PyYAML có sẵn trong môi trường `uv` của repo nên extension chạy; image
`quillo-api` chỉ cài đúng `requirements.lock` của sản phẩm (không có PyYAML), và extension được mount vào container chứ
không được cài. Máy staging không ra internet, nên `pip install pyyaml` trong container (vốn đã sai: mất khi container
được tạo lại) cũng không chạy. Đây là chỗ hỏng thật của hồ sơ khách: **extension mang theo phụ thuộc mà môi trường đích
không có, và môi trường đích không tải được gì**.

Các hướng sửa, theo thứ tự nên cân nhắc:

| Hướng | Được | Mất |
| --- | --- | --- |
| Bỏ phụ thuộc: đọc luật bằng thứ image đã có (JSON, `tomllib`) | Không thêm gì để duy trì | Đổi định dạng tệp luật sư đang dùng; phải hỏi khách. **Không dùng được trong bài này**: tệp luật phải giữ YAML (đề bài, bước 4) |
| **Vendor** thư viện thuần Python vào gói extension (`riskreview/_vendor/yaml`) | Không đổi tệp của luật sư; đi cùng extension qua mọi lần triển khai; không cần mạng | Phải ghi rõ nguồn, bản, giấy phép, hash, và tự cập nhật khi có CVE |
| Dựng image `quillo-api` riêng có PyYAML, đẩy vào registry nội bộ | Sạch về Python path | Khách chạy image không phải bản phát hành; mỗi lần nâng cấp quillo phải dựng lại; là một fork ở tầng image |
| Wheelhouse + `pip install --no-index` lúc container khởi động | Không vendor mã | Đổi entrypoint của sản phẩm; chậm và dễ vỡ |

Lời giải chọn vendor: PyYAML 6.0.3 phần Python thuần (không có `_yaml` C, PyYAML tự rơi về bản Python), giấy phép MIT
kèm theo, `VENDORED.txt` ghi nguồn và sha256 từng tệp, `board.py` import `from riskreview._vendor import yaml`. Khi
demo xong, hướng thứ nhất (đổi sang TOML có sẵn trong Python 3.11+) là việc nên đề xuất với khách nếu extension được giữ
lại lâu dài.

## `deploy.sh`

Mã: `deploy.sh` và `riskreview/` cạnh tệp này. Các bước:

1. **Kiểm trước khi chạm máy**: thiếu `_vendor/yaml` thì dừng trên laptop.
2. **Chép vào thư mục tạm** `extensions/.riskreview.new` bằng `tar | $SSH tar -x --no-same-owner` (tệp thuộc `fde`,
   không cần `scp`, không mang `__pycache__` của laptop).
3. **Giữ luật của luật sư**: nếu máy đã có `extensions/riskreview/rules.yaml` thì chép nó đè lên bản mới. Tệp luật là
   dữ liệu của khách, không phải mã của bạn; bản trong repo chỉ là giá trị khởi đầu. Cái giá: luật mới bạn thêm vào
   `rules.yaml` trong repo **không** tự lên máy ở lần triển khai sau. Script in cảnh báo khi hai bản khác nhau; muốn đưa
   luật mới lên thì thống nhất với luật sư và sửa tệp trên máy, không ghi đè.
4. **Đổi thư mục gần như nguyên tử**: thư mục cũ thành `.riskreview.old`, thư mục mới vào chỗ. Thư mục mount `ro` vào
   container, đọc được bởi uid 10001 (`chmod go+rX`).
5. **Bật extension bền vững trong `.env`**: thêm `riskreview.board` vào `QUILLO_EXTENSIONS` (giữ extension khác nếu đã
   có) và `compose.extensions.yaml` vào `COMPOSE_FILE` (`compose.yaml:compose.extensions.yaml`). Compose đọc
   `COMPOSE_FILE` từ `.env` của thư mục, nên lệnh `docker compose up -d --force-recreate api` của IT, không có `-f`, vẫn
   nạp extension. Nếu chỉ chạy `docker compose -f compose.yaml -f compose.extensions.yaml up -d` một lần, lần IT tạo
   lại container sẽ lặng lẽ tắt extension. Sửa `.env` bằng tệp tạm + `mv`, `umask 077`, chỉ đụng hai khoá đó; token và
   mật khẩu giữ nguyên.
6. **Khởi động và kiểm, có đường lui**: `docker compose up -d --no-deps --force-recreate api` (tạo lại container ở
   **mọi** lần chạy: lần chạy lại không đổi `.env`, nên `docker compose up -d` trơn không làm gì và tiến trình api cũ
   vẫn giữ module Python cũ trong bộ nhớ, còn template thì Jinja đọc lại từ đĩa, thành hai phiên bản trộn nhau), chờ
   `/healthz`, rồi gọi `/ext/risk/rows` bằng token admin phải `200` (header đưa qua stdin `curl -H @-`, token không
   hiện trong danh sách tiến trình). `trap restore EXIT` đặt **trước** thay đổi đầu tiên, có cờ `ok`: hỏng ở bất kỳ bước
   nào (lỗi lệnh dưới `set -e`, hết thời gian chờ, bị ngắt) thì khôi phục `.env` và thư mục cũ, giữ bản hỏng ở
   `riskreview.failed` để xem lại, tạo lại api với mã cũ, thoát khác `0`. Thành công thì đặt `ok=1` và xoá bản cũ.

Chạy lần hai cho đúng trạng thái đó: không nhân đôi `QUILLO_EXTENSIONS`, không thêm `compose.extensions.yaml` lần nữa,
luật luật sư thêm còn nguyên.

## Chỗ hay sai

- Cài PyYAML bằng `docker compose exec api pip install …`: không có mạng; có mạng thì mất ở lần tạo lại container đầu
  tiên, đúng lúc luật sư thêm luật.
- Chép `rules.yaml` từ repo đè lên máy ở mỗi lần triển khai: luật sư mất luật đã thêm và mất niềm tin vào công cụ.
- `scp -r` thư mục khi chạy với user khác hoặc từ `sudo`: tệp không thuộc `fde`, luật sư (qua `fde`) không sửa được.
- `set -e` rồi thoát giữa chừng sau khi đã sửa `.env`: api ở trạng thái nửa bật, IT gọi bạn lần nữa.

## Tham khảo

[pip: Vendoring policy](https://pip.pypa.io/en/stable/development/vendoring-policy/): cách một dự án lớn vendor phụ
thuộc (ghi bản, sửa import, theo dõi cập nhật).

## ACL của bảng

`board.py` (starter và lời giải giống nhau ở phần này) lọc theo ACL dù staging chưa bật SSO: `ctx.db_query` không áp ACL,
nên một extension không tự lọc sẽ cho mọi luật sư thấy mọi hợp đồng ngay khi khách bật SSO, mà không ai sửa lại bảng lúc
đó. `acl_rules` đọc `QUILLO_ACL` theo đúng quy tắc của `quillo.acl.parse` (thư mục bỏ `/` hai đầu rồi thêm một `/`, nên
`legal-old/` không lọt vào `legal/`), `allowed` cho admin thấy hết, người dùng SSO chỉ thấy tài liệu dưới thư mục của
nhóm mình, tài liệu không khớp thư mục nào chỉ admin thấy. Máy staging chỉ có token admin, nên test kiểm quy tắc này
trên laptop với ctx giả.

## Mở rộng

Bộ đọc `QUILLO_ACL` thứ hai trong extension là cái giá của 1.x: `ExtensionContext` chưa có hàm trả thư mục người dùng
được xem. Đó là patch đề xuất cho sản phẩm ở bài intermediate 02 (`ctx.allowed_prefixes(user)`); khi bản có nó, bỏ
`acl_rules` và dùng hàm của sản phẩm. Lọc trong Python sau `db_query` đủ cho vài chục hợp đồng; kho lớn thì đưa điều kiện
tiền tố vào câu SQL như capstone M10.
