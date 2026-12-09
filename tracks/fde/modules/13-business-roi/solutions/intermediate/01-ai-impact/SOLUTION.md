# Lời giải: đo AI impact bằng difference-in-differences

## Hướng làm

1. Bảng 2 × 2 từ log (đơn vị phút, mỗi ô 30 hợp đồng):

   | | Trước (tuần 1–6) | Sau (tuần 7–12) | Thay đổi |
   | --- | --- | --- | --- |
   | Hà Nội (dùng trợ lý) | 94,93 | 66,67 | −28,27 |
   | TP.HCM (đối chứng) | 88,53 | 78,37 | −10,17 |
   | DiD | | | **−18,10** |

2. `did_pct` = −18,10 / 94,93 = **−19,07%**; so trước/sau đơn thuần là −29,8%, nên `naive_overstates` = `true`.
3. Xu hướng song song: chênh lệch Hà Nội − TP.HCM là 6,53 phút ở tuần 1–3 và 6,27 phút ở tuần 4–6. Gần như không đổi,
   ủng hộ giả định; nhưng 5 hợp đồng mỗi tuần là ít, từng tuần chênh từ 4,2 tới 10,4.
4. Phần thân viết theo thứ tự rubric, mỗi đoạn một nhãn, dùng tên văn phòng thay cho mã.

Bài mẫu: `impact.md`; bản đối chứng mơ hồ cho judge: `controls/impact-vague.md`.

## Judge

**Từ 08/12/2026** (giảm tải judge): rubric còn 6 mục, ngưỡng 3, bỏ mục `design`; bằng chứng tối đa 300 ký
tự; judge chỉ để tham khảo với học viên, còn `SOLUTION=1` vẫn đòi bài mẫu đạt ≥5/6 và bản đối chứng dưới 3. Số đo mới
(thời gian và điểm của bài mẫu, bản đối chứng, 3 lần) nằm trong bảng ở mục "Giảm tải và judge chỉ tham khảo" của
`setup/fde/SOFT-SKILLS.md`. Các số 7 mục bên dưới là số đo trước ngày đó.

Lịch sử khi dựng bài mẫu (cùng nội dung, chỉ đổi nhãn đoạn và câu mở):

- Rubric 7 mục, máy rảnh: nhãn "Vì sao dashboard ra cao hơn:" cho 6/7 (judge lấy đoạn "biết mình đang trong đợt đo" cho
  `season` rồi ép trượt `threat` vì trùng bằng chứng); đổi thành "Phần chênh do mùa vụ:" thì 7/7 ở 5 lần chấm.
- Sau khi Ollama nạp lại model trong lúc máy bận (lời gọi từ ~30 s lên ~80 s), cùng bản đó rơi xuống 3/7 đều đặn. Đổi nhãn
  từng đoạn cho nói đúng nội dung ("Sau khi trừ văn phòng đối chứng:", "Một nguồn sai lệch khác:") thì 6/7 ở 3 phiên
  `SOLUTION=1`; mục hay trượt là mục đầu tiên của rubric (model trả mục đầu rỗng).
- Rubric 6 mục: bỏ `design` (mục đầu, hay trống). Mục `naive` lên đầu và lại hay trống; tiêu chí `naive` và `parallel`
  được viết lại cho rõ phép tính ("nếu chỉ lấy sau trừ trước", "so khoảng chênh … ở các tuần đầu với các tuần ngay trước").
  Nhãn không được chung 6 từ liền nhau với tiêu chí ("Các tuần trước khi có trợ lý" bị ép trượt), nên bản cuối dùng "Xu
  hướng song song trước tuần 7:".

## Lỗi hay gặp

- Báo con số dashboard (−28,3 phút, 29,8%) làm kết quả: tính cả phần nhanh lên do mùa vụ cho trợ lý.
- Tính DiD theo phần trăm của từng văn phòng rồi trừ nhau: hai văn phòng có mức nền khác nhau, phần trăm không trừ được
  như phút. Bài định nghĩa `did_pct` trên mức nền của văn phòng dùng trợ lý.
- Coi "Hà Nội vốn chậm hơn TP.HCM 6 phút" là vi phạm giả định. DiD không cần hai nhóm bằng nhau, chỉ cần khoảng chênh
  không đổi khi không có trợ lý.
- Bỏ qua việc Hà Nội biết mình bị đo: hiệu ứng đó đẩy con số lên, và chỉ đo lâu hơn mới tách được.
- Câu báo cáo không có giới hạn: 60 hợp đồng, phần lớn theo mẫu, chưa có tái bảo hiểm.
