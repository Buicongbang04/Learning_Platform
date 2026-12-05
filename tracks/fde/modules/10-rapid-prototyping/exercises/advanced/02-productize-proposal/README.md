---
title: "Đề xuất productize: giữ ở extension, đưa vào sản phẩm, hay bỏ"
level: advanced
services: []
files:
  - path: starter/productize-proposal.md
    note: Khung đề xuất gửi đội sản phẩm; bạn viết vào đây
run: []
---

## Mục tiêu

Ba tháng sau buổi demo, công ty luật dùng bảng rà soát mỗi ngày. Bệnh viện (module 08–09) muốn "cái bảng giống bên luật"
cho hợp đồng vật tư, và một khách thứ ba đang hỏi. Hiện có: extension `riskreview` mang theo một thư viện bên thứ ba; `lawext` với feature
flag theo khách; `legal_ask` chép lại truy hồi của quillo; và một bản `lawext` đã bị chép thành `hospext` cho bệnh viện
"cho nhanh", lệch nhau ở 14 chỗ. Mỗi lần quillo ra bản mới, bạn mất hai ngày kiểm lại các extension ở từng khách.

Câu hỏi FDE phải trả lời cho đội sản phẩm và quản lý: **cái gì nên thành tính năng sản phẩm, cái gì giữ ở extension của
khách, cái gì nên bỏ**, chi phí của từng lựa chọn, và ai làm. Đây là quyết định throwaway vs productize, và nó cần con số,
không cần nhiệt tình.

## Đề bài

Viết `starter/productize-proposal.md` (tiếng Việt, ~700–1300 từ chưa tính bảng) gửi trưởng nhóm sản phẩm quillo, gồm:

1. **Kho hiện trạng**: bảng từng thành phần tuỳ biến (4 thành phần trên, có thể tách nhỏ hơn): khách nào dùng, mức sử
   dụng bạn biết hoặc cách đo, phần nào chung, phần nào chỉ của một khách.
2. **Chi phí duy trì** của hiện trạng trong 12 tháng, có giả định ghi rõ: kiểm lại mỗi lần nâng cấp quillo (nhịp phát
   hành), vá bảo mật thư viện bên thứ ba đi kèm extension, đồng bộ bản chép `hospext`, hỗ trợ sự cố. Đơn vị là ngày
   công; nêu vì sao chép (fork) tốn hơn extension.
3. **Đề xuất cho từng thành phần**: giữ ở extension / đưa vào sản phẩm (dạng gì: tính năng, điểm mở rộng, cấu hình) /
   bỏ, kèm lý do theo tiêu chí bạn đặt ra (bao nhiêu khách cần, có phần riêng của domain không, rủi ro bảo mật, chi phí
   một lần so với chi phí lặp lại).
4. **Phạm vi phần đưa vào sản phẩm**: API hay cấu hình cụ thể (tên, hành vi chính), cái gì **không** làm, tương thích
   ngược, cách chuyển khách hiện tại sang mà không gián đoạn.
5. **Kế hoạch và người**: ai làm phần nào (FDE, đội sản phẩm, khách), thứ tự, điểm quyết định, tiêu chí để biết đề xuất
   đúng hay sai sau 3 tháng.
6. **Rủi ro và phương án thay thế** đã cân nhắc và vì sao không chọn.

Không có test tự động; tự chấm theo rubric. Bài mẫu và giải thích ở `solutions/`.

## Tiêu chí đạt

Rubric 20 điểm, đạt khi ≥ 15 và không có lỗi loại trừ:

| Tiêu chí | Điểm |
| --- | --- |
| Kho hiện trạng đủ, tách phần chung và phần riêng của khách, có cách đo mức sử dụng | 3 |
| Chi phí 12 tháng có giả định ghi rõ, tính được lại, phân biệt chi phí một lần và lặp lại; giải thích chi phí của fork | 4 |
| Quyết định từng thành phần nhất quán với tiêu chí đã nêu, có ít nhất một thứ "bỏ" hoặc "giữ ở khách" có lý do | 4 |
| Phạm vi sản phẩm cụ thể (API/cấu hình), có phần không làm, tương thích ngược và đường chuyển đổi | 4 |
| Kế hoạch có người, thứ tự, tiêu chí kiểm sau 3 tháng | 3 |
| Rủi ro và phương án thay thế được cân nhắc thật | 2 |

Lỗi loại trừ: đề xuất đưa mọi thứ vào sản phẩm (hoặc giữ mọi thứ ở khách) không phân biệt; đưa logic riêng của nghề
luật (luật rủi ro, prompt pháp chế) vào lõi sản phẩm cho mọi khách; con số chi phí không có giả định.

## Gợi ý

### Gợi ý 1

Phân biệt **điểm mở rộng** (sản phẩm cho phép làm X) với **tính năng** (sản phẩm làm X). Thứ chung giữa ba khách thường
là điểm mở rộng; thứ riêng của mỗi khách là nội dung cắm vào đó.

### Gợi ý 2

Hỏi đội sản phẩm muốn duy trì cái gì trong ba năm, không phải cái gì làm được trong ba tuần.
