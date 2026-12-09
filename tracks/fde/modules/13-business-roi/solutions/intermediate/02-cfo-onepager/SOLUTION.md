# Lời giải: tờ trình một trang cho CFO

## Hướng làm

1. `inputs`: tám khoá lấy thẳng từ `facts.yaml`. Giờ tiết kiệm theo ước lượng giữa: 4.800 × 19 / 60 = **1.520 giờ**; lỗi
   tránh được **10**. Bài cũng đạt nếu chọn số thận trọng hơn trong khoảng đo, miễn `outputs` tính đúng trên số đã chọn.
2. `outputs` (công thức bài basic 01): lợi ích 1.520 × 350.000 + 10 × 15 triệu = **682 triệu**; chi phí năm 620/5 + 96 +
   180 = **400 triệu**; dòng tiền ròng 682 − 276 = 406 triệu; hoàn vốn 12 × 620 / 406 ≈ **18,3 tháng**; NPV 3 năm ở 12%:
   406 × 2,40183 − 620 ≈ **355,1 triệu**.
3. `downside`: 4.800 × 12 / 60 = 960 giờ, 6 lỗi: lợi ích 426 triệu, dòng tiền 150 triệu, hoàn vốn **49,6 tháng**, NPV
   **−259,7 triệu**. Trường hợp xấu làm NPV đổi dấu, nên tờ trình phải nói ra.
4. Điểm hoà vốn (gợi ý 2): NPV = 0 khi dòng tiền = 620 / 2,40183 ≈ 258,1 triệu, tức khoảng **13,7 phút** mỗi hợp đồng với
   10 lỗi tránh được (15,9 phút nếu chỉ 6 lỗi). Tờ trình nói "khoảng 14 phút".
5. `decision`: khoản 620 triệu ≥ 500 triệu nên ông Lê Minh Quân duyệt; hạn là buổi họp ngân sách 29/12/2026. Lỡ hạn thì
   sang quý 2/2027, trong khi máy mượn phải trả 15/01/2027.

6. Phần thân nêu đủ bốn con số bắt buộc theo cách viết README: "620 triệu", "355 triệu", "18,3 tháng", "29/12/2026".
   Bản đối chứng mơ hồ thiếu cả bốn, nên trượt `test_body_states_key_numbers` mà không cần judge.

Bài mẫu: `cfo-onepager.md`; bản đối chứng mơ hồ cho judge: `controls/cfo-onepager-vague.md`.

## Tập chấp nhận (`key.yaml`)

`owners: ["Lê Minh Quân"]`: quy định ghi khoản đầu tư từ 500 triệu trở lên do Giám đốc Tài chính duyệt. Giám đốc CNTT
và Trưởng Ban Pháp chế không duyệt được khoản này.

## Judge

**Từ 08/12/2026** (giảm tải judge): rubric còn 6 mục, ngưỡng 3, bỏ mục `running_cost`; bằng chứng tối đa 300 ký
tự; judge chỉ để tham khảo với học viên, còn `SOLUTION=1` vẫn đòi bài mẫu đạt ≥5/6 và bản đối chứng dưới 3. Số đo mới
(thời gian và điểm của bài mẫu, bản đối chứng, 3 lần) nằm trong bảng ở mục "Giảm tải và judge chỉ tham khảo" của
`setup/fde/SOFT-SKILLS.md`. Các số 7 mục bên dưới là số đo trước ngày đó.


Rubric 7 mục, ngưỡng 4. Bài mẫu được 7/7 ngay lần chấm đầu (cần 6) ở cả 3 phiên `SOLUTION=1` ngày 08/12/2026 (máy bận,
80–96 s mỗi lần chấm); bản đối chứng 3/7 ở cả hai lần chấm của mỗi phiên (2/7 khi máy rảnh).

Khi dựng bài mẫu:

- Bản rubric đầu ("Nêu lợi ích mỗi năm và cách tính…", "Kể các khoản chi hằng năm…, kèm số tiền") cho bản đối chứng
  không có con số nào đạt 5/7: model nhận câu "có một số chi phí vận hành và hỗ trợ ở mức chấp nhận được" cho mục chi
  phí. Bản hiện tại đòi rõ chi tiết phải có (số tiền, số tháng, phần trăm, tên người, ngày): đối chứng còn 2/7, bài mẫu
  giữ 7/7.
- Đoạn cuối gộp người duyệt và hậu quả trong một đoạn dài làm model lặp mãi mục cuối (lời gọi quá 110 s); thêm dòng ký
  tên thì model trả một mục rỗng đầu danh sách và bỏ sót mục `decision` (6/7). Tách thành hai đoạn có nhãn thì 7/7.
- Model chép nguyên đoạn làm evidence (~900 token trả lời). Khi máy bận, bản có đoạn 3–4 dòng mất 95–110 s mỗi lần chấm
  và quá thời gian ở 3/3 phiên. Bản hiện tại rút mỗi đoạn còn 1–2 câu, viết phép tính bằng chữ (bản dùng `×` bị ép trượt
  mục `benefit` vì model chép thành `x`; từ 08/12/2026 bộ so evidence coi `×`, `*` và `x` giữa hai số là một).

## Lỗi hay gặp

- Trừ khấu hao trong dòng tiền khi tính NPV, hoặc ghi `discount_rate: 12`: bộ chấm báo lệch hay báo `inputs` sai.
- Chỉ báo trường hợp giữa. CFO hỏi "nếu thấp hơn thì sao" ngay câu đầu tiên, và trường hợp xấu ở đây cho NPV âm.
- Chọn cận trên (26 phút) cho trường hợp chính mà không nói: số đẹp nhưng người duyệt sẽ tự tìm ra.
- Viết "đề nghị phê duyệt sớm" thay vì nêu buổi họp 29/12 và việc máy mượn phải trả 15/01.
- Ghi `amount` là tổng 3 năm hay gồm chi phí chạy: khoản xin duyệt là tiền đầu tư phần cứng.
