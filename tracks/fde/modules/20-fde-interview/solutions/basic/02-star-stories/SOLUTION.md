# Lời giải: bốn câu chuyện STAR

Bài mẫu: `stories.md` (hư cấu). Bài đối chứng: `controls/stories-vague.md`.

## Hướng làm

Bốn câu, bốn năng lực: `conflict` (từ chối thêm tính năng sát go-live, đổi lại demo sớm), `learning` (đổi cấu hình không
chạy eval, nhận lỗi, đưa eval vào CI), `ambiguity` (khách nói "dự báo", cần "cảnh báo"; chọn luật vì chỉ có 40 lần trễ),
`customer-obsession` (trích lời dược sĩ, ngồi cạnh quầy). Mỗi câu mở bằng thời điểm và loại khách, có một câu "tôi tự làm",
một câu "tôi chọn ... vì ...", và kết thúc bằng số trước và sau.

Đo ngày 21/12/2026, Ollama trên GPU, `qwen2.5:3b`, `fdesoft.judge`, 3 lần mỗi câu: bốn câu mẫu đều **4/4, 4/4, 4/4**; câu
đối chứng đầu tiên 0/4, 0/4, 0/4. Test đòi mỗi câu mẫu đạt 3/4 (ngưỡng + 1, không phải + 2 như các bài khác; lý do ở README).
Judge chấm từng câu riêng: chấm cả bốn câu trong một lần, model 3B lẫn bằng chứng giữa các câu
(đo được từ 1/6 tới 6/6 giữa các lần chấm và giữa các bản sửa nhỏ của cùng một bài).

## Lỗi hay gặp

- "Chúng tôi" từ đầu tới cuối: người phỏng vấn không biết bạn làm gì.
- Kết quả "khách hài lòng": không đo được. Chọn câu chuyện có số, hoặc nói thật là chưa đo và sẽ đo gì.
- Câu chuyện sai lầm mà lỗi thuộc người khác: đó là câu chuyện `conflict`, không phải `learning`.
- Bốn câu cùng một dự án: người phỏng vấn sẽ hỏi bạn còn làm gì khác.
