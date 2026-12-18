# Lời giải: change request giữa pilot

## Hướng làm

1. Tính `baseline` trên `plan.yaml`: P50 10,63, P80 11,54, P90 12,04 ngày làm việc. Mốc còn 12 ngày, nên kế hoạch hiện
   tại chỉ vừa đủ ở P80 và không có dư cho việc thêm vào đường găng.
2. Phương án OCR đầy đủ: thêm bốn việc của nhóm, nối `dung-thu` vào `ocr-eval` theo yêu cầu của chị Vân. Chuỗi OCR thành
   đường găng mới; P80 15,64, lỡ mốc khoảng 3,6 ngày.
3. Phương án dời OCR: giữ nguyên kế hoạch, P80 11,54, giữ mốc; cái mất là khoảng 1/5 câu hỏi vẫn "không tìm thấy" ở buổi
   nghiệm thu.
4. Phương án thu nhỏ: chọn engine OCR (`ocr-spike`, giữ ước lượng của nhóm) rồi OCR và kiểm tay 60 văn bản được hỏi nhiều
   nhất (việc mới, ước lượng 1/2/4 ngày). Nhánh này dài khoảng 4 ngày ở `m`, song song với nhánh nạp, eval và sửa trích
   dẫn dài 6 ngày, nên P80 gần như không đổi (11,54).
5. Nêu điều con số bỏ qua: mô phỏng không giới hạn số người. Nhóm có hai kỹ sư đã gần kín việc, nên phương án thu nhỏ
   lấy người từ việc sửa trích dẫn. Đặt giới hạn công (3 ngày công) và điều kiện dừng.
6. Đề xuất phương án thu nhỏ, hạn quyết định 15/01/2027 (để còn kịp báo Ban Giám đốc trước 5 ngày làm việc nếu chọn dời
   mốc), mặc định khi quá hạn là dời OCR.

Bài mẫu: `change-request.md`; bản đối chứng mơ hồ cho judge: `controls/change-request-vague.md`.

## Tập chấp nhận (`key.yaml`)

`owners: ["Trần Thu Hà"]`: hợp đồng ghi mọi thay đổi phạm vi do bà Hà duyệt bằng văn bản. Chị Vân hay Ban Giám đốc
không duyệt được change request này, dù họ có ý kiến.

## Judge

**Từ 08/12/2026** (giảm tải judge): rubric còn 6 mục, ngưỡng 3, bỏ mục `deadline`; bằng chứng tối đa 300 ký
tự; judge chỉ để tham khảo với học viên, còn `SOLUTION=1` vẫn đòi bài mẫu đạt ≥5/6 và bản đối chứng dưới 3. Số đo mới
(thời gian và điểm của bài mẫu, bản đối chứng, 3 lần) nằm trong bảng ở mục "Giảm tải và judge chỉ tham khảo" của
`setup/fde/SOFT-SKILLS.md`. Các số 7 mục bên dưới là số đo trước ngày đó.


Rubric 7 mục, ngưỡng 4. Bài mẫu được 7/7 ngay lần chấm đầu (cần 6) ở cả 3 phiên `SOLUTION=1` ngày 07/12/2026 (bản
sau review); bản đối chứng 0/7 ở cả hai lần chấm của mỗi phiên.

Khi dựng bài mẫu:

- Đoạn "Dời OCR sang giai đoạn production: giữ ngày …, nhưng …" không được nhận cho mục `tradeoff`; judge lấy đoạn "Giới
  hạn" thay vào rồi ép trượt mục sau vì trùng bằng chứng. Mở đầu bằng nhãn "Cái mất khi giữ mốc:" thì đúng.
- Chỉ đổi id mục `estimate_limit` thành tên khác đã làm bài mẫu rơi từ 7 xuống 2/7. Id rubric cũng là một phần của prompt.
- Bản đối chứng đầu tiên còn nhắc "OCR" và "văn bản scan" được 3/7; sát ngưỡng quá. Bản hiện tại bỏ mọi chi tiết, 0/7.

## Lỗi hay gặp

- Chỉ ghi phần việc thêm vào `tasks` của phương án: bộ chấm tính trên đúng danh sách đó, P80 ra con số của riêng nhánh OCR.
- Thêm OCR mà không nối `dung-thu` vào `ocr-eval`: P80 thấp một cách giả tạo, test nhất quán báo lỗi.
- Hạ ước lượng của nhóm ("OCR chắc chỉ 2 ngày") để phương án đầy đủ giữ được mốc. Ước lượng là của người làm; muốn đổi thì
  thêm một việc mới có id khác và giải thích.
- Cộng tay `m` của các việc thêm (2 + 4 + 2 + 1 = 9) rồi cộng vào ngày hiện tại: bỏ qua cả song song lẫn đuôi phải.
- Change request kết thúc bằng "mong chị phản hồi sớm": không hạn, không mặc định, tới ngày nghiệm thu vẫn chưa ai quyết.
