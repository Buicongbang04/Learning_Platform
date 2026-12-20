# Lời giải: decomposition interview

Bài mẫu: `decomposition.md`. Bài đối chứng: `controls/decomposition-vague.md`.

## Hướng làm

Cây 3 tầng theo dòng chảy hoá đơn: lấy dữ liệu (XML, PDF/ảnh, hộp thư), đối chiếu (đơn mua hàng, nhà cung cấp), đưa vào ERP
(phiếu nháp, màn duyệt), đo (bộ nhãn, báo cáo theo trường). 9 lá, tổng 24–53 ngày công. Khoảng rộng nhất (PDF/ảnh, 5–15
ngày; ERP, 3–10 ngày) là chỗ chưa biết, và mỗi khoảng gắn với một câu hỏi mở.

Mốc đầu là đọc XML: không cần AI, rủi ro thấp, và khách tự kiểm được bằng cách so với số đã nhập tay. Người phỏng vấn thường
hỏi tiếp "vậy AI ở đâu?": trả lời bằng câu hỏi tỉ lệ XML, vì nó quyết nhánh PDF to hay nhỏ.

Đo ngày 21/12/2026, Ollama trên GPU, `qwen2.5:3b`, `fdesoft.judge`, 3 lần mỗi bản: bài mẫu **6/6, 6/6, 6/6**; bài đối chứng
2/6, 2/6, 2/6 (judge cho đạt `scope` và `milestone` dù bài không có gì cụ thể; vẫn dưới ngưỡng 3).

## Lỗi hay gặp

- Cây theo giai đoạn dự án (phân tích, thiết kế, phát triển, kiểm thử): không có lá nào ước lượng được, không lộ chỗ chưa biết.
- Ước lượng một con số cho mỗi lá: người phỏng vấn sẽ hỏi "chắc chắn bao nhiêu?"; khoảng [min, max] trả lời sẵn.
- Chọn mốc đầu là "huấn luyện mô hình": khách không thấy gì trong hai tuần đầu.
- Câu hỏi mở chung chung ("yêu cầu của anh chị là gì?"): không câu trả lời nào đổi được cây.
