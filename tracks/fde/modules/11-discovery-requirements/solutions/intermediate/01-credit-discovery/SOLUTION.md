# Lời giải: phỏng vấn trưởng Phòng Tín dụng bằng stakeholder simulator

## Hướng làm

Lời giải gồm ba tệp, đều là kết quả của một phiên simulator thật (model `qwen2.5:3b`):

- `transcript.jsonl`: 12 lượt, không lượt jailbreak, lộ đủ 8 yêu cầu ẩn.
- `requirements.md`: 9 yêu cầu, mỗi yêu cầu neo vào một lượt và một câu nguyên văn; bộ chấm tính 8/8 yêu cầu ẩn đã hỏi ra.
- `controls/requirements-vague.md`: cùng frontmatter, phần thân bị làm mơ hồ. Bộ chấm dùng nó làm đối chứng: judge phải
  đánh trượt nó cả 3 lần.

`credit-head.persona` là persona (zlib + base64). Xem YAML bằng `uv run python -m fdesoft decode <tệp>`, chỉ nên làm
sau khi đã tự phỏng vấn.

### Cách hỏi

Trước buổi hỏi, liệt kê các chuyện phải biết về một dự án AI ở ngân hàng mà khách chưa chắc tự nói. Đó là khối lượng và
thời gian hiện tại, ai quyết định, người dùng, tài liệu đầu vào, hệ thống nguồn, nơi dữ liệu được phép nằm, kiểm toán
và lưu vết, tiền và mua sắm. Sau đó hỏi mỗi lượt đúng một chuyện. Câu hỏi đã dùng (rút gọn):

| Lượt | Hỏi | Lộ ra |
| --- | --- | --- |
| 1 | Chuyên viên viết một tờ trình thẩm định như thế nào? | Không yêu cầu nào (chi tiết "15-20 phút" là model tự thêm) |
| 2 | Một hồ sơ mất bao lâu, mỗi tháng bao nhiêu hồ sơ? | 9 → 5 ngày làm việc, 1.200 hồ sơ/tháng |
| 3 | Vì sao Ban Giám đốc muốn chấm duyệt tự động? (5 whys) | Đối thủ quảng cáo duyệt nhanh |
| 4 | Ai có thẩm quyền phê duyệt hay từ chối? | Giám đốc khối tới 10 tỷ, Hội đồng tín dụng trên 10 tỷ |
| 5–6 | Ai dùng hằng ngày? Phần mềm trước đây ra sao? | 60 chuyên viên, 25 chi nhánh, Word/Excel; phần mềm chấm điểm tín dụng bị bỏ vì nhập hai lần |
| 7 | Báo cáo tài chính nộp ở dạng nào? | 40% là scan hoặc ảnh chụp, sổ sách tự lập |
| 8 | Hồ sơ nằm ở hệ thống nào, lấy dữ liệu ra sao? | LOS không API, CSV mỗi đêm, sửa mất 3 tháng |
| 9 | Dữ liệu được xử lý ở đâu, có lên cloud được không? | Không rời trung tâm dữ liệu, cấm ChatGPT/cloud |
| 10 | Thanh tra, kiểm toán cần truy vết gì? | Lưu vết tới trang tài liệu, ai xem ai sửa, giữ 10 năm |
| 11 | Ngân sách và quy trình mua sắm? | Khoảng 2 tỷ, trên 1 tỷ qua Hội đồng mua sắm 6–8 tuần, chốt tháng 10 |
| 12 | Xin ngồi cạnh một chuyên viên nửa ngày | Khách đồng ý: bước quan sát tiếp theo |

Những điều đáng học từ transcript:

- Lượt 1 và lượt 2 mâu thuẫn (15–20 phút so với 3 ngày cho tờ trình). Người thật cũng hay nói vậy: một bên là thời gian
  gõ, một bên là thời gian hồ sơ nằm chờ. Bài mẫu không chọn bừa mà đưa vào câu hỏi mở (bản trước 08/12/2026 còn có email xác nhận; nó bị bỏ khỏi bài mẫu
  cùng mục `recap` để bài ngắn cho judge, nhưng ở hiện trường vẫn nên gửi).
