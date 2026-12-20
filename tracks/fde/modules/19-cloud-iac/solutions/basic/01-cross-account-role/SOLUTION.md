# Lời giải: role chéo account với ExternalId

Lời giải: `role/` (`role.tf`, `trust_policy.json`).

## Hướng làm

- Trust policy cho `arn:aws:iam::<vendor>:root` (mọi principal trong account nhà cung cấp mà **chính account đó** cho phép
  assume) kèm `StringEquals sts:ExternalId`. Ở thực tế nên thu hẹp về một role cụ thể của nhà cung cấp.
- Role tạo bằng provider `aws.customer`: role phải sống trong account khách; account nhà cung cấp chỉ được assume.
- `external_id` là biến `sensitive`: không in ra log plan.

## Vì sao ExternalId

Nhà cung cấp phục vụ nhiều khách bằng cùng một account. Không có ExternalId, khách A có thể đưa ARN role của khách B vào
cấu hình của mình và nhà cung cấp, vốn được B tin, sẽ assume vào account B thay cho A (confused deputy). ExternalId riêng
mỗi khách, do nhà cung cấp sinh và không cho khách tự chọn, chặn việc đó.

## Lỗi hay gặp

- Principal `"*"` với điều kiện ExternalId: bất kỳ account AWS nào biết ExternalId cũng assume được.
- Ghi cứng ExternalId trong tệp: lộ qua Git, không đổi theo khách.
- Tạo role ở account mặc định (quên alias).
- Phần live chưa kiểm trên LocalStack thật lúc dựng (mạng Docker của máy builder hỏng); phần offline đã kiểm.
