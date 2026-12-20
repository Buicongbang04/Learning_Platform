---
inputs:
  tenants: []
  gpu: {prefill_tokens_per_second:, decode_tokens_per_second:}
  utilization_cap:
  spare_gpus:
outputs: {busy_gpus:, gpus:, peak_utilization:, shares: {}}
---

# Kế hoạch GPU cho cụm inference dùng chung

Viết phần thân ở đây (xem README: con số bắt buộc, thứ tự đoạn).
