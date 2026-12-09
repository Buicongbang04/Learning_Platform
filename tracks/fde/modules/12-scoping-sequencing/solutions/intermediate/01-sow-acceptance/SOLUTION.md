# Lời giải: SOW phần kỹ thuật và tiêu chí nghiệm thu

## Hướng làm

1. Đọc mục "Điều khách đã nói" của brief và gạch dưới mọi con số. Có năm cam kết: trích dẫn đúng 9/10, từ chối đúng 8/10
   câu không có căn cứ, 95% câu trả lời trong 20 giây, sống 99% số lần kiểm tra, khôi phục trong 60 phút.
2. Với mỗi cam kết, chọn tín hiệu quillo đo được nó và cách đo:

   | Cam kết | `signal` | `method` | Ngưỡng |
   | --- | --- | --- | --- |
   | Trích dẫn đúng | `citation_precision` | `eval` | `>=` 0.9 |
   | Từ chối đúng | `correct_refusal_rate` | `eval` | `>=` 0.8 |
   | Thời gian trả lời | `quillo_ask_seconds` (P95 từ histogram) | `scrape` | `<=` 20 |
   | Hệ thống sống | `/healthz` | `probe` | `>=` 0.99 |
   | Khôi phục | `ops/restore.sh` | `drill` | `<=` 60 phút |

3. Thêm tiêu chí mình cần dù khách chưa nói (bài mẫu thêm `quillo_model_up` ≥ 0.99, vì `/healthz` có thể trả 200 trong
   lúc model llama.cpp đang nạp lại), và ghi rõ nó đến từ phía FDE để khách xác nhận.
4. Phần thân trả lời những câu mà tiêu chí một dòng không trả lời được: đo trên dữ liệu nào, mấy lần, lấy lần nào; trượt
   thì sao; ai ký và trong bao lâu.

Bài mẫu: `sow.md`; bản đối chứng mơ hồ cho judge: `controls/sow-vague.md` (cùng frontmatter, phần thân chung chung).

## Tập chấp nhận (`key.yaml`)

Mỗi cam kết có một tín hiệu chấp nhận, trừ câu "sống ít nhất 99% số lần kiểm tra" của anh Long nhận cả `/healthz` lẫn
`quillo_model_up`. `/healthz` là lựa chọn tốt hơn: anh Long nói về hệ thống, và `/healthz` kiểm cả database lẫn model,
nhưng đo "model sẵn sàng" mỗi lần scrape cũng là cách đọc bảo vệ được của câu đó.
Ngưỡng chặt hơn lời khách vẫn đạt; lỏng hơn (vd. `citation_precision >= 0.85`) thì trượt.

## Judge

**Từ 08/12/2026** (giảm tải judge): rubric còn 6 mục, ngưỡng 3, bỏ mục `data_location`; bằng chứng tối đa 300 ký
tự; judge chỉ để tham khảo với học viên, còn `SOLUTION=1` vẫn đòi bài mẫu đạt ≥5/6 và bản đối chứng dưới 3. Số đo mới
(thời gian và điểm của bài mẫu, bản đối chứng, 3 lần) nằm trong bảng ở mục "Giảm tải và judge chỉ tham khảo" của
`setup/fde/SOFT-SKILLS.md`. Các số 7 mục bên dưới là số đo trước ngày đó.


Rubric 7 mục, ngưỡng 4. Bài mẫu được 7/7 ngay lần chấm đầu (cần 6) ở cả 3 phiên `SOLUTION=1` ngày 07/12/2026 (bản
sau review); bản đối chứng 0/7 ở cả hai lần chấm của mỗi phiên.

Khi dựng bài mẫu:

- Câu "Cấu hình máy chủ: … 16 vCPU, 64 GB RAM … không có GPU" bị ép trượt vì hơn nửa số từ trùng tiêu chí
  `environment`. Câu hiện tại ("Hạ tầng: … máy thiếu GPU nên model chạy trên CPU") nói cùng nội dung bằng từ khác.
- Phần "Cách đo" ban đầu có bốn đoạn; judge trích cả bốn, nên bị ép trượt vì quá 2 đoạn. Gộp ba chỉ số còn lại vào một
  đoạn. Đưa chúng vào bảng thì judge trích nguyên bảng và bỏ sót mục khác.
- Câu ký nghiệm thu viết lại để không chép "biên bản nghiệm thu … số ngày làm việc … sau khi" của tiêu chí.

## Lỗi hay gặp

- "Độ chính xác ≥ 90%" không nói chính xác theo nghĩa nào. Trích dẫn đúng (`citation_precision`) và tìm ra đúng điều
  khoản (`clause_recall`) là hai chỉ số khác nhau, và khách đã nói về cái thứ nhất.
- Đo thời gian trả lời bằng một lần bấm giờ trong buổi demo. Ngưỡng 95% câu trong 20 giây chỉ đo được trên histogram
  trong nhiều ngày dùng thật.
- Không ghi bộ câu hỏi do ai viết, hạn khi nào. Bộ câu hỏi trễ là nghiệm thu trễ, và SOW phải nói điều đó trước.
- Không có đường "khi không đạt": chỉ số trượt 0,01 ở buổi nghiệm thu thành một cuộc tranh cãi thay vì 5 ngày sửa và đo
  lại.
