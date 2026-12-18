# Lời giải: email báo tin xấu

## Hướng làm

1. Câu đầu: go-live không giữ được 07/12, ngày mới là 14/12/2026. Không mở bằng lời cảm ơn hay "có một số vấn đề".
2. Nguyên nhân: hai lỗi cụ thể, và nói đó là lỗi của sản phẩm bên mình. Không đổ cho Thái Sơn hay quy chế.
3. Ảnh hưởng bằng số: 14 người dùng, thêm 7 ngày (14/12 − 07/12).
4. Ba phương án đều có ngày và tiền. Bài mẫu đề xuất A: chậm hơn B 5 ngày nhưng rẻ hơn 33 triệu và giữ đơn vị kiểm thử bệnh
   viện đã quen; C rẻ nhất nhưng lùi hơn một tháng. B hay C cũng đạt nếu frontmatter khớp và email bảo vệ được lựa chọn.
5. Một quyết định, một người, một hạn có thật: bà Hạnh chốt ngày go-live và duyệt chi dưới 500 triệu; hạn 25/11 là lúc
   Thái Sơn hết giữ lịch.
6. Kết bằng việc đã bắt đầu làm, có ngày.

Bài mẫu: `email.md`; bản đối chứng mơ hồ cho judge: `controls/email-vague.md`.

## Tập chấp nhận (`key.yaml`)

`owners: ["Trần Thị Hạnh"]`: bà chốt ngày go-live và duyệt khoản chi dưới 500 triệu theo uỷ quyền. Chị Lan quyết việc
kiểm lại có đạt hay không, không quyết ngày go-live hay khoản chi.

## Judge

Rubric 6 mục, ngưỡng 3. Đo ngày 18/12/2026 trên máy builder (Ollama `qwen2.5:3b`, GPU): bài mẫu 6/6 ngay lần chấm đầu
(khoảng 20 s); bản đối chứng 0/6 ở cả hai lần chấm (khoảng 5 s).

## Lỗi hay gặp

- Đoạn đầu cảm ơn, đoạn hai "phát sinh vấn đề kỹ thuật", ngày mới nằm ở đoạn bốn.
- "Do đơn vị kiểm thử phát hiện muộn": lỗi nằm trong sản phẩm, không phải trong việc kiểm thử.
- Chỉ đưa một phương án: người nhận không còn gì để quyết, chỉ còn chấp nhận.
- Hạn "sớm nhất có thể": người nhận không biết 25/11 là ngày mất lịch kiểm lại.
- `delay_days: 5` (đếm ngày làm việc) trong khi README quy định ngày lịch.
