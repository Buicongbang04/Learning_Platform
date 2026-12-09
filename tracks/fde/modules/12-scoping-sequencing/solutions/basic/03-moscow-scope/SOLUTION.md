# Lời giải: MoSCoW cho backlog pilot

## Hướng làm

1. Đọc `context` trước backlog. Bốn câu trong đó biến bốn hạng mục thành bắt buộc: quy định SSO của Ban An toàn thông
   tin (đăng nhập AD), yêu cầu văn bản mật (ACL), hợp đồng nghiệm thu bằng bộ câu hỏi có nhãn (eval), hợp đồng 20 chuyên
   viên dùng thử (hướng dẫn).
2. Đóng theo phụ thuộc: eval cần nạp văn bản, nạp văn bản cần SSO, SSO cần cài đặt; hướng dẫn cần ACL. Nhóm phải có là
   `B01 B02 B03 B04 B05 B12`, 13 ngày công trên 16.
3. Ba ngày còn lại là dự phòng, không phải chỗ nhét thêm việc. Backup và dashboard vào nhóm nên có; Word và nền tối vào
   nhóm có thể có.
4. Won't: OCR (8 ngày, một mình nó làm nhóm phải có lên 21 ngày), Teams (5 ngày, cần một quy trình duyệt chưa bắt đầu),
   giao diện tiếng Anh và email hằng tuần (không người dùng nào của pilot cần).

Bài mẫu: `scope.md`; bản đối chứng mơ hồ cho judge: `controls/scope-vague.md` (cùng frontmatter, phần thân và lý do
won't chung chung).

## Tập chấp nhận (`key.yaml`)

`required_must: [B02, B04, B05, B12]`. Bốn hạng mục này có câu trong `context` nói rõ "không có thì không được" hay
"hợp đồng ghi". `B01`, `B03` không nằm trong tập vì luật đóng theo phụ thuộc đã buộc chúng.

Phần còn lại là phán đoán, mọi cách xếp bảo vệ được đều qua test: backup (`B07`) có thể là must (tổng 14 ngày, vẫn vừa),
dashboard có thể là could hay won't, Teams có thể là could. OCR không thể là must: 13 + 8 = 21 > 16.

## Judge

**Từ 08/12/2026** (giảm tải judge): rubric còn 6 mục, ngưỡng 3, bỏ mục `should_condition`; bằng chứng tối đa 300 ký
tự; judge chỉ để tham khảo với học viên, còn `SOLUTION=1` vẫn đòi bài mẫu đạt ≥5/6 và bản đối chứng dưới 3. Số đo mới
(thời gian và điểm của bài mẫu, bản đối chứng, 3 lần) nằm trong bảng ở mục "Giảm tải và judge chỉ tham khảo" của
`setup/fde/SOFT-SKILLS.md`. Các số 7 mục bên dưới là số đo trước ngày đó.


Rubric 7 mục, ngưỡng 4. Bài mẫu được 7/7 ngay lần chấm đầu (cần 6) ở cả 3 phiên `SOLUTION=1` ngày 07/12/2026 (bản
sau review); bản đối chứng 0/7 ở cả hai lần chấm của mỗi phiên.

Khi dựng bài mẫu, model 3b rất nhạy với cách viết. Ba thay đổi đưa bài mẫu từ 3–5/7 lên 7/7:

- Xếp các mục rubric theo **thứ tự chúng xuất hiện trong bài** (quy định, phụ thuộc, dự phòng, nên có, loại, bàn lại,
  duyệt). Thứ tự khác làm model bỏ trống xen kẽ các mục.
- Mở đầu mỗi ý bằng một nhãn ngắn ("Vì sao SSO bắt buộc:", "Khi nào bàn lại OCR:", "Người duyệt:").
- Câu làm bằng chứng không lặp quá nửa số từ của tiêu chí, và không chép 6 từ liền nhau của nó.

Sau review, mục `capacity` ("tổng ngày công của nhóm phải có và năng lực sprint") bị bỏ khỏi rubric: judge cho nó đạt bằng
câu mở đầu không có con số, còn câu tự nhiên có đủ hai con số thì bị ép trượt vì trùng từ với tiêu chí; kiểm xác định
`test_must_fits_capacity` đã chấm đúng điều đó. Thay bằng `should_condition` (hạng mục nên có làm khi nào, theo thứ tự
nào), điều test không chấm được. Với rubric mới, đoạn "Con số chính: 13 trên 16 ngày công" làm bài mẫu rơi xuống 5–6/7
(đoạn mở đầu không khớp mục nào của rubric), nên bài mẫu bỏ đoạn đó; con số nằm ở frontmatter (`must_days`,
`capacity_days`).

## Lỗi hay gặp

- Xếp eval vào must mà để việc nạp văn bản ở should: test đóng theo phụ thuộc báo `B05 cần B03`.
- Đưa OCR vào must vì "khách nhắc nhiều": nhóm phải có lên 21 ngày.
- Lý do won't kiểu "chưa cần thiết": không nói cái giá (ngày công) hay điều kiện để bàn lại, sponsor không có gì để đồng
  ý hay phản đối.
- Xếp kín 16/16 ngày: buổi chờ Khối Công nghệ mở kết nối tới AD đầu tiên làm trễ cả sprint.
