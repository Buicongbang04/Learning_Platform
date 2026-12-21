---
cause: permission
evidence:
  - "failed to open GGUF file '/models/qwen2.5-0.5b-instruct-q4_k_m.gguf' (Permission denied)"
  - "-rw-r----- 1 fde fde 491400032"
  - "mount=/home/fde/quillo/releases/1.0.0/models:/models:false"
customer_commands: []
fix: >-
  Trả quyền đọc cho "người khác" trên cây release của quillo (chính fde làm được, không cần IT):
  chmod -R o+rX ~/quillo/releases, rồi systemctl --user restart quillo.service; llm và embed nạp được model, /healthz
  200, hỏi thử có trích dẫn.
prevention: >-
  IT thêm ngoại lệ ~/quillo vào script CIS (hoặc đổi script sang chỉ siết thư mục home của người dùng thật, không phải
  tài khoản dịch vụ), báo FDE trước khi chạy script tuân thủ mới trên máy này; runbook ghi rõ dấu hiệu "Permission
  denied khi mở model" và lệnh sửa; lâu dài, bản sau của installer gắn quyền model theo subuid của container bằng
  podman unshare thay vì dựa vào quyền "người khác".
---

# Báo cáo sự cố: quillo không lên lại sau bảo trì cuối tuần

## Tóm tắt

Sau khi IT khởi động lại dịch vụ, container `llm` và `embed` thoát ngay khi nạp model và khởi động lại liên tục (hơn 20
lần trong vài giây), nên `api` không bao giờ lên. llama-server không mở được tệp model: `Permission denied`. Database,
đĩa, bộ nhớ và cấu hình của quillo không đổi.

## Bằng chứng (từ support bundle)

- `logs/quillo-llm-1.log`: `gguf_init_from_file: failed to open GGUF file '/models/...gguf' (Permission denied)`.
- `quillo/tree.txt`: tệp model mang quyền `-rw-r-----` (bản cài gốc là `-rw-r--r--`): bit đọc của "người khác" bị gỡ.
- `podman/state-quillo-llm-1.txt`: model mount từ `/home/fde/quillo/releases/1.0.0/models`, `restarts` tăng liên tục.

## Nguyên nhân

Container chạy rootless: uid 65534 trong container là một uid phụ (subuid) của `fde` trên máy, tức "người khác" với
tệp do `fde` sở hữu. Script tuân thủ của IT chạy `chmod -R o-rwx` trên home, nên tiến trình trong container mất quyền
đọc model. Đây là `permission`: tệp còn nguyên, chỉ quyền đọc bị đổi bởi môi trường của khách.

## Khắc phục và kiểm lại

Xem `fix`. Kiểm lại: `podman ps` cả 5 container `Up (healthy)`, `curl --noproxy '*' http://127.0.0.1:18080/healthz` 200.

## Phòng ngừa

Xem `prevention`.
