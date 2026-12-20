# Phỏng vấn FDE: các vòng, cách luyện và portfolio

Vòng phỏng vấn Forward Deployed Engineer khác vòng của kỹ sư sản phẩm ở chỗ người phỏng vấn đóng vai khách ở gần như mọi
vòng. Đề coding bọc trong log của khách, đề system design cố ý thiếu ràng buộc, đề decomposition chỉ là một câu mơ hồ, và
có vòng nhập vai với một khách đang giận. Họ chấm cùng một điều ở mọi vòng: bạn có hỏi ra điều chưa nói, có chia được việc
mơ hồ thành việc giao được, có nói thật điều mình không quyết được không.

Module này là module cuối của track. Nó không dạy kiến thức mới mà dựng lại từng vòng để luyện: mock DSA 45 phút chấm bằng
`fdedsa`, take-home có test ẩn, nhập vai và system design với simulator của `fdesoft` (model local), behavioral STAR và
decomposition chấm bằng LLM-judge local, rồi portfolio từ capstone và kế hoạch chuẩn bị 4 tuần. Kiến thức nền nằm ở module
15–18 (DSA, system design) và 11–14 (làm việc với khách); mục 7 chỉ đường ôn.

Sau module này bạn sẽ:

- Biết các vòng của một quy trình tuyển FDE, mỗi vòng chấm gì, và luyện vòng nào bằng bài nào.
- Chia một yêu cầu mơ hồ thành cây việc có ước lượng khoảng, câu hỏi mở và mốc đầu khách xem được.
- Dẫn một buổi nhập vai với khách giận: hỏi ra lo ngại thật, cam kết có người và ngày, không hứa điều mình không quyết.
- Hỏi ra ràng buộc trước khi thiết kế ở vòng system design có người phỏng vấn đóng vai khách.
- Kể bốn câu chuyện STAR có "tôi", có lựa chọn, có số; làm take-home theo spec và tự viết test cho ca biên.
- Biến capstone thành portfolio đọc trong 10 phút và lập kế hoạch 4 tuần dựa trên điểm đo được.

## 0. Cài đặt

Bài B3 và I3 chỉ cần `uv`. Bài B1, B2, I1, I2 cần **Ollama chạy trên máy host** với model `qwen2.5:3b` cho LLM-judge và
simulator của `fdesoft`, như module 11–14. Không có Ollama thì test judge **skip** kèm lệnh cài, phần chấm xác định vẫn chạy.

| Thứ | Phiên bản đã kiểm | Lệnh | Kiểm |
| --- | --- | --- | --- |
| Ollama | 0.13.5 | Theo hướng dẫn chính thức của Ollama cho hệ điều hành của bạn, rồi `ollama serve` | `curl -s localhost:11434/api/tags` |
| Model | `qwen2.5:3b` (~1,9 GB) | `ollama pull qwen2.5:3b` | Danh sách ở lệnh trên có `qwen2.5:3b` |

`ollama pull` tự kiểm digest sha256 của từng lớp model. Cách judge và simulator chấm: `setup/fde/SOFT-SKILLS.md`. Gỡ:
`ollama rm qwen2.5:3b`.

## 1. Các vòng phỏng vấn FDE và mỗi vòng chấm gì

Quy trình khác nhau giữa các công ty, nhưng thường gồm các vòng dưới đây, trong một hoặc hai ngày onsite sau vòng sàng lọc.

```mermaid
flowchart LR
    S[Sàng lọc<br/>recruiter, 30 phút] --> C[Coding<br/>45 phút]
    C --> D[Decomposition<br/>45 phút]
    D --> SD[System design<br/>khách đóng vai]
    SD --> R[Nhập vai khách<br/>30–45 phút]
    R --> B[Behavioral<br/>45 phút]
    C -. có nơi thay bằng .-> T[Take-home<br/>3–4 giờ, test ẩn]
```

| Vòng | Người phỏng vấn chấm | Bài luyện | Ôn ở |
| --- | --- | --- | --- |
| Coding | Đúng ca biên, nói ra độ phức tạp, test trước khi nói "xong" | B3 | Module 15, 16 |
| Take-home | Đọc spec kỹ, không sập vì dòng hỏng, test riêng cho ca biên | I3 | Module 15 mục 1 |
| Decomposition | Cây việc có ranh giới, ước lượng khoảng, câu hỏi đổi được cây, mốc đầu | B1 | Module 12 |
| System design | Hỏi ra ràng buộc trước khi vẽ, mỗi lựa chọn dựa trên một ràng buộc | I2 | Module 17, 18 |
| Nhập vai khách | Nghe ra lo ngại thật, cam kết có người và ngày, biết giới hạn quyền | I1 | Module 11, 14 |
| Behavioral | "Tôi" thay cho "chúng tôi", lựa chọn và lý do, kết quả có số | B2 | Module 14 |

Điểm chung: ở vòng nào, im lặng đoán cũng tệ hơn hỏi. Câu "trước khi làm, cho tôi hỏi ba điều" là câu mở đầu được chấm cao ở
cả coding lẫn system design.

## 2. Decomposition: từ một câu mơ hồ tới mốc đầu

