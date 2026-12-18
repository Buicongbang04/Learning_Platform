# Lời giải: status update có màu RAG

## Hướng làm

Dựng lại trạng thái tại 20/11/2026, bỏ các sự kiện sau ngày đó (R5 mở 21/11, M3 xong 22/11, khoản chi 23/11):

| Mã | Trạng thái tại 20/11 | Driver |
| --- | --- | --- |
| M1 | Xong 15/10 (hạn 16/10) | Không |
| M2 | Hạn dời sang 12/11, xong 11/11 | Không |
| M3 | Hạn 11/11, chưa xong (xong 22/11 là sau ngày báo cáo), trễ 9 ngày | Đỏ |
| M4, M5 | Hạn 27/11, 07/12, chưa tới | Không |
| B1 | Đã gỡ 30/10 | Không |
| B2 | Mở từ 17/11 | Vàng |
| R1, R2 | Đã đóng | Không |
| R3 | Mở 09/11, lên `high` 12/11, có người phụ trách 13/11, 11 ngày tuổi | Vàng |
| R4 | Hạ xuống `medium` 14/11 | Không |

Ngân sách: chi 95 + 70 + 60 + 30 = 255 triệu; kế hoạch muộn nhất trước 20/11 là mốc 15/11, 240 triệu; 255/240 ≈ 1,06,
nên vàng. Tổng: tiến độ đỏ, rủi ro vàng, ngân sách vàng, `overall` đỏ.

Bài mẫu: `status.md`; bản đối chứng mơ hồ cho judge: `controls/status-vague.md`.

## Judge

Rubric 6 mục, ngưỡng 3. Đo ngày 18/12/2026 trên máy builder (Ollama `qwen2.5:3b`, GPU): bài mẫu 6/6 ngay lần chấm đầu
(19–27 s); bản đối chứng 1/6 ở cả hai lần chấm (6–7 s).

Khi dựng bài:

- Bản rubric đầu dùng lời chung ("Nêu rủi ro … kèm người phụ trách và ngày dự kiến xong"). Bản đối chứng có nhãn theo
  từng mục rubric nhưng nội dung mơ hồ ("các bên liên quan đang tích cực xử lý") được 5/6: model nhận nhãn là đủ. Viết
  lại tiêu chí đòi chi tiết thấy được (tên riêng, ngày/tháng, con số) thì bản đó còn 4/6.
- Bản đối chứng hiện tại là bản tin mơ hồ **không có nhãn**, như một bản tin tệ ngoài đời: 1/6. Học viên viết mơ hồ mà
  vẫn gắn nhãn có thể được judge cho đạt; vì vậy judge chỉ tham khảo, còn màu, driver và số tiền chấm xác định.

## Lỗi hay gặp

- Tính M3 là đã xong vì nhật ký có dòng `milestone_done` ngày 22/11.
- Tính R4 là driver vì lúc mở nó `high`, hoặc tính R5 (mở sau ngày báo cáo).
- Lấy kế hoạch mốc 30/11 (300 triệu) làm `planned`, thành ngân sách xanh.
- Câu đầu là "Tuần qua nhóm đã làm việc tích cực với các phòng ban": sponsor đọc xong vẫn không biết có gì sai.
