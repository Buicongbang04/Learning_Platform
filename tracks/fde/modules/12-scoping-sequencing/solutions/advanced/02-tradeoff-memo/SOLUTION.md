# Lời giải: memo trade-off scope/speed/quality

## Hướng làm

Đọc lại đòi hỏi với lịch bên ngoài nhóm trước khi nhìn ước lượng của nhóm. 6 tuần từ 08/02/2027 là khoảng 22/03/2027,
trong khi Ban An toàn thông tin chỉ bắt đầu kiểm thử từ 15/03 và mất 2–3 tuần. Vì vậy **không phương án nào** mở được cho
người ngoài Khối Pháp chế trong 6 tuần, dù nhóm làm nhanh đến đâu. Đó là câu "không" chính, và nó không phải lỗi của nhóm.
Phần còn lại là chọn: trong 6 tuần làm gì để ngày kiểm thử xong là ngày mở được.

Ba góc để đổi: phạm vi (bỏ Teams, dời OCR), ngày (giữ OCR, dời mốc), nguồn lực (thêm kỹ sư). Chất lượng không phải một
góc được đổi ngầm: 300 người trên máy CPU có thể làm P95 vượt 20 giây, nên mọi phương án đều giữ bước thử tải trước khi
mở.

Bài mẫu dưới đây có khoảng 550 từ (không tính bảng và tiêu đề), đạt 15/15 theo rubric.

---

# Memo: mở rộng hỏi đáp quy chế trong 6 tuần

Gửi: bà Trần Thu Hà, Giám đốc Khối Pháp chế
Từ: nhóm triển khai quillo
Ngày: 09/02/2027

## Kết luận

Trong 6 tuần, chúng tôi làm xong được việc mở rộng cho 300 người và mở ngay cho toàn Khối Pháp chế. Ba khối còn lại vào
được ngay sau khi Ban An toàn thông tin kiểm thử xong, khoảng đầu tháng 4. Đọc văn bản scan và hỏi trong Teams không kịp
trong 6 tuần.

## Con số

Ban Giám đốc muốn xong trong 6 tuần, tức 30 ngày làm việc. Với độ chắc chắn 80%, nhóm cần:

| Phạm vi | Ngày làm việc (chắc 80%) | So với 30 ngày |
| --- | --- | --- |
| Chỉ mở rộng 300 người | 28 | Kịp |
| Mở rộng + đọc văn bản scan | 41 | Trễ khoảng 2 tuần |
| Toàn bộ, kể cả Teams | 55 | Trễ khoảng 5 tuần |

Con số "chắc 80%" nghĩa là 10 lần làm thì khoảng 8 lần xong trước ngày đó. Hứa theo con số trung bình thì một nửa số lần
trễ.

Riêng việc cho người ngoài Khối Pháp chế dùng còn phụ thuộc kiểm thử bảo mật bắt đầu 15/03 và kéo dài 2–3 tuần. Lịch đó
không nằm trong tay nhóm.

## Phương án

**1. Bớt phạm vi, giữ 6 tuần.** Mở rộng 300 người trong 28 ngày; văn bản scan và Teams sang đợt sau. Khối Pháp chế dùng
đầy đủ từ tuần 6, ba khối khác từ khi kiểm thử xong. Cái mất: khoảng 1 trên 5 câu hỏi về văn bản cũ vẫn trả lời "không
tìm thấy" tới đợt sau.

**2. Giữ văn bản scan, dời ngày.** Mở rộng cùng văn bản scan xong sau khoảng 8 tuần (41 ngày), muộn hơn 6 tuần khoảng 2
tuần. Vì kiểm thử cũng chỉ xong đầu tháng 4, ba khối nghiệp vụ thực tế chỉ chậm khoảng một tuần so với phương án 1.

**3. Thêm một kỹ sư.** Mở rộng cùng văn bản scan còn khoảng 34 ngày, vẫn quá 30 ngày. Người mới cần một tuần làm quen và
nhóm phải dành thời gian hướng dẫn, nên thêm một người không rút ngắn được một phần ba thời gian.

