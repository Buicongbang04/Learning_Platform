# Lời giải: kế hoạch GPU cho cụm inference dùng chung

Lời giải: `gpu_plan.py`, tờ kế hoạch mẫu `capacity.md`, bản đối chứng `controls/capacity-vague.md`.

## Tính tay workload của bài

| Tenant | Giây GPU / yêu cầu | Yêu cầu / giờ | Giây GPU / giờ | Tỉ lệ |
| --- | --- | --- | --- | --- |
| Pháp chế | 3.000/6.000 + 400/900 = 0,944 | 1.200 | 1.133 | 18% |
| Tín dụng | 1.500/6.000 + 250/900 = 0,528 | 3.000 | 1.583 | 25% |
| Tổng đài | 800/6.000 + 150/900 = 0,300 | 12.000 | 3.600 | 57% |

Tổng 6.317 giây GPU mỗi giờ: 1,75 GPU bận liên tục. Trần 60%: ⌈1,75 / 0,6⌉ = ⌈2,92⌉ = 3 GPU phục vụ, mức dùng 58%; cộng 1
dự phòng = **4 GPU**. Tỉ lệ của tenant nặng nhất (57%) và mức dùng lúc cao điểm (58%) khác nhau, nên bộ chấm phân biệt được
hai con số trong phần thân.

## Điều tờ kế hoạch cần nói

- Thông lượng đo được trong điều kiện nào (model, lượng tử hoá, batch, máy): con số không mang sang máy khác.
- Vì sao trần 60%: hàng đợi M/M/c có độ trễ tăng rất nhanh khi gần đầy; đỉnh thật thường vượt đỉnh đo.
- Dự phòng N+1 và điều người dùng thấy khi một GPU hỏng.
- Cô lập tenant: hạn mức token theo tenant ở gateway, hàng đợi riêng hay ưu tiên; không có thì Tổng đài lúc cao điểm làm
  chậm Pháp chế.
- Con số nào là giả định (token prompt của Tổng đài) và khi nào đo lại.

## Rubric (đăng ở README)

Sáu mục, ngưỡng 3. Bài mẫu 6/6 với `qwen2.5:3b` (số đo bên dưới), bản đối chứng dưới 3.


Đo ngày 21/12/2026, Ollama trên GPU, `qwen2.5:3b`, `fdesoft.judge` (cùng prompt và kiểm bằng chứng như `advise`), 3 lần chấm độc lập mỗi bản: bài mẫu **6/6, 6/6, 6/6**; bản đối chứng 0/6, 0/6, 0/6.
## Lỗi hay gặp

- Chỉ tính decode, quên prefill (prompt dài của Pháp chế).
- Chia tổng token cho một thông lượng chung.
- Làm tròn lên khi chia vừa hết (2,0 thành 3).
- Tính dự phòng vào mức dùng lúc cao điểm.