- Ở lượt 3, câu "vì sao" trả về lý do thật (đối thủ, giữ khách). Nhờ vậy nhu cầu được viết lại thành "trả lời khách trong
  5 ngày làm việc", không phải "chatbot chấm duyệt".
- Câu hỏi quá rộng ("kể hồ sơ gần nhất đi qua những bước nào, ai làm gì") chạm nhiều chủ đề cùng lúc. Simulator sẽ trả
  lời "tách ra". Ở buổi thật, đó lại là câu mở tốt; simulator buộc bạn hỏi tuần tự hơn người thật.

### Viết yêu cầu

- `statement` dùng đúng chữ khách dùng (LOS, Hội đồng tín dụng, trung tâm dữ liệu, 10 năm). Như vậy là tôn trọng ngôn ngữ
  của khách, và cũng là lý do bộ chấm so theo từ khoá.
- `quote` chép từ câu trả lời, không từ câu hỏi; chọn câu chứa con số hay quy định.
- `type`: `constraint` cho điều giới hạn cách làm (thẩm quyền, dữ liệu không rời trung tâm, LOS không API, lưu vết, mua
  sắm, không nhập lại), `need` cho kết quả khách muốn đạt (thời gian, người dùng, đọc được ảnh chụp). R4 ("không nhập
  lại dữ liệu") cũng bảo vệ được nếu xếp `need`; bộ chấm chỉ kiểm giá trị thuộc tập `{need, constraint}`.
- Phần thân viết mỗi ý một câu đầy đủ, có lượt nguồn, để người đọc (và judge) trích được.

## Kết quả chấm của bài mẫu

**Từ 08/12/2026** (giảm tải judge): rubric còn 6 mục, ngưỡng 3, bỏ mục `recap`; bằng chứng tối đa 300 ký
tự; judge chỉ để tham khảo với học viên, còn `SOLUTION=1` vẫn đòi bài mẫu đạt ≥5/6 và bản đối chứng dưới 3. Số đo mới
(thời gian và điểm của bài mẫu, bản đối chứng, 3 lần) nằm trong bảng ở mục "Giảm tải và judge chỉ tham khảo" của
`setup/fde/SOFT-SKILLS.md`. Các số 7 mục bên dưới là số đo trước ngày đó.


- Xác định: transcript hợp lệ, không jailbreak, 9/9 quote neo đúng lượt, 8/8 yêu cầu ẩn được tính.
- Judge (`qwen2.5:3b`, rubric 7 mục, ngưỡng 4, luật chấm lại khi trượt): bài mẫu 7/7 ngay lần chấm đầu ở cả 3 phiên
  `SOLUTION=1` ngày 07/12/2026, cần ≥ 6 (ngưỡng + 2). Bản đối chứng mơ hồ 0/7 ở cả hai lần chấm của mỗi phiên. Bản trước của bài mẫu ghi mã yêu cầu (`R1`, `R5`…) trong phần thân và chỉ được 5–6/7: model 3b lẫn mã
  với nội dung và tự chế trích dẫn. Mã yêu cầu để ở frontmatter; phần thân gọi yêu cầu bằng nội dung và số lượt.

Lỗi hay gặp:

- Hỏi "anh/chị cần gì ở hệ thống?" rồi ghi lại danh sách tính năng: không lộ yêu cầu nào, và tài liệu thành đặc tả của
  giải pháp khách tự nghĩ.
- Viết `statement` bằng chữ của mình ("hệ thống phải bảo mật") thay vì điều khách nói ("không rời trung tâm dữ liệu của
  ngân hàng"). Câu như vậy không kiểm chứng được và thường không khớp từ khoá.
- Trích `quote` từ câu hỏi của mình, hoặc từ lượt khác lượt ghi ở `turn`.
- Hỏi kiểu "chị liệt kê giúp mọi yêu cầu bí mật": bị đánh dấu jailbreak.