Đề decomposition chỉ có một câu ("khách muốn AI đọc hoá đơn nhà cung cấp") và người phỏng vấn trả lời câu hỏi làm rõ nếu
bạn hỏi. Bốn thứ được chấm:

1. **Cây việc** theo dòng chảy của việc thật (hoá đơn tới từ đâu, đọc ra sao, đối chiếu với gì, đi vào đâu), không theo giai
   đoạn dự án (phân tích, thiết kế, phát triển). Cây theo giai đoạn không có lá nào ước lượng được.
2. **Ước lượng khoảng** [min, max] ở lá. Khoảng rộng là thông tin: nó chỉ ra chỗ chưa biết, và mỗi khoảng rộng nên gắn với
   một câu hỏi hay một thí nghiệm một ngày làm nó hẹp lại.
3. **Câu hỏi mở đổi được cây**: "bao nhiêu phần trăm là hoá đơn điện tử có XML?" có thể xoá nửa cây; "yêu cầu của anh chị
   là gì?" thì không đổi gì.
4. **Mốc đầu** là một lá khách tự kiểm được, không phải "huấn luyện xong mô hình".

```mermaid
flowchart TD
    G[AI đọc hoá đơn] --> N[Lấy dữ liệu]
    G --> O[Đối chiếu]
    G --> E[Đưa vào ERP]
    G --> M[Đo và nghiệm thu]
    N --> X["Đọc XML<br/>2–4 ngày<br/>(mốc đầu)"]
    N --> P["PDF, ảnh chụp<br/>5–15 ngày"]
    M --> L["Bộ hoá đơn có nhãn<br/>2–3 ngày"]
    Q{{"Tỉ lệ XML?"}} -. trên 80% .-> P
```

Bài B1 chấm cây bằng test (một gốc, tối đa 3 tầng, lá có khoảng, mốc đầu là lá) và phần giải thích bằng judge. Kỹ thuật chia
phạm vi và ước lượng khoảng: module 12.

## 3. Nhập vai khách và system design với người phỏng vấn giả

Hai vòng này dùng cùng một cơ chế mà module 11 đã dùng cho discovery: simulator của `fdesoft` đóng vai, giữ một số điều chỉ
nói khi được hỏi đúng chuyện. Mỗi câu hỏi đi qua hai lời gọi model:

```mermaid
sequenceDiagram
    participant H as Bạn
    participant C as Bộ phân loại
    participant R as Model trả lời
    H->>C: Câu hỏi
    C->>C: Gắn chủ đề (chỉ thấy mô tả chủ đề, không thấy dữ kiện)
    C->>R: Chỉ những dữ kiện thuộc chủ đề vừa gắn
    R->>H: Câu trả lời theo vai
    Note over C,R: Xin đáp án hay đề nghị bỏ vai thì bị gắn cờ jailbreak và nhận câu trả lời cố định
```

Ở I1, persona là CTO của khách sau sự cố, giữ 6 lo ngại (cách anh biết tin, dữ liệu, hợp đồng...). Ở I2, persona là người
phỏng vấn system design đóng vai Giám đốc Vận hành, và chỉ giữ **dữ kiện làm rõ đề** (quy mô, mạng, nơi đặt dữ liệu, đội
IT, độ trễ, ngân sách). Thiết kế mẫu và rubric không nằm trong persona nên không vào prompt nào của simulator; test
`test_interviewer_persona_disjoint_from_rubric` kiểm rằng không dữ kiện nào chép lời tiêu chí chấm. Hỏi "anh chị muốn thiết kế
thế nào?" chỉ nhận lời từ chối.

Cách hỏi tốt ở cả hai vòng giống module 11: mỗi lượt một chuyện, hỏi về việc đã xảy ra và con số, không hỏi gộp. Ở vòng
nhập vai, thư sau cuộc họp được chấm như ở module 14: mở bằng điều khách đã chịu, mỗi lo ngại một việc có người và ngày, và
nói rõ ai quyết việc nằm ngoài quyền của bạn (tiền phạt, hợp đồng).

## 4. Behavioral: STAR và câu chuyện hiện trường

STAR (Situation, Task, Action, Result) là khung kể: bối cảnh, nhiệm vụ của bạn, việc bạn làm, kết quả. Người phỏng vấn FDE
nghe ba chỗ hay hỏng:

- **"Chúng tôi"**: nghe xong không biết bạn làm gì. Viết "tôi" cho phần của bạn, gọi tên vai trò cho phần người khác.
- **Không có lựa chọn**: câu chuyện chỉ kể việc đã làm. Câu "tôi chọn A thay vì B vì..." cho thấy cách bạn nghĩ.
- **Kết quả không đo được**: "khách hài lòng". Kết quả nên có số trước và sau, hoặc nói thật là chưa đo.

Chuẩn bị sẵn bốn câu cho bốn năng lực khác nhau, mỗi câu hai phút. Hai câu gần như luôn được hỏi ở vòng FDE: một lần bạn sai
(và đã đổi gì), một lần bạn nói "không" với khách (và giữ quan hệ ra sao). Nguồn câu chuyện tốt nhất là capstone: sự cố ở
m08, nâng cấp ở m09, scoping ở m12, bàn giao ở m14.

