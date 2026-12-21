# FDE Phase 2: việc hoãn sau review toàn nhánh

Các mục dưới đây được review toàn nhánh Phase 2 nêu ra nhưng chưa sửa trong PR `fde-phase2` (sửa cần dựng lại snapshot,
đổi hành vi mà test chưa phủ, hoặc chỉ là vệ sinh mã). Mỗi mục: chỗ, vấn đề, hướng sửa đề xuất.

## Bảo mật

1. **`tracks/fde/capstone/solutions/project/deploy/networkpolicy.yaml:9-10`** — luật ingress của `quillo-api` chỉ ghi
   `ports: [{port: 8080}]`, không có `from`, nên mọi pod trong cluster (kể cả namespace khác) gọi được api. Ở khách thật
   api chỉ nên nhận từ ingress controller/reverse proxy của tập đoàn. Hướng sửa: thêm `from` với `namespaceSelector` +
   `podSelector` của ingress controller mà IT cung cấp (đưa vào `sites/lawfirm-prod.conf`), giữ luồng `port-forward` của
   bộ chấm (đi qua kubelet, không bị NetworkPolicy chặn); cập nhật `test_m06_networkpolicy_minimal` để chấm luật mới và
   ghi lý do trong `reports/lawfirm-prod.md`. Hoãn vì đổi tệp này làm cũ `capstone-m06`/`capstone-m07` và cần đo lại
   M06–M10.
2. [Đã làm ở Phase 4, Task 3] **`tracks/fde/modules/10-rapid-prototyping/solutions/basic/01-clauses-endpoint/lawext/clauses.py:22-30`** — `acl_rules`
   vẫn là bản đọc `QUILLO_ACL` cũ (`folder.strip(" /")`, không kiểm `:`), khác bản đã căn theo `quillo.acl.parse` ở
   `riskreview/board.py` (intermediate 01) và `clause_review/board.py` (capstone). Kết quả giống nhau với ACL hợp lệ (quillo
   từ chối khởi động với ACL sai dạng) nhưng ba bản sao nên giống nhau từng dòng. Hướng sửa: chép đúng hàm của
   `riskreview/board.py`, chạy lại bài basic 01 với `SOLUTION=1`.
3. **`setup/fde/derived/capstone-m07.py:76` và `tracks/fde/capstone/tests/capstonekit.py` (`apply_idp_request`)** — hai bản
   của cùng logic "IT áp idp-request.json" (đã ghi chú trong docstring). Hướng sửa: đưa hàm vào `fdekit` (ví dụ
   `fdekit.keycloak_apply_client_changes(site, changes)`), để cả tệp đăng ký snapshot lẫn bộ chấm gọi chung; khi làm, kiểm
   allowlist `IDP_MAPPERS` cũng nằm ở một chỗ.

## Chất lượng

4. [Đã làm ở Phase 4, Task 3] **`tracks/fde/capstone/tests/test_m07.py:3,142`** — `import json` không dùng; biến `old = time.time() - 86400` gán mà
   không dùng (có vẻ định đặt mtime cũ cho hợp đồng trên share trước lần connector đầu). Hướng sửa: hoặc dùng `old` với
   `os.utime` như ý định ban đầu (và kiểm connector vẫn giao đúng), hoặc xoá; xoá `import json`.
