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

Rubric 7 mục, ngưỡng 4. Bản cuối của bài mẫu được 6/7 ngay lần chấm đầu (cần 6) ở cả 3 phiên `SOLUTION=1` ngày
08/12/2026 (máy bận, 74–103 s mỗi lần chấm); bản đối chứng 1/7 ở cả hai lần chấm của mỗi phiên. Mục hay trượt của bài
mẫu là `design`: model trả mục đầu tiên rỗng.

Khi dựng bài mẫu:

- Đoạn mùa vụ mở đầu bằng "Vì sao dashboard ra cao hơn:" được 6/7: judge lấy đoạn "biết mình đang trong đợt đo" cho mục
  `season`, rồi ép trượt mục `threat` vì trùng bằng chứng. Đổi nhãn thành "Phần chênh do mùa vụ:" thì 7/7.
- Bản đó được 7/7 ở năm lần chấm liên tiếp, rồi rơi xuống 3/7 (đều đặn) sau khi Ollama nạp lại model trong lúc máy bận
  (lời gọi từ ~30 s lên ~80 s). Bỏ dòng "Gửi chị…" hay viết gọn từng đoạn đều không cứu được (3–5/7). Đổi nhãn từng đoạn
  cho nói đúng nội dung ("Sau khi trừ văn phòng đối chứng:", "Một nguồn sai lệch khác:") thì 6/7 ở mọi lần đo sau đó.
- Nhãn "Nguyên nhân khác có thể làm sai con số:" và "Các tuần trước khi có trợ lý: Tuần 1–3" bị ép trượt vì chung 6 từ
  liền nhau với tiêu chí; bản cuối giữ nhãn thứ hai nhưng judge trích phần sau nhãn.

## Lỗi hay gặp

- Báo con số dashboard (−28,3 phút, 29,8%) làm kết quả: tính cả phần nhanh lên do mùa vụ cho trợ lý.
- Tính DiD theo phần trăm của từng văn phòng rồi trừ nhau: hai văn phòng có mức nền khác nhau, phần trăm không trừ được
  như phút. Bài định nghĩa `did_pct` trên mức nền của văn phòng dùng trợ lý.
- Coi "Hà Nội vốn chậm hơn TP.HCM 6 phút" là vi phạm giả định. DiD không cần hai nhóm bằng nhau, chỉ cần khoảng chênh
  không đổi khi không có trợ lý.
- Bỏ qua việc Hà Nội biết mình bị đo: hiệu ứng đó đẩy con số lên, và chỉ đo lâu hơn mới tách được.
- Câu báo cáo không có giới hạn: 60 hợp đồng, phần lớn theo mẫu, chưa có tái bảo hiểm.
