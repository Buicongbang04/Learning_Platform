# Lời giải: GPU cloud hay on-prem

## Hướng làm

Kết luận mẫu: với 180 hợp đồng mỗi tháng và ràng buộc dữ liệu không rời máy chủ của khách, GPU cloud công cộng không dùng được
cho production; đề xuất một card GPU on-prem cỡ T4 hay L4 khi tải vượt điểm hoà vốn, còn trước đó giữ `llm-small` trên CPU.
Cloud chỉ dùng cho benchmark và thử model (dữ liệu giả). Số: tokens/s từ `reports/gpu-cloud.md` (nếu chưa đo, ghi "chưa đo"),
USD mỗi triệu token tải đầy và ở tải thật; tải thật suy từ 180 hợp đồng × số câu hỏi × số token mỗi câu trả lời, thường dưới
5% thời gian máy, nên giá mỗi token on-prem cao và đó là lý do chưa nên mua GPU. Bước tiếp: đo lại sau 3 tháng sử dụng.

## Rubric

6 mục, đạt khi ≥ 4.

| Mục | Đạt khi |
| --- | --- |
| Kết luận trước | Câu đầu là kết luận và điều kiện đổi kết luận |
| Số đo thật | Tokens/s lấy từ báo cáo đo hay ghi rõ là giả định có nguồn, không bịa |
| Cùng đơn vị | Hai phía quy về USD (hay đồng) mỗi triệu token ở cùng mức tải |
| Tải thật | Mức tải suy từ khối lượng việc của khách, không lấy 100% |
| Ràng buộc dữ liệu | Nêu rằng hợp đồng không được rời hạ tầng của khách và hệ quả cho lựa chọn cloud |
| Bước tiếp | Đề xuất một bước tiếp theo có ngày và người làm |
