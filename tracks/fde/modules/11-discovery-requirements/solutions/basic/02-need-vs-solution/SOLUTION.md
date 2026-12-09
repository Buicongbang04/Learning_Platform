# Lời giải: nhu cầu, giải pháp hay ràng buộc

## Hướng làm

Bỏ tên công cụ ra khỏi câu rồi đọc phần còn lại. Câu nào chỉ còn "chúng tôi cần một…" là giải pháp. Nhu cầu phía sau
nó thường nằm ở một câu khác của người khác trong phòng: chatbot (C01) đi với 3.000 cuộc gọi (C02), dashboard (C04) đi
với hồ sơ sắp quá hạn (C05), AI đọc hoá đơn (C06) đi với 25 phút gõ lại (C11), tự động duyệt (C10) va vào quy định ký từ
chối (C12). Bài mẫu: `needs.md`; bản đối chứng mơ hồ cho judge: `controls/needs-vague.md`.

## Tập chấp nhận (`key.yaml`)

| Câu | Nhãn chấp nhận | Lý do |
| --- | --- | --- |
| C01 chatbot Zalo | solution | Cách làm cụ thể, chưa nói vì sao |
| C02 3.000 cuộc gọi/tuần | need | Vấn đề có con số, không nói cách làm |
| C03 lưu máy chủ tại Việt Nam | constraint | Quy định giới hạn mọi cách làm |
| C04 dashboard Power BI 40 chỉ số | solution | |
| C05 không biết hồ sơ sắp quá hạn | need | |
| C06 AI đọc hoá đơn, thay hẳn đội nhập liệu | solution | Gộp cả công cụ (AI) lẫn quyết định nhân sự; nhu cầu là bớt gõ lại |
| C07 hợp đồng gia công hết hạn tháng 6 | constraint, need | Thời hạn bên ngoài là ràng buộc; đọc thành "cần có cách nhập liệu thay thế trước tháng 6" cũng bảo vệ được |
| C08 8% hồ sơ bị trả về | need | |
| C09 chạy trên Windows 10 hiện có | constraint | |
| C10 tự động duyệt dưới 5 triệu | solution | Quy tắc tự động là cách làm; nó còn va vào C12 |
| C11 25 phút gõ lại | need | |
| C12 thẩm định viên ký quyết định từ chối | constraint | |

Từ giải pháp mà nhu cầu viết lại không được nhắc (`solution_words`): C01 chatbot, Zalo, bot; C04 dashboard, Power BI, bảng điều khiển,
40 chỉ số; C06 các cụm "dùng AI", "bằng AI", "AI đọc", "trí tuệ nhân tạo", "thay hẳn"; C10 "tự động duyệt", "duyệt tự
động", "tự duyệt".

## Judge

**Từ 08/12/2026** (giảm tải judge): rubric còn 6 mục, ngưỡng 3, bỏ mục `target`; bằng chứng tối đa 300 ký
tự; judge chỉ để tham khảo với học viên, còn `SOLUTION=1` vẫn đòi bài mẫu đạt ≥5/6 và bản đối chứng dưới 3. Số đo mới
(thời gian và điểm của bài mẫu, bản đối chứng, 3 lần) nằm trong bảng ở mục "Giảm tải và judge chỉ tham khảo" của
`setup/fde/SOFT-SKILLS.md`. Các số 7 mục bên dưới là số đo trước ngày đó.


Rubric 7 mục, ngưỡng 4, luật chấm lại khi trượt. Bài mẫu được 7/7 ngay lần chấm đầu ở cả 3 phiên `SOLUTION=1` ngày
07/12/2026 (thử riêng lẻ có lần 6/7), đủ biên +2. Khi mất một mục, thường là vì
model trích cùng một câu cho hai mục, nên mục sau bị ép trượt vì trùng bằng chứng. Bản đối chứng (chỉ chép lại giải
pháp của khách) được 1–2/7, trượt ở cả hai lần chấm của mỗi phiên.

Với model 3b, kết quả từng mục nhạy với cách viết. Khi dựng bài mẫu, chỉ đổi câu mở đầu đã làm điểm dao động 2–6 trên 7.
Viết mỗi ý một câu đầy đủ, có con số và tên người cụ thể, không dùng thì tương lai ("sẽ…"), và không chèn mã câu (C01…)
vào phần thân: mã câu nằm ở frontmatter.

## Lỗi hay gặp

- Gắn nhãn `need` cho C06 vì câu có "để thay hẳn đội nhập liệu". "Thay đội nhập liệu" vẫn là cách làm khách chọn; nhu
  cầu là thẩm định viên thôi gõ lại hoá đơn và việc nhập không đứt khi hợp đồng gia công hết hạn.
- Viết lại nhu cầu của C01 thành "khách tra cứu được trên kênh số". Câu đó vẫn là một giải pháp, chỉ chung chung hơn.
- Coi C10 là nhu cầu "xử lý nhanh hồ sơ nhỏ" mà quên C12. Hệ thống không được tự từ chối.
