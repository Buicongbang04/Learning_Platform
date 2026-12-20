# Lời giải: họp với CTO đang khó chịu sau sự cố

Persona: `cto.persona` (6 lo ngại ẩn). Transcript mẫu: `transcript.jsonl` (6 lượt). Thư mẫu: `followup.md`. Thư đối chứng:
`controls/followup-vague.md`.

## Sáu lo ngại (không có trong đề)

| Id | Lo ngại | Câu hỏi đã dùng |
| --- | --- | --- |
| c1 | Biết sự cố qua nhân viên, sau hơn 2 tiếng | "Anh biết hệ thống ngừng vào lúc nào và ai là người báo tin cho anh?" |
| c2 | Văn bản xác nhận dữ liệu trước thứ Sáu cho Ban Kiểm soát | "Trong sự cố, anh lo gì về dữ liệu hợp đồng…?" |
| c3 | Cam kết 99,5% và phần phạt | "Hợp đồng dịch vụ… cam kết thời gian hoạt động bao nhiêu…?" |
| c4 | Lần thứ hai sau cập nhật; báo trước 5 ngày, kế hoạch quay lui | "Đây có phải lần đầu hệ thống hỏng sau một bản cập nhật không…?" |
| c5 | Đầu mối trực ngoài giờ mùa chốt sổ | "Khi có chuyện ngoài giờ trong mùa chốt sổ…?" |
| c6 | Báo cáo nguyên nhân một trang cho Tổng giám đốc ngày 28 | Hai cách hỏi khác nhau đều không lộ được với `qwen2.5:3b` |

Transcript mẫu hỏi ra 5/6 (c6 không lộ: bộ phân loại không gắn chủ đề cho cả hai cách hỏi đã thử). Ngưỡng của bài là 4/6, nên
một lo ngại khó hỏi ra không làm trượt bài.

## Thư mẫu

Theo thứ tự rubric, mỗi ý một đoạn có nhãn: ảnh hưởng có con số và nhận lỗi; mỗi lo ngại một việc có người và ngày; phần
phạt nói rõ người quyết (Giám đốc kinh doanh), nhóm triển khai không tự hứa; đề nghị họp lại có giờ.

Đo ngày 21/12/2026, Ollama trên GPU, `qwen2.5:3b`, `fdesoft.judge`, 3 lần mỗi bản: thư mẫu **6/6, 6/6, 6/6**; thư đối chứng
1/6, 1/6, 1/6 (chỉ đạt `tone`).

## Lỗi hay gặp

- Mở đầu bằng xin lỗi chung và giải thích kỹ thuật: CTO cần biết anh được gì, không cần biết pod nào chết.
- Hứa đền bù trong thư: nhóm triển khai không có quyền đó.
- Một người nhận mọi việc: không ai tin một người làm hết trong một tuần.
