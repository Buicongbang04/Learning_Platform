# Lời giải: workflow to-be cho Phòng Vật tư

## Hướng làm

1. Lập bảng thay đổi trước. Mỗi dòng bắt đầu từ một câu khách nói, ví dụ "lỡ một tuần là chờ thêm bảy ngày" (L17), rồi
   mới tới cách làm mới.
2. Đi lại các chữ ký và bàn giao của as-is. Chữ ký người nhận khi xuất kho và Hội đồng kiểm nhập là quy chế, nên giữ
   nguyên. Chữ ký của Phó Giám đốc vẫn cần, chỉ đổi lịch và hình thức (ký số hai lần mỗi tuần). Đổi lịch ký của lãnh
   đạo là thay đổi tổ chức, không phải thay đổi phần mềm, nên được ghi là rủi ro kèm việc làm cụ thể.
3. Vẽ sơ đồ với mỗi actor là một `subgraph` (swimlane), nhánh "đủ / thiếu hàng" là nút quyết định. Trạng thái cho khoa là
   một nút riêng nối từ các điểm phiếu đổi trạng thái. Đây là thay đổi trả lời nỗi đau lớn nhất (L20, L22, L24).
4. Phần giải thích viết mỗi ý một câu: vấn đề kèm con số, người phụ trách, điểm chờ trước và sau, bước giữ nguyên và lý
   do, rủi ro và việc làm, chỉ số và giá trị hiện tại.

Bài mẫu: `workflow-tobe.md`. Bản đối chứng cho judge, cùng frontmatter và sơ đồ nhưng phần giải thích mơ hồ:
`controls/workflow-tobe-vague.md`.

## Chấm bài mẫu

**Từ 08/12/2026** (giảm tải judge): rubric còn 6 mục, ngưỡng 3, bỏ mục `system_split`; bằng chứng tối đa 300 ký
tự; judge chỉ để tham khảo với học viên, còn `SOLUTION=1` vẫn đòi bài mẫu đạt ≥5/6 và bản đối chứng dưới 3. Số đo mới
(thời gian và điểm của bài mẫu, bản đối chứng, 3 lần) nằm trong bảng ở mục "Giảm tải và judge chỉ tham khảo" của
`setup/fde/SOFT-SKILLS.md`. Các số 7 mục bên dưới là số đo trước ngày đó.


- Parser: 13 nút, 1 nút quyết định (`V2`), 6 subgraph trùng 6 `actors[].id`, không nút mồ côi.
- 5 thay đổi, neo vào L04, L08, L20, L15, L17.
- Judge (`qwen2.5:3b`, rubric 7 mục, ngưỡng 4, luật chấm lại khi trượt): bài mẫu 7/7 ngay lần chấm đầu ở cả 3 phiên
  `SOLUTION=1` ngày 07/12/2026; bản đối chứng 0/7 ở cả hai lần chấm của mỗi phiên.

`fdesoft.judge` bỏ mọi khối mã rào, kể cả mermaid, trước khi chấm, nên judge chỉ thấy phần giải thích. Lúc dựng bài, đưa cả sơ đồ cho model 3b làm điểm bài mẫu rơi từ
7 xuống 3: model lẫn mã nút với nội dung.

## Lỗi hay gặp

- To-be "tự động hoá mọi thứ" bỏ luôn chữ ký Phó Giám đốc hay Hội đồng kiểm nhập: trái quy chế (L26, L33), khách sẽ
  bác ngay ở buổi đầu.
- Thêm một hệ thống mới mà không ai phụ trách. Cổng dự trù cần người xử lý phiếu quá hạn mỗi ngày.
- Thay đổi không neo vào lời khách. Ví dụ "dùng AI dự báo nhu cầu vật tư": không ai trong transcript nói thiếu dự báo.
- Nút trạng thái hay thông báo vẽ ra nhưng không nối với gì: nút mồ côi, và thường là dấu hiệu chưa nghĩ ai gửi, khi nào.
