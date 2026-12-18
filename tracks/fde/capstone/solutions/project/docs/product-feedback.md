---
items:
  - title: Chart không cho đặt chiến lược rollout của api
    evidence:
      - reports/incident-m08-quota-exhausted.md
      - reports/clause-review.md
      - delivery/k3s/install.sh
    impact: >-
      Ở namespace có quota chặt, mọi helm upgrade kẹt ở exceeded quota cho tới khi hết giờ; installer phải tự patch
      maxSurge 0, quillo dừng khoảng 30 giây mỗi lần nâng cấp, đổi extension hay xoay secret.
    proposal: >-
      Thêm values api.strategy (mặc định giữ RollingUpdate, cho phép Recreate hoặc maxSurge 0) vào chart quillo.
  - title: Client secret OIDC chỉ đọc lúc khởi động
    evidence:
      - docs/runbook.md
    impact: >-
      Mỗi lần IT xoay secret, luật sư không đăng nhập UI được cho tới khi FDE chạy runbook khởi động lại api.
    proposal: >-
      Đọc lại QUILLO_OIDC_CLIENT_SECRET_FILE khi Keycloak trả invalid_client, hoặc theo dõi tệp mount từ Secret.
  - title: Không có API xoá tài liệu
    evidence:
      - connector/sync_share.py
    impact: >-
      Connector phải xoá thẳng bảng documents bằng SQL để gỡ hợp đồng đã xoá ở share; mỗi bản sửa schema có thể làm
      hỏng connector mà không báo.
    proposal: >-
      Thêm DELETE /api/documents/{doc_id} cho token quản trị, ghi vào audit log.
  - title: Extension phải tự đọc QUILLO_ACL
    evidence:
      - extensions/clause_review/board.py
      - reports/clause-review.md
    impact: >-
      Hai bộ đọc quy tắc ACL trong một pod; lệch nhau là người phòng tài chính thấy trích đoạn hợp đồng của pháp chế.
    proposal: >-
      Thêm ExtensionContext.allowed_prefixes(user) trả tiền tố thư mục mà người dùng được xem.
---

# Phản hồi gửi team sản phẩm quillo từ đợt triển khai công ty luật

Gửi team sản phẩm, đồng gửi quản lý tài khoản. Bốn vấn đề gặp ở khách, xếp theo thứ tự nên sửa.

Bằng chứng số 1: trong sự cố M08, Job connector báo "exceeded quota: quillo-quota" vì agent backup của IT chiếm phần quota
còn trống. Cùng giới hạn đó làm helm upgrade lên 1.1.0 kẹt cho tới hết giờ (ghi chú triển khai M10).

Tác động: mỗi lần đổi pod api, quillo dừng khoảng 30 giây; ở khách này đã xảy ra 4 lần trong 6 tuần (nâng cấp, rollback,
extension, xoay secret). Mỗi lần FDE mất khoảng nửa ngày để tìm ra nguyên nhân ở lần đầu.

Đề xuất sửa chart: thêm values api.strategy, mặc định giữ hành vi cũ, để installer không phải patch Deployment sau lưng
Helm.

Thứ tự: chart trước vì chạm mọi khách có quota, rồi đọc lại secret OIDC (khoá đăng nhập của cả phòng mỗi lần IT xoay),
rồi API xoá tài liệu, cuối cùng là helper ACL cho extension (chỉ khách có extension mới gặp).

Đang tạm xoay xở: installer tự đặt maxSurge 0; runbook khởi động lại api sau khi xoay secret; connector xoá bằng SQL. Giá
phải trả là thêm mã ngoài sản phẩm mà mỗi bản nâng cấp phải kiểm lại.

Báo lại cho khách: quản lý tài khoản gửi chị Ngọc Lan và anh Quang quyết định của team sản phẩm trong buổi rà soát tháng
tới, và FDE cập nhật runbook ngay khi bản có values api.strategy phát hành.
