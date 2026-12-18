# Tình huống giữa pilot: khách đòi thêm OCR

Tình huống hư cấu, tiếp nối pilot hỏi đáp quy chế ở Khối Pháp chế, Ngân hàng TMCP Phương Nam. Ngân hàng, con người và
số liệu đều không có thật.

## Email của sponsor, 13/01/2027, 16:40

> Gửi anh chị nhóm triển khai,
>
> Hai ngày qua các chuyên viên hỏi nhiều về quyết định và công văn cũ, mà phần lớn những văn bản này là bản scan nên hệ
> thống trả lời "không tìm thấy". Chị Vân đếm được 11 trên 50 câu hỏi rơi vào trường hợp này. Tôi muốn trong pilot
> này hệ thống đọc được cả khoảng 400 văn bản scan, để buổi nghiệm thu 29/01 cho Ban Giám đốc thấy đủ.
>
> Trần Thu Hà, Giám đốc Khối Pháp chế

## Ghi chú của nhóm triển khai

- Kế hoạch còn lại tới mốc nghiệm thu nằm trong `plan.yaml` (`tasks`), ước lượng ba điểm theo ngày làm việc. Từ
  14/01/2027 tới 29/01/2027 còn 12 ngày làm việc (`deadline_days`).
- Nhóm đã ước lượng việc OCR đầy đủ cho 400 văn bản (`ocr_tasks` trong `plan.yaml`):
  - `ocr-spike`: chọn engine OCR chạy offline có tiếng Việt, thử trên 20 văn bản mẫu;
  - `ocr-pipeline`: đưa OCR vào bước nạp tài liệu của quillo (quillo 1.1.0 chỉ đọc PDF có lớp chữ);
  - `ocr-nap`: chạy OCR và nạp 400 văn bản;
  - `ocr-eval`: thêm 10 câu hỏi trên văn bản scan vào bộ eval và kiểm trích dẫn; cần bộ eval hiện tại chạy xong.
- Chị Vân nhắc: chuyên viên chỉ dùng thử trên văn bản scan khi trích dẫn trên chúng đã được kiểm. Nếu 400 văn bản scan
  được nạp trong pilot, việc `dung-thu` phải chờ `ocr-eval`.
- Hợp đồng pilot: mọi thay đổi phạm vi do bà Trần Thu Hà duyệt bằng văn bản. Ngày nghiệm thu chỉ dời được khi bà Hà đồng
  ý và Ban Giám đốc được báo trước 5 ngày làm việc.
- Nhóm có hai kỹ sư. Kế hoạch trong `plan.yaml` đã dùng gần hết thời gian của cả hai.
