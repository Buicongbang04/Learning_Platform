---
inputs:
  tenants:
    - {name: phap-che, peak_requests_per_hour: 1200, prompt_tokens: 3000, output_tokens: 400}
    - {name: tin-dung, peak_requests_per_hour: 3000, prompt_tokens: 1500, output_tokens: 250}
    - {name: tong-dai, peak_requests_per_hour: 12000, prompt_tokens: 800, output_tokens: 150}
  gpu: {prefill_tokens_per_second: 6000, decode_tokens_per_second: 900}
  utilization_cap: 0.6
  spare_gpus: 1
outputs:
  busy_gpus: 1.7546
  gpus: 4
  peak_utilization: 0.5849
  shares: {phap-che: 0.1794, tin-dung: 0.2507, tong-dai: 0.5699}
---

# Kế hoạch GPU cho cụm inference dùng chung

Đề nghị: 4 GPU L40S, gồm 3 GPU phục vụ và 1 GPU dự phòng, cho ba tenant Pháp chế, Tín dụng và Tổng đài.

Thông lượng đo: một L40S xử lý 6.000 token prompt mỗi giây và sinh 900 token mỗi giây, đo ngày 15/12/2026 với model 8B
Q4_K_M trên llama.cpp, batch động.

Tải lúc cao điểm: Tổng đài chiếm 57% thời gian GPU với 12.000 yêu cầu mỗi giờ, Tín dụng 25%, Pháp chế 18%. Tổng cộng cần
khoảng 1,75 GPU chạy liên tục.

Trần sử dụng: chúng tôi đặt 60% vì độ trễ hàng đợi tăng vọt khi GPU gần đầy và đỉnh thật thường cao hơn đỉnh đo. Với 3 GPU
phục vụ, mức dùng lúc cao điểm khoảng 58%.

Dự phòng: 1 GPU đứng chờ. Nếu một GPU hỏng giữa giờ cao điểm, GPU dự phòng nhận tải trong vài phút và người dùng chỉ thấy
câu trả lời chậm hơn một nhịp.

Cô lập tenant: mỗi tenant có hạn mức token mỗi phút riêng ở gateway; Tổng đài vượt hạn mức thì yêu cầu của chính Tổng đài
xếp hàng, Pháp chế và Tín dụng không bị ảnh hưởng.

Xem lại: đo lại số token prompt thật của Tổng đài sau hai tuần chạy, vì kịch bản cuộc gọi dài hơn dự kiến sẽ đẩy tải lên;
họp xem lại kế hoạch ngày 15/01/2027.