Với cả ba phương án, trước khi mở cho 300 người, nhóm thử tải với 30 người hỏi cùng lúc. Nếu thời gian trả lời vượt 20
giây, cần thêm máy chủ hoặc GPU, và mua GPU mất 8–10 tuần. Chúng tôi không mở cho 300 người khi chưa có kết quả thử tải
này, dù đã tới ngày.

## Điều chúng tôi không làm

Chúng tôi không làm tích hợp Teams trong đợt này. Nó thêm khoảng 14 ngày làm việc, cần Khối Công nghệ duyệt một ứng dụng
Teams nội bộ, và chưa ai đo được người dùng có hỏi trong Teams nhiều hơn trên trang web không. Thay vào đó, nhóm đặt đường
dẫn tới quillo trong kênh Teams của từng khối (nửa ngày làm), rồi đếm số lượt dùng trong một tháng trước khi quyết.

## Đề xuất và quyết định cần có

Đề xuất phương án 2: giữ văn bản scan, nhận ngày khoảng 8 tuần. Lý do: ba khối nghiệp vụ chỉ vào sau kiểm thử bảo mật,
nên dời ngày chỉ làm họ chậm khoảng một tuần, trong khi Khối Pháp chế có đủ văn bản cũ ngay từ đợt này.

Cần bà chọn một trong ba phương án trước 17 giờ ngày 12/02/2027, để nhóm báo lại Ban Giám đốc mốc chắc 80% trong cuộc
họp giao ban ngày 15/02. Quá hạn đó chưa có quyết định, nhóm làm theo phương án 1, vì đó là phương án duy nhất giữ đúng 6
tuần.

---

## Chấm bài mẫu theo rubric

| Tiêu chí | Điểm | Vì sao |
| --- | --- | --- |
| Kết luận ở đoạn đầu | 2/2 | Đoạn "Kết luận" nói cái làm được, cái không làm được, mốc ba khối |
| Đòi hỏi so với P80 | 2/2 | 30 ngày so với 28/41/55; giải thích "chắc 80%" bằng lời thường |
| ≥3 phương án đổi một góc, có số | 4/4 | Bớt phạm vi (28 ngày), dời ngày (41), thêm người (34), mỗi phương án nêu cái mất |
| Câu "không" | 3/3 | Không làm Teams: lý do (14 ngày, quy trình duyệt, chưa có số đo), điều làm thay (đường dẫn trong kênh, đếm lượt dùng) |
| Chất lượng không bị đổi ngầm | 2/2 | Thử tải bắt buộc trước khi mở cho 300 người; kiểm thử bảo mật giữ nguyên |
| Đề xuất, quyết định, người, hạn | 2/2 | Phương án 2 có lý do; bà Hà quyết trước 12/02; mặc định khi quá hạn |

Không vi phạm lỗi loại trừ: mọi mốc nói theo mức chắc 80%; không phương án nào bỏ kiểm thử bảo mật hay thử tải; dưới 700
từ.

Phương án 2 không phải đáp án duy nhất. Đề xuất phương án 1 cũng đạt nếu lý do bằng con số (giữ đúng lời hứa 6 tuần với Ban
Giám đốc, văn bản scan sang đợt sau với ngày cụ thể).

## Lỗi hay gặp

- Mở đầu bằng bối cảnh dự án và để kết luận ở đoạn cuối: sponsor đọc ba đoạn đầu trên điện thoại rồi trả lời "vậy làm
  kịp không?".
- Báo P50 (36 ngày cho mở rộng + văn bản scan) vì nghe gần 30 hơn. Một nửa số lần sẽ trễ.
- Phương án "làm thêm giờ để kịp": thực chất là đổi chất lượng và sức người mà không nói ra.
- Nói "không" mà không có điều làm thay: sponsor nghe thành "không hợp tác", và đòi hỏi quay lại qua người khác.
- Coi thêm người là giảm tuyến tính (ba người thì nhanh gấp rưỡi).
