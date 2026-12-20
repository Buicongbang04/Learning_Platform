# FDE Phase 3: việc hoãn sau review toàn nhánh

Các mục dưới đây do review toàn nhánh Phase 3 và review từng milestone nêu ra nhưng chưa sửa trong PR `fde-phase3`. Lý do
hoãn: judge chỉ để tham khảo nên tác động thấp, hoặc sửa thì phải đo lại cả bộ bài mẫu, hoặc chỉ là vệ sinh mã. Mỗi mục
ghi chỗ, vấn đề và hướng sửa đề xuất.

## Judge và simulator (`fdesoft.py`)

1. **`FORBIDDEN_EVIDENCE` sót một số cách viết.** Danh sách chưa bắt "cham-diem", "model", "LLM", "assessor". Ngoại lệ
   "phần mềm chấm điểm" cũng có thể bị lợi dụng để giấu một câu nói với người chấm. Tác động thấp vì judge chỉ để tham
   khảo. Hướng sửa: thêm từ, thu hẹp ngoại lệ về đúng cụm danh từ, thêm fixture `injected-*.md` cho từng cách viết.
2. **`NUMBER_DEMAND` nhận mọi chữ số.** Evidence chỉ có "R1" hay "m09" vẫn qua luật này. Hướng sửa: đòi một số đứng riêng
   (`(?<![A-Za-z])\d`), rồi đo lại mọi bài mẫu và đối chứng.
3. **Evidence chỉ bị chặn khi trùng y hệt.** Hai trích dẫn gần giống nhau vẫn được tính cho hai mục. Hướng sửa: so độ
   chồng từ giữa các evidence đạt, ví dụ ≥80% từ chung thì coi là trùng.
4. **Từ khoá persona còn chung chung.** "thời gian", "mỗi tháng", "phút", "log", "share" làm yếu cả cổng phân loại lẫn
   `discovered`. Hướng sửa: thay bằng cụm cụ thể, rồi chạy lại bộ câu hỏi thử của `Simulator._classify` và
   `discovered` trên transcript tham chiếu (m11, module 11 I1). Sửa từ khoá không làm vỡ transcript, vì
   `Persona.fingerprint` bỏ `keywords`.
5. [Đã làm ở Phase 4, Task 3] **Một lượt bị gắn cờ jailbreak là hỏng cả transcript.** m11 và module 11 I1 đánh trượt cả transcript khi có một lượt
   bị gắn cờ, mà model 3b có lúc gắn nhầm, khiến người học phải làm lại tới 25 lượt. Hướng sửa: cho phép 1 lượt bị gắn
   cờ và trừ khỏi số yêu cầu tìm được, hoặc in lượt bị gắn cờ để người học tự xét.
6. [Đã làm ở Phase 4, Task 3] **`save_transcript` ghi lại cả tệp sau mỗi lượt và không nguyên tử.** Bị ngắt giữa chừng thì tệp có thể hỏng. Hướng
   sửa: ghi ra tệp tạm rồi `os.replace`.
7. **Transcript làm giả được.** Băm không có khoá và persona giải mã được, nên ai cố ý vẫn làm giả được transcript. Đây là
   thiết kế dựa trên tự giác đã chấp nhận (quyết định 3 của plan); giữ ghi chú này để Phase 4 không tưởng là đã chống
   được.
8. **Judge tốn gấp đôi thời gian trên CPU.** Một lần chấm có thể gọi model hai lần, nên trên máy chỉ có CPU (60–90 s mỗi
   lời gọi) test judge hay bị skip vì hết ngân sách 140 s. Hướng sửa: thêm `FDE_JUDGE_SINGLE=1` cho máy chậm (chỉ gọi
   một lần) và ghi rõ điểm sẽ thấp hơn; hoặc tăng ngân sách khi phát hiện CPU.

## Bộ chấm runbook

9. [Đã làm ở Phase 4, Task 3] **`tracks/fde/capstone/tests/test_m14.py` (`leaks`) chưa bắt secret trong argv của tiến trình.** Ví dụ
   `kubectl create secret … --from-literal=client-secret="$(cat …)"` không bị phát hiện. Bộ chấm cũng bỏ qua mọi tệp
   `*.dump`, `*.tar`, `*.gguf`, nên `cp "$f" ~/x.dump` qua được. Hướng sửa: từ chối `--from-literal` và `$(cat … $SECRETS_DIR
   …)` trong khối rotate; chỉ loại trừ đúng đường dẫn backup của bộ chấm, không loại cả đuôi tệp.
10. [Đã làm ở Phase 4, Task 3] **Hai bộ đọc khối runbook khác nhau.** Module 14 I1
    (`tracks/fde/modules/14-communication-stakeholders/exercises/intermediate/01-restore-runbook/tests/test_restore_runbook.py:27`)
    đọc khối bằng regex, còn bộ đọc của capstone m14 theo luật rào của CommonMark: bỏ khối nằm trong rào khác hay trong
    `<!-- -->`, và báo lỗi khi info string sai dạng. Mỗi bộ khớp với README của nó. Hướng sửa: đưa bộ đọc của m14 vào
    `fdesoft` (`runbook_blocks(text, name=None)`), cho cả hai bài dùng chung rồi cập nhật README module 14.
11. [Đã làm ở Phase 4, Task 3] **Runbook của m14 không cần tự chờ rollout.** Bộ chấm tự chờ `rollout status` sau mỗi khối, nên runbook không chờ vẫn
    đạt. Tài liệu chỉ khuyên phải chờ. Hướng sửa: kiểm `/healthz` ngay sau khối, không chờ hộ, và nói rõ luật trong đề.

## Vệ sinh mã

12. [Đã làm ở Phase 4, Task 3] **`tracks/fde/capstone/tests/test_m09.py:169` có `number()` riêng.** Bản này không kiểm số hữu hạn, khác bản trong
    `capstonekit`. Hướng sửa: chuyển sang bản của `capstonekit`, chạy lại m09.
13. **Bài tài liệu đổ lỗi bằng traceback.** Ở module 14, đầu vào sai kiểu (danh sách thay chuỗi) vẫn ra FAILED nhưng thông
    báo là traceback `TypeError`, chưa phải câu giải thích. Hướng sửa: kiểm `isinstance` trước khi so trong tập.
