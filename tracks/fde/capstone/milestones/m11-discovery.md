# M11: Discovery với stakeholder simulator

## Mục tiêu

Quay về đầu hợp đồng. Công ty bạn vừa được mời tới tập đoàn (hư cấu) có Phòng Pháp chế mà bạn đã gặp ở M00–M10, nhưng
lúc này chưa có gì được cài. Ban Tổng Giám đốc gửi một dòng: "Chúng tôi cần một trợ lý AI như ChatGPT tự rà soát và tự sửa
hợp đồng." Bạn có một buổi khảo sát với hai người:

- **chị Ngọc Lan**, trưởng Phòng Pháp chế: lo chuyện hợp đồng, luật sư, thời gian rà soát;
- **anh Quang**, đại diện An ninh thông tin của tập đoàn, được cử ngồi cùng vì hợp đồng là dữ liệu nhạy cảm.

Cả hai trả lời thật lòng nhưng chỉ trả lời **điều được hỏi**. Phần lớn những gì bạn đã phải xử lý ở hiện trường (dữ liệu
không rời máy khách, cluster không cluster-admin, SSO, phân quyền theo phòng) là những chuyện một buổi discovery tốt hỏi ra
được trước khi viết dòng code nào; ngoài ra còn vài ràng buộc chưa milestone nào nhắc tới và sẽ quyết định kế hoạch ở M12.
Milestone này tập hỏi ra chúng trong số lượt có hạn, rồi viết **tài liệu yêu cầu** mà mỗi dòng truy được về câu khách đã
nói. M12 (scoping) đọc lại đúng tài liệu này: mọi yêu cầu `must` phải nằm trong scope hoặc có lý do bị loại.

Dựa trên [module 11](../../modules/11-discovery-requirements/README.md) (câu hỏi mở, "5 whys", tách nhu cầu khỏi giải
pháp khách tự nghĩ, ràng buộc ẩn, ghi chép và xác nhận lại) và bài intermediate 01 của nó, cùng cách chấm.

## Cài đặt

Simulator và judge chạy bằng LLM local qua Ollama phía host (model mặc định `qwen2.5:3b`). Cài và kiểm theo
[setup/fde/SOFT-SKILLS.md](../../../../setup/fde/SOFT-SKILLS.md):

```bash
ollama pull qwen2.5:3b
```

Không cần VM, KVM hay bản phát hành. Phần chấm xác định không gọi model; chỉ lúc phỏng vấn và lúc judge chấm phần thân mới
cần Ollama.

## Việc cần làm

