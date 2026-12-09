# Lời giải: trước khi CTO nói "AI tiết kiệm 40%"

## Hướng làm

Đọc bảng dữ kiện như một danh sách nguy cơ sai lệch của phép đo, rồi xếp chúng theo hướng làm con số phồng lên:

- **Chọn mẫu:** 4 người tự nguyện, giỏi công nghệ nhất, chỉ hợp đồng theo mẫu.
- **Mùa vụ:** giai đoạn "sau" có nhiều hợp đồng ngắn; đo có đối chứng chỉ còn khoảng 19%.
- **Hiệu ứng mới lạ và biết mình bị đo:** 3 tuần là quá ngắn để hết hiệu ứng này.
- **Giờ công hay thời gian chờ:** đồng hồ đo giờ công của chuyên viên, nhưng bỏ sót giờ công của trưởng nhóm duyệt lại.
  6 phút trợ lý xử lý trong hàng đợi không tốn giờ công, nên không làm sai con số giờ công; nó chỉ làm thời gian từ lúc
  nhận tới lúc xong giảm ít hơn 40%. Quyết định tuyển người dựa trên giờ công; phòng ban chờ kết quả cảm nhận thời gian chờ.
- **Chất lượng:** tỉ lệ trả lại tăng từ 4% lên 7% là một phần việc dời sang người khác.
- **Phạm vi:** tái bảo hiểm chiếm gần một phần ba thời gian chưa được thử.

Câu thay thế phải dùng con số có đối chứng, nói khoảng, nói phạm vi. Quyết định không tuyển là quyết định lớn hơn con số:
nó cần đo trên mọi loại hợp đồng và tính cả thời gian duyệt lại.

Bài mẫu dưới đây có khoảng 570 từ (không tính bảng và tiêu đề; đếm theo khoảng trắng), đạt 15/15 theo rubric.

---

# Memo: trước khi nói "AI tiết kiệm 40%"

Gửi: ông Phạm Đức Long, Giám đốc Công nghệ
Từ: nhóm triển khai trợ lý rà soát hợp đồng
Ngày: 19/01/2027

## Kết luận

Chúng tôi chưa xác nhận được con số 40%, và đề nghị ông không dùng nó ở Hội đồng quản trị. Con số có đối chứng mà chúng
tôi bảo vệ được là: trợ lý giúp văn phòng Hà Nội rà hợp đồng (trừ tái bảo hiểm) nhanh hơn khoảng 19%, có thể từ 11% tới 27%. Con số
này chưa đủ để quyết định không tuyển 3 người.

## Con số 40% đến từ đâu

Dashboard so 3 tuần trước với 3 tuần sau của 4 chuyên viên tự nguyện dùng thử. Bốn điều cần biết về con số này:

1. Bốn người tự nguyện là những người quen công nghệ nhất ban; người khác chưa chắc như vậy.
2. Ba tuần "sau" rơi vào tháng 11–12, khi có nhiều hợp đồng gia hạn theo mẫu, ngắn hơn bình thường. Khi so với văn phòng
   TP.HCM chưa dùng trợ lý cùng thời gian, mức nhanh hơn chỉ còn khoảng 19%.
3. Đồng hồ chỉ đo giờ công của chuyên viên. Phòng ban gửi hợp đồng còn chờ thêm khoảng 6 phút trợ lý xử lý trong hàng
   đợi, nên họ không thấy nhanh hơn 40%.
4. Ba tuần đầu với công cụ mới, người ta làm hăng hơn và biết mình đang bị theo dõi; hiệu ứng này thường nhạt dần.

Quan trọng nhất: tỉ lệ hợp đồng bị trưởng nhóm trả lại để sửa ở nhóm dùng trợ lý tăng từ 4% lên 7%. Một phần thời gian
"tiết kiệm" của chuyên viên đã thành thời gian duyệt lại của trưởng nhóm, mà dashboard không thấy.

## Rủi ro khi công bố

