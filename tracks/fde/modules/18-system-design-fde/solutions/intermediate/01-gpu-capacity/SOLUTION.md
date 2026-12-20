# Lời giải: kế hoạch GPU cho cụm inference dùng chung

Lời giải: `gpu_plan.py`, tờ kế hoạch mẫu `capacity.md`, bản đối chứng `controls/capacity-vague.md`.

## Tính tay workload của bài

| Tenant | Giây GPU / yêu cầu | Yêu cầu / giờ | Giây GPU / giờ | Tỉ lệ |
| --- | --- | --- | --- | --- |
| Pháp chế | 3.000/6.000 + 400/900 = 0,944 | 1.200 | 1.133 | 21% |
| Tín dụng | 1.500/6.000 + 250/900 = 0,528 | 3.000 | 1.583 | 29% |
| Tổng đài | 800/6.000 + 150/900 = 0,300 | 9.000 | 2.700 | 50% |

Tổng 5.417 giây GPU mỗi giờ: 1,50 GPU bận liên tục. Trần 60%: ⌈1,50 / 0,6⌉ = ⌈2,51⌉ = 3 GPU phục vụ, mức dùng 50%; cộng 1
dự phòng = **4 GPU**.

## Điều tờ kế hoạch cần nói

- Thông lượng đo được trong điều kiện nào (model, lượng tử hoá, batch, máy): con số không mang sang máy khác.
- Vì sao trần 60%: hàng đợi M/M/c có độ trễ tăng rất nhanh khi gần đầy; đỉnh thật thường vượt đỉnh đo.
- Dự phòng N+1 và điều người dùng thấy khi một GPU hỏng.
- Cô lập tenant: hạn mức token theo tenant ở gateway, hàng đợi riêng hay ưu tiên; không có thì Tổng đài lúc cao điểm làm
  chậm Pháp chế.
- Con số nào là giả định (token prompt của Tổng đài) và khi nào đo lại.

## Rubric (đăng ở README)

Sáu mục, ngưỡng 3. Bài mẫu 5–6/6 với `qwen2.5:3b`, bản đối chứng dưới 3.

## Lỗi hay gặp

- Chỉ tính decode, quên prefill (prompt dài của Pháp chế).
- Chia tổng token cho một thông lượng chung.
- Làm tròn lên khi chia vừa hết (2,0 thành 3).
- Tính dự phòng vào mức dùng lúc cao điểm.
