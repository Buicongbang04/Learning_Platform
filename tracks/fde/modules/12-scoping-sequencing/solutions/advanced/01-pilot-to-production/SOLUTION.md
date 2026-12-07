# Lời giải: kế hoạch pilot → production có tiêu chí thoát

## Hướng làm

Bắt đầu từ danh sách những điều pilot **chưa** chứng minh: máy CPU chịu được 30 người hỏi cùng lúc không; OCR cho 340
văn bản còn lại có giữ được trích dẫn đúng không; ACL có đúng khi có bốn khối thay vì một; Khối Công nghệ có tự vận hành
và tự khôi phục được không; hệ thống có qua kiểm thử bảo mật không. Mỗi giai đoạn chứng minh vài điều trong danh sách,
và tiêu chí thoát là bằng chứng của chúng. Hai việc có thời gian chờ nằm ngoài tay đội (lịch kiểm thử của Ban An toàn
thông tin, mua GPU 8–10 tuần) phải được khởi động ngay tuần đầu.

Bài mẫu dưới đây có khoảng 880 từ (không tính bảng và tiêu đề), đạt 20/20 theo rubric; phần cuối giải thích cách chấm.

---

# Kế hoạch pilot → production: hỏi đáp quy chế, Ngân hàng TMCP Phương Nam

## 1. Các giai đoạn

| Giai đoạn | Người dùng | Văn bản | Hạ tầng | Thời lượng (P50 / P80) |
| --- | --- | --- | --- | --- |
| 0. Pilot (đã xong 29/01/2027) | 20 chuyên viên pháp chế | 1.200 có lớp chữ + 60 bản scan | 1 VM, 16 vCPU, không GPU | 4 tuần |
| 1. Mở rộng trong Khối Pháp chế | 60 người, toàn Khối Pháp chế | 1.600, gồm 340 bản scan còn lại | Cùng VM | 8 / 9 tuần, kết thúc khi kiểm thử bảo mật xong |
| 2. Production có kiểm soát | 300 người, thêm 3 khối nghiệp vụ | 1.600 + văn bản của 3 khối | VM thứ hai hoặc GPU, theo kết quả đo ở giai đoạn 1 | 6 / 8 tuần |
| 3. Bàn giao vận hành | 300 người | Như trên | Như trên, Khối Công nghệ vận hành | 2 tuần hypercare |

Giai đoạn 1 giữ người dùng trong Khối Pháp chế vì hai lý do. Văn bản mật và ACL vẫn chỉ có một nhóm người. Ban An toàn
thông tin chưa kiểm thử, nên chưa được mở cho người ngoài khối.

Giai đoạn 2 không mở cho cả 300 người trong một ngày. Mỗi tuần thêm một khối nghiệp vụ, khối có ít văn bản mật nhất
vào trước. Nhờ vậy một lỗi phân quyền hay một đỉnh tải bất ngờ chỉ chạm tới một khối, và nhóm có số liệu của tuần trước
để quyết có thêm khối tiếp theo hay không.

## 2. Tiêu chí thoát từng giai đoạn

Giai đoạn 1 thoát (cổng 1, cũng là điều kiện mở cho người ngoài Khối Pháp chế) khi đủ năm điều. Việc kỹ thuật của
giai đoạn xong sau khoảng 5–6 tuần; phần còn lại là chờ Ban An toàn thông tin kiểm thử, trong lúc đó 60 người của Khối
Pháp chế vẫn dùng và số đo tiếp tục được ghi:

| Chỉ số | Ngưỡng | Nguồn đo |
| --- | --- | --- |
| Trích dẫn đúng trên bộ 50 câu (40 cũ + 10 câu trên văn bản scan) | ≥ 0,90 | eval, `citation_precision`, lần thấp nhất trong 3 lần chạy |
| P95 thời gian trả lời giờ cao điểm, 10 ngày làm việc liên tiếp | ≤ 20 giây | `/metrics`, histogram `quillo_ask_seconds` |
| Thử tải 30 người hỏi cùng lúc, P95 | ≤ 20 giây | Kịch bản tải chạy trên VM pilot, đọc `quillo_ask_seconds` |
| Độ sẵn sàng giờ hành chính | ≥ 0,995 | `/healthz` mỗi phút |
| Kiểm thử xâm nhập | 0 lỗi mức cao còn mở | Báo cáo của Ban An toàn thông tin |

Giai đoạn 2 thoát khi đủ bốn điều:

| Chỉ số | Ngưỡng | Nguồn đo |
| --- | --- | --- |
| Trích dẫn đúng, bộ 80 câu (thêm 30 câu của 3 khối) | ≥ 0,90 | eval, `citation_precision` |
| Rò rỉ quyền: câu hỏi của người khối A trả về văn bản của khối B | 0 trên 40 câu thử | eval ACL với 4 tài khoản thử |
| P95 thời gian trả lời, 300 người, 10 ngày | ≤ 20 giây | `quillo_ask_seconds` |
| Khối Công nghệ tự khôi phục từ backup, không có đội triển khai | ≤ 60 phút | Diễn tập `ops/restore.sh`, anh Long chạy |

Bộ câu hỏi lớn dần theo phạm vi: chị Ngô Bích Vân viết thêm 10 câu trên văn bản scan cho giai đoạn 1, mỗi khối nghiệp
vụ cử một người viết 10 câu cho giai đoạn 2. Câu cũ được giữ nguyên để so sánh được giữa các giai đoạn; nếu trích dẫn
trên câu cũ giảm, đó là dấu hiệu chỉ mục mới làm hỏng thứ đã chạy.

Giai đoạn 3 kết thúc khi Khối Công nghệ trực hai tuần liền mà không cần gọi đội triển khai cho sự cố mức cao, và runbook
backup, khôi phục, xoay vòng secret đã được chính họ chạy ít nhất một lần.

## 3. Cổng quyết định

Mỗi cổng là một buổi họp 45 phút với bảng số liệu gửi trước một ngày. Bà Trần Thu Hà quyết qua cổng 1. Cổng 2 cần thêm
chữ ký của ông Lê Minh Quân (bảo mật) và anh Phạm Đức Long (vận hành), vì từ đó hệ thống phục vụ người ngoài Khối Pháp
chế và do Khối Công nghệ chịu trách nhiệm.

Khi một tiêu chí trượt:

- Trích dẫn hay thời gian trả lời trượt: kéo dài giai đoạn tối đa 2 tuần để sửa, đo lại đúng chỉ số đó. Trượt lần hai thì
  họp đổi phạm vi (ví dụ bỏ văn bản scan chất lượng thấp khỏi chỉ mục).
- Thử tải 30 người trượt: không mở giai đoạn 2 trên máy hiện tại; dùng đơn mua GPU đã chuẩn bị (mục 4).
- Kiểm thử bảo mật có lỗi mức cao: giai đoạn 2 không bắt đầu tới khi lỗi được sửa và Ban kiểm lại.
- Rò rỉ quyền ở giai đoạn 2: lùi về chỉ Khối Pháp chế trong ngày, giữ người dùng 3 khối ở chế độ chờ.

## 4. Thứ tự theo rủi ro

1. **Tuần 1: thử tải 30 người.** Đây là rủi ro lớn nhất vì nếu máy CPU không chịu nổi, giải pháp là GPU, và mua GPU mất 8–10
   tuần. Cùng tuần đó, nhóm gửi Khối Công nghệ hồ sơ mua GPU ở trạng thái "chuẩn bị", để nếu cần thì chỉ còn bước duyệt.
2. **Tuần 1: đặt lịch kiểm thử của Ban An toàn thông tin.** Lịch kín tới giữa tháng 3; đặt muộn một tuần là giai đoạn 2
   lùi một tuần.
3. **Tuần 1–3: OCR 340 văn bản còn lại.** Văn bản scan chất lượng kém là nơi trích dẫn sai dễ xảy ra nhất; biết sớm thì
   còn thời gian bỏ bớt hay xin bản tốt hơn.
4. **Giai đoạn 2: ACL bốn khối.** Rủi ro rò rỉ quyền chỉ đo được khi có nhiều khối, nên bộ câu thử ACL viết trước khi người
   dùng thật vào.
5. Dashboard, xuất Word, các tiện ích khác để sau cổng 2.

## 5. Sẵn sàng vận hành

- Backup hằng đêm bằng `ops/backup.sh`, giữ 14 bản; diễn tập khôi phục mỗi giai đoạn một lần, lần cuối do Khối Công nghệ tự
  chạy.
- Giám sát: Prometheus của khách scrape `/metrics`; cảnh báo khi `quillo_model_up` bằng 0 quá 5 phút hoặc P95
  `quillo_ask_seconds` quá 20 giây trong 30 phút.
- Người trực: giai đoạn 1–2, đội triển khai trực giờ hành chính, Khối Công nghệ nhận cảnh báo ngoài giờ; giai đoạn 3 đảo
  ngược.