Nếu ông nói 40% và Ban Pháp chế không tuyển 3 người, ba điều có thể xảy ra trong năm nay. Thứ nhất, hợp đồng tái bảo
hiểm (gần một phần ba thời gian rà soát, chưa được thử) vẫn cần đủ người; ban thiếu người đúng ở loại hợp đồng rủi ro
nhất. Thứ hai, khi đo đầy đủ ra khoảng 19%, con số 40% phải rút lại trước chính Hội đồng quản trị, và
mọi đề xuất sau đó của dự án mất sức nặng. Thứ ba, nếu tỉ lệ trả lại tiếp tục tăng khi ban làm việc với ít
người hơn, sai sót sẽ lọt ra hợp đồng đã ký.

## Câu nên dùng thay thế

"Trong 6 tuần thử ở văn phòng Hà Nội, trợ lý giúp rà hợp đồng nhanh hơn khoảng một phần năm, chưa gồm hợp đồng tái bảo hiểm. Chúng tôi đang đo
trên mọi loại hợp đồng ở cả hai văn phòng và sẽ báo con số cho quyết định nhân sự vào tháng 4."

## Việc cần làm để có con số đứng được

1. Từ tháng 2, bật trợ lý cho TP.HCM theo từng tổ, giữ một tổ chưa bật làm đối chứng thêm 8 tuần. Nhóm triển khai thiết
   kế đo, chị Đỗ Thu Trang chọn tổ.
2. Đo cả thời gian hàng đợi và thời gian trưởng nhóm duyệt lại.
3. Thử hợp đồng tái bảo hiểm trên 40 hợp đồng có người rà song song, so số điều khoản bị bỏ sót.
4. Đầu tháng 4, chúng tôi gửi ông và chị Trang con số theo từng loại hợp đồng, kèm khoảng tin cậy. Quyết định tuyển 3
   người nên chờ tới lúc đó; cần người sớm hơn thì tuyển trước 1 người cho mảng tái bảo hiểm.

---

## Chấm bài mẫu theo rubric

| Tiêu chí | Điểm | Vì sao |
| --- | --- | --- |
| Kết luận và con số thay thế | 2/2 | Đoạn đầu: không xác nhận 40%, dùng 19% (11–27%), chưa đủ cho quyết định tuyển |
| ≥3 lý do gắn dữ kiện | 3/3 | Chọn mẫu tự nguyện, mùa vụ có đối chứng, hiệu ứng mới lạ |
| Giờ công và thời gian chờ | 1/1 | Lý do 3 tách giờ công của chuyên viên khỏi thời gian chờ có 6 phút hàng đợi; đoạn chất lượng nêu giờ công của trưởng nhóm |
| Rủi ro cụ thể | 3/3 | Thiếu người ở mảng tái bảo hiểm, rút lại trước HĐQT, sai sót lọt khi ít người |
| Chất lượng | 2/2 | Tỉ lệ trả lại 4% lên 7%, thời gian chuyển sang trưởng nhóm |
| Câu thay thế | 2/2 | "Khoảng một phần năm", trừ tái bảo hiểm, văn phòng Hà Nội, 6 tuần |
| Kế hoạch đo | 2/2 | Tổ đối chứng 8 tuần, đo hàng đợi và duyệt lại, thử tái bảo hiểm, báo đầu tháng 4, ai làm gì |

Không vi phạm lỗi loại trừ: mọi con số lấy từ đề (19%, 11–27%, 6 phút, 4%–7%); không phủ nhận trợ lý; khoảng 570 từ.

## Lỗi hay gặp

- Mở đầu bằng "con số này có nhiều vấn đề về phương pháp" rồi giảng về DiD: ông Long đọc ba đoạn mà chưa biết nên nói
  gì.
- Chỉ nói "không" mà không đưa câu thay thế. CTO vẫn cần nói một điều tích cực ở Hội đồng quản trị.
- Bỏ qua tỉ lệ trả lại: con số thời gian đẹp nhưng chất lượng xấu đi là con số đổi việc từ người này sang người khác.
- Đề nghị "đợi thêm dữ liệu" không có ngày: quyết định tuyển người sẽ được đưa ra mà không chờ ai.
- Hạ con số xuống 19% nhưng vẫn để nó gánh quyết định không tuyển 3 người.