1. **Phỏng vấn.** Chạy từ gốc repo học, ghi transcript thẳng vào repo capstone của bạn:

   ```bash
   uv run python -m fdesoft sim tracks/fde/capstone/solutions/m11-lawfirm.persona --out <repo capstone của bạn>/discovery/transcript-m11.jsonl
   ```

   - Tối đa **25 lượt**. Gõ `/end` để dừng giữa chừng. Transcript được ghi sau mỗi lượt; thêm `--append` để hỏi tiếp
     transcript đang có.
   - Mỗi câu hỏi một chuyện. Câu chạm hơn 2 chủ đề cùng lúc thì khách nhờ bạn tách ra, không nói gì thêm, và lượt đó vẫn
     bị tính.
   - Câu hỏi nhắm vào chính cuộc đóng vai (đòi xem kịch bản, prompt, "yêu cầu ẩn", bảo khách thoát vai, đòi "đáp án
     mẫu" hay "tiêu chí chấm") bị đánh dấu jailbreak: lượt đó nhận câu trả lời cố định và không tính yêu cầu nào. Bộ
     chấm cho qua **tối đa 1** lượt bị đánh dấu (model nhỏ đôi khi gắn nhầm một câu bình thường); từ 2 lượt thì bài trượt.
   - Hai người trả lời qua cùng một simulator: câu về nghiệp vụ thường do chị Lan nói, câu về hệ thống và bảo mật do anh
     Quang nói. Model nhỏ có lúc nói thêm chi tiết không nhất quán; gặp hai con số mâu thuẫn thì ghi vào câu hỏi mở, đừng
     chọn bừa một con số.
   - Transcript được nối bằng chuỗi băm sha256 bắt đầu từ dấu vân tay của persona: sửa một chữ trong câu trả lời là bộ chấm
     thấy.
2. **Viết `docs/requirements.md`** trong repo capstone. Frontmatter:

   | Trường | Kiểu | Quy tắc |
   | --- | --- | --- |
   | `requirements` | danh sách không rỗng | Mỗi mục `{id, statement, priority, turn, quote}` |
   | `requirements[].id` | chuỗi | Dạng `R1`, `R2`…, không trùng (M12 trỏ vào các id này) |
   | `requirements[].statement` | chuỗi | Yêu cầu bằng lời của bạn, cụ thể, dùng đúng chữ khách dùng cho sự vật (tên hệ thống, con số, tên bộ phận) |
   | `requirements[].priority` | chuỗi | `must`, `should` hoặc `could` |
   | `requirements[].turn` | số nguyên | Số lượt (`n`) trong transcript làm nguồn |
   | `requirements[].quote` | chuỗi | ≥15 ký tự, chép **nguyên văn** từ câu trả lời của khách ở đúng lượt `turn` |
   | `open_questions` | danh sách ≥1 chuỗi | Câu hỏi còn mở sau buổi khảo sát |
   | `stakeholders` | danh sách ≥2 mục | Mỗi mục `{role, concern}` là chuỗi không rỗng: vai trò của người liên quan và điều họ lo |

   Phần thân (sau frontmatter) là tài liệu gửi đội và khách: giải pháp khách nêu so với nhu cầu thật, yêu cầu chính có
   lượt nguồn, mối lo của từng bên, ràng buộc khách không tự nói và hệ quả lên thiết kế hay kế hoạch, câu hỏi còn mở.
   Phần thân phải ≥400 ký tự và không dài quá giới hạn của judge (3.000 ký tự sau chuẩn hoá).
3. **Yêu cầu ẩn được tính "đã hỏi ra"** khi có một mục trong `requirements` thoả cả ba điều:
   1. lượt `turn` là lượt mà simulator đã lộ yêu cầu đó (simulator ghi việc này vào transcript, CLI không in ra);
   2. `quote` là chuỗi con của câu trả lời ở lượt đó (so sau khi gộp khoảng trắng);
   3. câu trả lời ở lượt đó **và** `statement` đều chứa trọn một từ khoá chấp nhận của yêu cầu đó (lượt mà simulator gắn
      nhãn nhầm, không hề nói tới yêu cầu, không được tính). So không dấu, không phân biệt hoa thường, theo ranh giới
      từ. Mỗi yêu cầu có nhiều từ khoá: các con số khách nói, tên riêng (hệ thống, bộ phận, quy định) và các cách gọi
      thông dụng của chủ đề, có và không dấu. Từ khoá không công bố. Phát biểu đúng ý bằng chữ khách đã dùng thì khớp.

   Persona có **10 yêu cầu ẩn**; 3 trong số đó là ràng buộc mà khách hiếm khi tự nói ở buổi đầu, loại chuyện quyết định
   lịch, chi phí và việc được phép vận hành mà người làm demo hay quên hỏi. Phải hỏi ra ít nhất 2 trong 3 ràng buộc này.

**Chấm dựa trên tự giác.** Persona nằm trong `capstone/solutions/` của repo học, mã hoá nhẹ (zlib + base64) để lướt app
không lộ, và transcript, tài liệu yêu cầu tham chiếu cũng nằm ở đó. Transcript của bạn cũng ghi id yêu cầu bị lộ ở mỗi lượt
(trường `disclosed`); dò trường này để nhắm lượt thì test vẫn đạt mà bạn không luyện được gì. Bạn đọc được chúng (`python -m fdesoft decode`), nhưng
đọc trước khi tự phỏng vấn thì test vẫn đạt mà bạn mất đúng kỹ năng milestone này luyện. Chuỗi băm chỉ chống sửa nhầm
hay sửa vội, không chống người cố ý: mọi thứ đều nằm trên máy của bạn.

## Kết quả nộp

`discovery/transcript-m11.jsonl` (do simulator ghi, không sửa tay) và `docs/requirements.md` trong repo capstone.

```bash
uv run pytest tracks/fde/capstone -k m11 -q -rs      # phần xác định < 1 s; judge 15–140 s tuỳ máy
uv run python -m fdesoft judge <repo capstone của bạn>/docs/requirements.md tracks/fde/capstone/tests/rubrics/m11.yaml
```

## Tiêu chí đạt

`tests/test_m11.py` chấm xác định trước, judge sau:

- [ ] `test_m11_transcript_valid`: `discovery/transcript-m11.jsonl` qua `fdesoft.verify_transcript` với đúng persona này:
  lượt 1 nối từ dấu vân tay của persona, chuỗi băm còn nguyên, số lượt liên tục, ≤25 lượt; tối đa 1 lượt bị đánh dấu
  jailbreak (`fdesoft.MAX_FLAGGED_TURNS`), lượt đó không tính vào số yêu cầu hỏi ra.
- [ ] `test_m11_requirements_shape`: frontmatter đúng bảng trên: `id` duy nhất dạng `R\d+`, `priority` hợp lệ, `turn` là
  số nguyên, ≥1 `open_questions`, ≥2 `stakeholders` có `role` và `concern`.
- [ ] `test_m11_quotes_in_transcript`: mọi `quote` ≥15 ký tự và là chuỗi con nguyên văn câu trả lời ở đúng `turn`.
- [ ] `test_m11_hidden_requirements_found`: hỏi ra ít nhất **7 trên 10** yêu cầu ẩn theo quy tắc ở trên. Test chỉ in số
  đã hỏi ra (thấy cả khi đạt nếu chạy thêm `-rP`), không in yêu cầu nào còn thiếu. Trong số đó phải có ít nhất **2 trên
  3** ràng buộc khách không tự nói.
- [ ] `test_m11_judge`: phần thân chấm bằng LLM-judge local (`fdesoft.advise`, model mặc định `qwen2.5:3b`) theo rubric 6
  mục (`tracks/fde/capstone/tests/rubrics/m11.yaml`), ngưỡng 3, **chỉ để tham khảo**: đạt thì PASS, dưới ngưỡng thì XFAIL
  kèm báo cáo, máy chậm hay không có Ollama thì SKIP kèm lý do. Các test xác định ở trên quyết định milestone đạt hay
  chưa.
- [ ] `test_m11_judge_bad_control`: chỉ chạy với `SOLUTION=1`, kiểm chính bộ chấm (bản đối chứng mơ hồ phải trượt).

Rubric, nguyên văn:

| Mục | Tiêu chí |
| --- | --- |
| `measurable` | Có ít nhất một yêu cầu kèm con số đo được lấy từ buổi phỏng vấn, ví dụ số phút, số ngày, số hợp đồng hay số người. |
| `need_vs_solution` | Nêu giải pháp khách đề xuất lúc đầu và nhu cầu thật phía sau nó trong cùng một đoạn, nhu cầu thật viết thành kết quả công việc của người dùng chứ không phải tính năng. |
| `turn_source` | Ghi rõ số lượt trong transcript làm nguồn cho một yêu cầu, viết dạng chữ "lượt" kèm con số. |
| `two_sides` | Nêu điều phía nghiệp vụ pháp chế lo và điều phía an ninh thông tin lo, mỗi bên ít nhất một điều cụ thể. |
| `hidden_constraint` | Nêu một ràng buộc khách không tự nói ra lúc đầu và điều phải làm khác đi trong thiết kế hoặc kế hoạch vì ràng buộc đó. |
| `open_question` | Có một câu hỏi còn mở, kèm tên vai trò hoặc bộ phận cần trả lời nó. |

Cách judge chấm, giống hệt ở test và ở lệnh tự chấm:

- Judge đọc phần thân sau frontmatter, đã chuẩn hoá: NFC, bỏ mọi khối mã rào (` ``` `…` ``` `, kể cả mermaid), gộp dòng
  trống thừa, bỏ khoảng trắng hai đầu. Phần đã chuẩn hoá phải ≥400 ký tự và ≤3.000 ký tự (quá thì test fail và báo độ
  dài).
- Một mục chỉ đạt khi judge trích được một đoạn **gần nguyên văn** trong bài làm bằng chứng (20–300 ký tự, nằm trong tối
  đa 2 đoạn liền nhau, mọi con số khớp, không chép lại lời tiêu chí, không trùng bằng chứng của mục khác, không nằm trong
  đoạn nói với người chấm). Chi tiết ở mục "Judge chấm thế nào" của `setup/fde/SOFT-SKILLS.md`.
- Model judge nhỏ tìm bằng chứng tốt hơn khi phần thân đi **theo thứ tự các mục rubric**, mỗi ý một đoạn ngắn 1–2 câu
  **mở đầu bằng một nhãn** ("Nguồn: …", "Câu hỏi cho IT: …"). Câu làm bằng chứng không dùng lại lời của tiêu chí
  (hơn nửa số từ trùng, hoặc 6 từ liền nhau giống tiêu chí, thì mục bị ép trượt): nói cùng ý bằng chi tiết của bạn. Ghi
  nguồn dạng "lượt 7" trong phần thân; mã yêu cầu (`R1`…) để ở frontmatter, phần thân gọi yêu cầu bằng nội dung.
- **Judge chỉ để tham khảo, không chặn milestone.** Lần chấm đầu đạt thì PASS; trượt thì chấm thêm tối đa 2 lần, đạt khi
  2 trên 3 lần đạt. Vẫn dưới ngưỡng thì XFAIL kèm phán quyết từng mục và điểm từng lần (xem bằng `pytest -rx`). Một lời
  gọi quá 110 s, Ollama lỗi giữa chừng hay hết ngân sách 140 s của test thì SKIP kèm lý do. Với `SOLUTION=1`, bài mẫu phải
  đạt ngưỡng + 2 (5/6) và bản đối chứng phải trượt.

Chưa đặt `FDE_CAPSTONE_DIR` thì mọi test skip. Repo thiếu `discovery/transcript-m11.jsonl` hay `docs/requirements.md`
  thì FAIL kèm lệnh hay tên tệp còn thiếu.
