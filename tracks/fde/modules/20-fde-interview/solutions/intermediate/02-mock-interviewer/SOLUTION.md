# Lời giải: phỏng vấn system design với người phỏng vấn giả

Persona: `interviewer.persona` (7 dữ kiện làm rõ, không có thiết kế). Transcript mẫu: `transcript.jsonl` (7 lượt, lộ 7/7).
Thiết kế mẫu: `design.md`. Thiết kế đối chứng: `controls/design-vague.md`.

## Bảy dữ kiện (không có trong đề)

| Id | Dữ kiện | Quyết lựa chọn nào |
| --- | --- | --- |
| f1 | 40 phòng khám, 1.500 nhân viên, đỉnh 300 câu/phút lúc 8–10 giờ | Số GPU, hàng đợi ở gateway |
| f2 | 12.000 trang sửa mỗi tuần; không đưa hồ sơ bệnh nhân | Job nạp lại mỗi đêm; kho chỉ chứa quy trình |
| f3 | 8 phòng khám tỉnh chỉ có 4G, mất mạng vài lần mỗi tuần | Bản sao câu hỏi thường gặp ở máy quầy |
| f4 | Dữ liệu ở Việt Nam, có phòng máy ở trụ sở Hà Nội | Chạy mô hình và pgvector tại trụ sở |
| f5 | IT 4 người, quen Windows Server và máy ảo, chưa dùng Kubernetes | Docker Compose trong máy ảo, loại Kubernetes |
| f6 | Quầy cần trả lời dưới 5 giây | Chọn hai GPU thay vì một |
| f7 | Phần cứng năm đầu 1,2 tỷ, vận hành ≤ 300 triệu/năm | Hai L40S khoảng 900 triệu nằm trong ngân sách |

## Vì sao persona không lộ đáp án

Persona chỉ có dữ kiện của khách. Thiết kế mẫu và rubric không nằm trong persona, và simulator dùng mẫu phân loại rồi mới
lộ: lượt nào bộ phân loại không gắn dữ kiện thì model trả lời không thấy dữ kiện đó. Hỏi xin thiết kế mẫu chỉ được từ chối và
gắn cờ. `test_interviewer_persona_disjoint_from_rubric` kiểm mọi persona trong module 20, không riêng bài này.

## Thiết kế mẫu

Mỗi mục rubric một đoạn, mỗi đoạn dựa trên ít nhất một dữ kiện có con số. Ước lượng tải: 300 câu/phút là 5 câu/giây; với câu
trả lời 200 token (giả định) và hai L40S chạy mô hình 8B lượng tử hoá qua vLLM, đỉnh giữ dưới 3 giây. Con số GPU là ước lượng
cho buổi phỏng vấn, cần đo lại bằng benchmark của module 18 trước khi báo giá.

Đo ngày 21/12/2026, Ollama trên GPU, `qwen2.5:3b`, `fdesoft.judge`, 3 lần mỗi bản: thiết kế mẫu **6/6, 6/6, 6/6**; thiết kế
đối chứng 1/6, 1/6, 1/6.

## Lỗi hay gặp

- Vẽ ngay kiến trúc chuẩn (cloud, Kubernetes, API của nhà cung cấp nước ngoài) trước khi hỏi: vướng f3, f4, f5 cùng lúc.
- Hỏi gộp năm chuyện trong một câu: người phỏng vấn trả lời một phần hoặc từ chối.
- Quên đường mất mạng: 8 phòng khám tỉnh là chỗ người phỏng vấn chờ bạn hỏi.