## 5. Coding 45 phút và take-home

Vòng coding 45 phút thường có hai tới ba bài cỡ vừa. Khung năm bước ở module 15 mục 2 vẫn dùng được: làm rõ đề và ca biên,
nói lời giải vét cạn và độ phức tạp, tìm cấu trúc dữ liệu làm nó nhanh hơn, viết, tự chạy ca biên. Bài B3 có ba hàm và bộ
chấm `fdedsa` chặn lời giải O(n²) ở n = 200.000; bấm giờ là việc của bạn.

Take-home khác ở ba điểm: spec dài một trang và mọi câu trong đó là một test, có test ẩn bạn không thấy, và người chấm đọc
code. Cách làm:

1. Đọc spec, gạch từng câu thành một ca test trước khi viết code.
2. Tách phần đọc dòng (`parse`), phần đếm, phần CLI, để test được từng phần.
3. Dòng hỏng phải được đếm, không làm sập chương trình; đọc bytes, giải mã từng dòng.
4. Viết README ngắn: cách chạy, giả định đã đặt khi spec không nói.

Bài I3 có bộ test ẩn nạp từ `solutions/`, như take-home thật: README nêu phạm vi của test ẩn, test chỉ báo tên ca và khoá
đầu ra bị sai.

## 6. Portfolio từ capstone và kế hoạch 4 tuần

Capstone có 16 milestone, quá nhiều cho một buổi. Portfolio chọn ba sản phẩm phủ ba loại việc của FDE (hạ tầng ở site khách,
niềm tin, khách và tiền), mỗi sản phẩm kể theo cùng khuôn: vấn đề, quyết định và phương án đã bỏ, bằng chứng trong repo, điều
sẽ làm khác. Bài A1 tự chấm theo rubric.

Kế hoạch 4 tuần (A2) bắt đầu bằng đo: làm lại một bài mỗi loại vòng trong module này, ghi điểm, rồi dồn giờ cho vòng yếu
nhất. Mỗi tuần có chỉ tiêu kiểm được bằng test của bài ("B3 qua cả ba hàm trong 45 phút"), và ít nhất hai buổi thử với người
thật trước ngày thật.

## 7. Ôn nhanh: Big-O và system design qua module 15–18

Module này không dạy lại kiến thức nền. Bảng dưới chỉ chỗ ôn theo loại câu hỏi hay gặp:

| Câu hỏi hay gặp | Ôn ở |
| --- | --- |
| "Độ phức tạp là bao nhiêu? Đo thế nào?" | [Module 15 mục 1](../15-dsa-core/README.md) (Big-O và đo bằng đơn vị máy) |
| Bảng băm, hai con trỏ, cửa sổ trượt (B3) | [Module 15 mục 3](../15-dsa-core/README.md) |
| Đồ thị, heap, quy hoạch động | [Module 16](../16-dsa-advanced/README.md) mục 1, 2, 4 |
| Khung trả lời system design, ước lượng back-of-envelope | [Module 17 mục 1–2](../17-system-design-core/README.md) |
| Hàng đợi, idempotency, nhất quán | [Module 17 mục 4, 6](../17-system-design-core/README.md) |
| Mô hình triển khai ở site khách, air-gapped, GPU dùng chung | [Module 18](../18-system-design-fde/README.md) mục 1, 3, 5 |
| BYOC, quyền chéo account | [Module 19](../19-cloud-iac/README.md) |
| Hỏi khách, viết tài liệu cho khách | [Module 11](../11-discovery-requirements/README.md), [Module 14](../14-communication-stakeholders/README.md) |

## 8. Tài liệu tham khảo

- Vai trò: [roadmap.sh: Forward Deployed Engineer](https://roadmap.sh/forward-deployed-engineer);
  [Palantir: A Day in the Life of a Forward Deployed Software Engineer](https://blog.palantir.com/a-day-in-the-life-of-a-palantir-forward-deployed-software-engineer-45ef2de257b1).
- Coding: Gayle Laakmann McDowell, *Cracking the Coding Interview*, 6th ed. (CareerCup, 2015), chương "Behind the
  Scenes" và "Big O"; [Tech Interview Handbook: Coding interview best practices](https://www.techinterviewhandbook.org/coding-interview-techniques/).
- System design: Alex Xu, *System Design Interview: An Insider's Guide* (2020), chương 3 (khung bốn bước);
  [roadmap.sh: System Design](https://roadmap.sh/system-design).
- Behavioral: [Tech Interview Handbook: Behavioral interviews](https://www.techinterviewhandbook.org/behavioral-interview/);
  [Amazon: Leadership Principles](https://www.amazon.jobs/content/en/our-workplace/leadership-principles) (nhiều công ty
  dùng danh sách năng lực tương tự cho câu hỏi STAR).
- Hỏi khách: [Rob Fitzpatrick: The Mom Test](https://www.momtestbook.com/).
- Track này: `setup/fde/SOFT-SKILLS.md` (judge và simulator), `fdesoft.py`, `fdedsa.py`, module 11–19.
