---
customer: Ban Pháp chế, Tổng công ty Bảo hiểm Sao Mai (hư cấu)
source: tests/fixtures/impact-log.csv
treated: ha-noi
control: tp-hcm
start_week: 7
n: {treated_before: 30, treated_after: 30, control_before: 30, control_after: 30}
means: {treated_before: 94.93, treated_after: 66.67, control_before: 88.53, control_after: 78.37}
naive_change: -28.27
control_change: -10.17
did: -18.10
did_pct: -19.07
pre_gap: {early: 6.53, late: 6.27}
naive_overstates: true
---

# Trợ lý rà soát hợp đồng giúp nhanh hơn bao nhiêu?

Gửi chị Đỗ Thu Trang, Trưởng Ban Pháp chế.

Nhóm dùng trợ lý và nhóm so sánh: Văn phòng Hà Nội dùng trợ lý từ tuần 7 (thứ Hai 02/11/2026). Văn phòng TP.HCM chưa dùng và làm nhóm so
sánh. Mỗi văn phòng có 30 hợp đồng trong tuần 1–6 và 30 hợp đồng trong tuần 7–12.

So trước với sau ở Hà Nội (con số trên dashboard): Hà Nội đi từ 94,9 phút xuống 66,7 phút mỗi hợp đồng, tức bớt 28,3 phút (29,8%).

Sau khi trừ văn phòng đối chứng: TP.HCM không có trợ lý mà vẫn bớt 10,2 phút (88,5 xuống 78,4). Trừ phần đó, trợ lý giúp Hà Nội bớt 18,1
phút mỗi hợp đồng, khoảng 19,1% so với mức 94,9 phút ban đầu.

Vì sao so trước với sau ra lớn hơn: Tháng 11 và 12 có nhiều hợp đồng đại lý gia hạn theo mẫu, ngắn hơn hợp đồng mới, và cả Hà Nội lẫn
TP.HCM đều nhận loại này. Dashboard đang tính cả khoảng 10 phút đó cho trợ lý.

Các tuần trước khi có trợ lý: Tuần 1–3, Hà Nội chậm hơn TP.HCM 6,5 phút; tuần 4–6, chậm hơn 6,3 phút. Khoảng
chênh gần như đứng yên, nên so với TP.HCM là có cơ sở, dù mỗi tuần chỉ có 5 hợp đồng mỗi bên.

Một nguồn sai lệch khác: Hà Nội biết mình đang trong đợt đo, TP.HCM thì không, nên Hà Nội có thể làm nhanh hơn thường lệ. Cách
kiểm: đo tiếp cả hai văn phòng 6 tuần sau đợt đo; nếu mức giảm vẫn quanh 18 phút thì yếu tố này nhỏ. Đếm thêm số hợp
đồng bị trả lại để sửa ở hai nơi, để chắc rằng nhanh hơn không đổi bằng sót điều khoản.

Câu dùng trong báo cáo quý: "Trong 6 tuần đầu, trợ lý giúp văn phòng Hà Nội rà mỗi hợp đồng nhanh hơn khoảng 18 phút
(khoảng 19%), sau khi đã trừ phần nhanh lên do mùa vụ." Giới hạn: con số dựa trên 60 hợp đồng của Hà Nội, phần lớn là
hợp đồng gia hạn theo mẫu, nên chưa áp được cho hợp đồng tái bảo hiểm. Con số 29,8% trên dashboard không nên đưa vào báo
cáo.