- Bàn giao: runbook ba thủ tục (backup, khôi phục, xoay vòng secret OIDC), mỗi thủ tục được người của Khối Công nghệ chạy
  thử trước khi ký bàn giao.

## 6. Lịch dạng khoảng và giả định

| Mốc | P50 | P80 |
| --- | --- | --- |
| Xong việc kỹ thuật giai đoạn 1 | 05/03/2027 | 12/03/2027 |
| Kiểm thử bảo mật xong, qua cổng 1 | 26/03/2027 | 02/04/2027 |
| Hết giai đoạn 2 | 07/05/2027 | 28/05/2027 |
| Hết hypercare | 21/05/2027 | 11/06/2027 |

Ước lượng theo quy tắc ba điểm và Monte Carlo của bài basic 01, trên kế hoạch việc của từng giai đoạn. Kiểm thử bảo
mật là việc của Ban, nhóm không ước lượng được, nên lịch dùng con số Ban đưa (2–3 tuần) làm khoảng. Giả định chính:
máy hiện tại qua thử tải 30 người (nếu không, hồ sơ GPU chuẩn bị sẵn được duyệt ngay sau thử tải tuần 1, GPU về khoảng
29/03–12/04, giai đoạn 2 lùi tối đa khoảng 2 tuần và P80 hết hypercare thành khoảng 25/06, vẫn trước 30/06 nhưng không còn
dư); Ban An toàn thông tin bắt đầu kiểm thử đúng 15/03; mỗi giai đoạn tối đa một lần kéo dài vì tiêu
chí trượt. Bà Hà được báo mốc P80, không báo P50, khi hứa với Ban Giám đốc.

## 7. Rủi ro

| Rủi ro | Dấu hiệu | Phương án |
| --- | --- | --- |
| Máy CPU không chịu 300 người | Thử tải 30 người có P95 > 20 giây | Duyệt đơn GPU đã chuẩn bị; giai đoạn 2 mở dần theo khối |
| Lịch kiểm thử bị dời | Ban chưa xác nhận lịch sau tuần 2 | Bà Hà nói chuyện trực tiếp với ông Quân; giai đoạn 1 kéo dài, không mở sớm |
| Văn bản scan chất lượng kém | Trích dẫn trên 10 câu scan < 0,8 | Bỏ những bản không đọc được khỏi chỉ mục, xin Khối Pháp chế bản gốc |
| Khối Công nghệ chưa sẵn sàng nhận vận hành | Diễn tập tự chạy thất bại | Kéo dài hypercare 2 tuần, đào tạo lại theo runbook |

---

## Chấm bài mẫu theo rubric

| Tiêu chí | Điểm | Vì sao |
| --- | --- | --- |
| Giai đoạn có phạm vi và thời lượng | 3/3 | Bốn giai đoạn, mỗi giai đoạn có người dùng, văn bản, hạ tầng, P50/P80 |
| Tiêu chí thoát đo được | 5/5 | Mỗi chỉ số có ngưỡng số và nguồn có thật: eval, `quillo_ask_seconds`, `/healthz`, `ops/restore.sh`, báo cáo kiểm thử |
| Cổng quyết định | 3/3 | Người quyết từng cổng, tài liệu gửi trước, việc làm cụ thể cho từng loại trượt |
| Thứ tự theo rủi ro | 3/3 | Thử tải và hồ sơ GPU tuần 1 vì thời gian chờ 8–10 tuần; đặt lịch kiểm thử tuần 1 |
| Sẵn sàng vận hành | 3/3 | Diễn tập do khách tự chạy, cảnh báo có ngưỡng, người trực, bàn giao có điều kiện |
| Lịch dạng khoảng | 2/2 | P50/P80 cho từng mốc, giả định nói rõ, hứa theo P80 |
| Rủi ro | 1/1 | Có dấu hiệu nhận biết và phương án |

Không vi phạm lỗi loại trừ: mọi tiêu chí thoát là số; người ngoài Khối Pháp chế chỉ vào sau cổng có chữ ký bảo mật; không
có mốc nào là một ngày đơn.

## Lỗi hay gặp

- Giai đoạn chia theo thời gian ("tháng 2, tháng 3") thay vì theo điều cần chứng minh: tới cuối tháng không biết có được
  qua hay không.
- Tiêu chí "không có sự cố nghiêm trọng": không nói đo ở đâu, ai xác nhận.
- Để thử tải tới tuần trước giai đoạn 2: lúc đó mới biết cần GPU thì đã muộn 8–10 tuần.
- Tính hypercare là "đội triển khai trực thêm" mà không có điều kiện kết thúc, nên đội không bao giờ rút ra được.
