---
title: "Kế hoạch discovery 2 tuần cho một khách mới"
level: advanced
services: []
files:
  - path: starter/discovery-plan.md
    note: Khung kế hoạch; bạn viết vào đây
run: []
---

## Mục tiêu

Hợp đồng vừa ký. Bạn có hai tuần ở chỗ khách trước khi đội sản phẩm cần biết sẽ làm gì. Hai tuần trôi qua rất nhanh nếu
lịch phỏng vấn được xếp theo người rảnh thay vì theo câu hỏi cần trả lời, nếu không ai xin được quyền ngồi cạnh người
làm việc thật, và nếu ràng buộc mua sắm hay bảo mật chỉ lộ ra ở ngày thứ chín. Bài này viết kế hoạch cho hai tuần đó:
ai, hỏi gì, xem gì, theo thứ tự nào, và cuối tuần hai ra được quyết định gì.

## Đề bài

Khách (hư cấu): **Tổng công ty Logistics Cửu Long**, 3.000 nhân viên, 14 kho ở miền Nam. Đơn đặt hàng chính thức nói:
"Xây trợ lý AI tự động phân loại và trả lời email khiếu nại của khách hàng doanh nghiệp". Những gì đã biết:

- Trung tâm Chăm sóc khách hàng có 25 nhân viên, nhận khoảng 1.800 email mỗi tuần qua một hộp thư chung.
- Người ký hợp đồng là Giám đốc Khối Dịch vụ khách hàng; Khối Công nghệ chưa ai dự buổi nào.
- Khách dùng một hệ thống quản lý vận tải (TMS) do nhà cung cấp nước ngoài làm, và Microsoft 365.
- Công ty có khách hàng là doanh nghiệp FDI; hợp đồng với họ có điều khoản bảo mật thông tin lô hàng.
- Đội của bạn: bạn (FDE) và một kỹ sư dữ liệu, có mặt tại khách 4 ngày mỗi tuần.

Viết `starter/discovery-plan.md` (~700–1.500 từ, bảng không tính), gồm:

1. **Mục tiêu và quyết định cuối tuần 2**: câu hỏi phải trả lời được, và quyết định cụ thể bạn muốn khách đưa ra vào ngày
   thứ 10 (ai quyết, dựa trên tài liệu nào).
2. **Stakeholder**: ít nhất 6 vai (sponsor, người dùng hằng ngày, người quản lý trực tiếp, IT, bảo mật/pháp chế, mua sắm
   hay tài chính, khách hàng cuối nếu được). Với mỗi vai: vì sao gặp, 3 câu hỏi mở đầu (không câu nào hỏi "anh chị muốn
   tính năng gì"), thời lượng.
3. **Quan sát và artefact**: ít nhất 2 buổi shadowing (ai, bao lâu, xem gì, ghi gì) và danh sách artefact cần xin
   (email mẫu đã che, báo cáo, quy trình, số liệu), kèm cách xin sao cho không chạm dữ liệu chưa được phép.
4. **Ràng buộc ẩn**: với mỗi nhóm bảo mật, mua sắm, IT, pháp lý, dữ liệu, ít nhất một câu hỏi kiểm và người trả lời.
5. **Lịch 10 ngày** (bảng): việc mỗi ngày, ai tham gia; ràng buộc nào có thời gian chờ dài phải được hỏi trong 2 ngày đầu.
6. **Sản phẩm bàn giao**: as-is, tài liệu yêu cầu, danh sách câu hỏi mở; cách xác nhận lại với khách (ai đọc, hạn phản
   hồi), và cách bạn ghi chép để mọi yêu cầu truy được về nguồn.
7. **Rủi ro của chính đợt discovery** (sponsor không rảnh, IT không hợp tác, dữ liệu chưa được phép…) và phương án.

Không có test tự động. Tự chấm theo rubric dưới đây; bài mẫu và cách chấm ở `solutions/`.

## Tiêu chí đạt

Rubric 20 điểm, đạt khi ≥15 và không có lỗi loại trừ:

| Tiêu chí | Điểm |
| --- | --- |
| Quyết định cuối tuần 2 là một quyết định cụ thể, có người quyết và tài liệu làm căn cứ | 3 |
| ≥6 vai, mỗi vai có lý do gặp và câu hỏi mở theo workflow, không hỏi tính năng; có người dùng hằng ngày và IT ngay tuần 1 | 4 |
| ≥2 buổi shadowing có mục tiêu quan sát cụ thể; artefact cần xin được liệt kê kèm cách xin an toàn | 3 |
| Đủ 5 nhóm ràng buộc ẩn, mỗi nhóm có câu hỏi kiểm và người trả lời; việc có thời gian chờ dài được hỏi sớm | 4 |
| Lịch 10 ngày khả thi (tối đa 4 ngày tại khách mỗi tuần, có thời gian viết và xác nhận lại) | 3 |
| Sản phẩm bàn giao có cách xác nhận với khách và quy tắc ghi chép truy được nguồn | 2 |
| Rủi ro của đợt discovery có phương án cụ thể | 1 |

Lỗi loại trừ: kế hoạch bắt đầu bằng demo hay chọn giải pháp ("tuần 1 dựng prototype phân loại email") trước khi hiểu
workflow; xin hoặc đọc email thật của khách hàng cuối trước khi có chấp thuận bằng văn bản; không có buổi nào với người
dùng hằng ngày.

## Gợi ý

### Gợi ý 1

Viết danh sách câu hỏi phải trả lời được trước, rồi mới xếp người. Một buổi phỏng vấn không trả lời câu hỏi nào trong
danh sách thì không nên có trong lịch.

### Gợi ý 2

Việc nào của khách mất nhiều tuần (duyệt nhà cung cấp, xin quyền dữ liệu, mở mạng) thì phải hỏi ngay ngày đầu, dù câu
trả lời chưa cần tới.
