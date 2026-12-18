# Giao tiếp, stakeholder và feedback loop

Phần lớn dự án ở khách enterprise không chết vì kỹ thuật. Nó chết vì cửa sổ bảo trì xin nhầm người, vì sponsor nghe tin
trễ hạn từ người khác trước khi nghe từ bạn, vì runbook bàn giao hỏng ở bước thứ hai lúc 2 giờ sáng, hay vì nhóm sản phẩm
ở công ty nhận 30 ticket rời rạc và sửa cái ồn nhất thay vì cái đang làm khách bỏ đi.

FDE là người duy nhất đứng ở cả hai phía: biết ai ở khách thật sự quyết việc gì, và biết sản phẩm đang hỏng ở đâu trên
nhiều khách cùng lúc. Module này dạy phần việc giao tiếp có cấu trúc của vai trò đó: bản đồ stakeholder và RACI dựa trên
quyền thật, status update có màu RAG tính được, báo tin xấu và escalation đúng đường, viết tài liệu mà người khác làm theo
được (runbook chạy được, README bàn giao, exec summary), demo, và vòng phản hồi về sản phẩm có bằng chứng.

Ví dụ trong phần lý thuyết là một công ty logistics hư cấu (Vận tải Bắc Nam) dùng AI đối soát hoá đơn vận chuyển; bài tập
dùng một khách hư cấu khác (Bệnh viện Đa khoa An Phước, Phòng Vật tư) để ví dụ không thành đáp án. Bài runbook chạy trên
máy bệnh viện thật (VM hồ sơ `hospital`) của module 09; các bài tài liệu chấm số bằng cách tính lại và chấm lập luận bằng
LLM-judge local như module 11–13.

Sau module này bạn sẽ:

- Vẽ bản đồ stakeholder của khách enterprise và lập RACI cho quyết định, với người chịu trách nhiệm cuối cùng có quyền
  thật theo giấy tờ.
- Viết status update có màu RAG theo quy tắc viết trước, mở bằng điều sponsor cần biết và kết bằng một đề nghị có hạn.
- Báo tin xấu sớm, có số và phương án; escalate đúng người, đúng thứ tự, kể cả khi người muốn đi tắt là sponsor.
- Viết runbook mà người khác (và một bộ chấm) chạy theo được, README bàn giao và exec summary một trang.
- Biến ticket hỗ trợ thành vấn đề sản phẩm có bằng chứng, xếp ưu tiên bảo vệ được, và đóng vòng với khách.

## 0. Cài đặt

Bài basic 01 chỉ cần `uv`. Bài basic 02, 03 và intermediate 02 có phần lập luận chấm bằng **Ollama chạy trên máy host** với
model `qwen2.5:3b` cho LLM-judge của `fdesoft`; không có Ollama thì test judge **skip** kèm lệnh cài, phần chấm xác định
vẫn chạy. Bài intermediate 01 cần lab VM của track (KVM, golden `hospital`, snapshot `09-production-trust-hospital`, bundle
quillo 1.0.0), đã cài ở module 00 và 09.

| Thứ | Phiên bản đã kiểm | Lệnh | Kiểm |
| --- | --- | --- | --- |
| Ollama | 0.13.5 | Theo hướng dẫn chính thức của Ollama cho hệ điều hành của bạn, rồi `ollama serve` | `curl -s localhost:11434/api/tags` |
| Model | `qwen2.5:3b` (~1,9 GB) | `ollama pull qwen2.5:3b` | Danh sách ở lệnh trên có `qwen2.5:3b` |
| Snapshot bệnh viện | `09-production-trust-hospital` | `nice -n 15 uv run python -m fdekit derive 09-production-trust-hospital` | `uv run python -m fdekit derive --list` ghi "có" |

`ollama pull` tự kiểm digest sha256 của từng lớp model; snapshot dẫn xuất kiểm sha của golden và tệp đăng ký. Cách judge
chấm và số đo: `setup/fde/SOFT-SKILLS.md`. Gỡ: `ollama rm qwen2.5:3b`; snapshot nằm ở `data/raw/fde-images/derived/`.

## 1. Ai là ai ở khách enterprise: bản đồ stakeholder

Ở một khách vài nghìn người, người ngồi trong buổi kick-off hiếm khi là tất cả những người quyết dự án. Các vai thường gặp:

| Vai | Họ cần gì từ dự án | Họ chặn được gì | Câu FDE nên hỏi họ |
| --- | --- | --- | --- |
| Sponsor (người bỏ ngân sách, bảo vệ dự án trước ban lãnh đạo) | Kết quả kể được với cấp trên, không bất ngờ | Ngân sách, phạm vi, ngày go-live | "Ba tháng nữa, điều gì làm chị nói dự án này thành công?" |
| Người dùng (đơn vị nghiệp vụ, key user) | Bớt việc tay, không thêm việc kiểm | Nghiệm thu nghiệp vụ, mức dùng thật | "Hôm qua anh làm việc này thế nào, mất bao lâu?" |
| IT, vận hành | Không thêm việc trực đêm, không phá hệ thống khác | Máy chủ, mạng, cửa sổ bảo trì (CAB) | "Thay đổi trên máy chủ đi qua quy trình nào, mất bao lâu?" |
| Security | Không có lỗ hổng mới, dữ liệu không ra ngoài | Nối mạng, đánh giá an toàn, truy cập của nhà cung cấp | "Hệ thống mới phải qua những cổng nào trước khi dùng thật?" |
| Mua sắm, tài chính | Đúng quy trình, đúng ngân sách | Đơn hàng, thanh toán, duyệt nhà cung cấp | "Khoản cỡ này ai duyệt, buổi duyệt gần nhất khi nào?" |
| Pháp chế | Điều khoản dữ liệu, trách nhiệm | Hợp đồng, phụ lục xử lý dữ liệu | "Phụ lục này thường mất bao lâu ở phòng anh?" |

Lưới **influence/interest** (có tài liệu gọi là power/interest, ma trận Mendelow) xếp mỗi người theo hai câu hỏi tách bạch:
người này có làm dự án dừng lại được không (influence), và có theo dõi dự án, bị kết quả của nó tác động hằng ngày không
(interest). Mỗi ô có một cách làm việc khác nhau:

```mermaid
flowchart LR
    subgraph HI["Influence cao"]
        A["Interest thấp<br/>keep satisfied:<br/>gửi đúng thứ cần duyệt, sớm, gọn"]
        B["Interest cao<br/>manage closely:<br/>gặp đều, cùng quyết"]
    end
    subgraph LO["Influence thấp"]
        C["Interest thấp<br/>monitor:<br/>theo dõi, báo khi cần"]
        D["Interest cao<br/>keep informed:<br/>cập nhật đều, lắng nghe"]
    end
```

Ô dễ bị bỏ quên nhất là "influence cao, interest thấp": security, pháp chế, CAB, giám đốc chưa từng dự họp. Họ không hỏi
tiến độ, nên nhóm triển khai quên họ tới đúng lúc cần chữ ký. Ở Vận tải Bắc Nam, nhóm triển khai họp hằng tuần với Trưởng
phòng Kế toán (sponsor) và hai kế toán viên, rồi mất ba tuần ở cuối vì trưởng nhóm an toàn thông tin, người chưa từng được
mời họp, không ký cho máy chủ nối vào mạng có hệ thống kế toán.

Vài thói quen hiện trường:

- Vẽ bản đồ sau tuần khảo sát đầu và cập nhật hai tuần một lần: người đổi vị trí, nghỉ phép, đổi ưu tiên.
- Tìm "người gác cổng thầm lặng" bằng cách hỏi quy trình, không hỏi người: "trước khi máy chủ này phục vụ người dùng, nó
  phải qua những ai?".
- Ghi bản đồ ở chỗ nhóm triển khai đọc được, không gửi cho khách: xếp ai đó vào ô "monitor" là ghi chú làm việc, không phải
  nhận xét về người đó.

## 2. RACI và đường quyết định thật

RACI gán bốn vai cho mỗi **quyết định** (không phải mỗi việc vặt): `R` (Responsible) làm phần việc để quyết định được đưa
ra, `A` (Accountable) chịu trách nhiệm cuối cùng và có quyền nói "có" hay "không", `C` (Consulted) phải được hỏi ý kiến
trước, `I` (Informed) được báo sau. Ở khách enterprise, hai luật quan trọng nhất:

1. **Đúng một `A` cho mỗi quyết định.** "Ban chỉ đạo quyết" không phải một `A`: hỏi ban đó ai chốt. Hai người cùng là `A`
   thì không ai là `A`, và quyết định sẽ bị lật lại ở người thứ hai.
2. **`A` phải có quyền thật theo giấy tờ**, không theo chức danh hay theo người to tiếng nhất trong phòng. Nguồn quyền ở
   khách thường là: quyết định uỷ quyền, quy chế (an toàn thông tin, mua sắm, CAB), ngưỡng duyệt chi, điều lệ.

```mermaid
flowchart LR
    R["R: chuẩn bị<br/>(FDE, key user)"] --> C["C: hỏi ý kiến<br/>(tài chính, pháp chế, security)"]
    C --> A["A: một người quyết<br/>(có quyền theo giấy tờ)"]
    A -->|có / không, ngày| I["I: báo sau<br/>(người dùng, vận hành)"]
    A -.->|cần thêm thông tin| R
```

Ví dụ ở Vận tải Bắc Nam: quyết định "mở rộng sang phòng Thu hồi công nợ, phát sinh 180 triệu". Trưởng phòng Kế toán muốn
lắm nhưng không duyệt được; Kế toán trưởng phải được hỏi ý kiến vì là tiền (`C`) nhưng không phải người duyệt; quy chế
chi tiêu ghi khoản từ 100 tới 500 triệu do Phó Tổng giám đốc tài chính duyệt, nên đó là `A`. Nếu nhóm triển khai coi
Trưởng phòng Kế toán là `A` và bắt đầu làm, khoản chi sẽ bị chặn ở khâu thanh toán.

Những sai lầm hay gặp:

- `C` cho tất cả mọi người "cho chắc": quyết định nào cũng chờ mười ý kiến. Ai không thay đổi được quyết định thì là `I`.
- Người `A` đồng thời là `C`: vai đó vô nghĩa, và che mất việc chưa ai hỏi người cần hỏi.
- RACI viết một lần lúc kick-off rồi để đó. Khi người `A` nghỉ phép hai tuần trước go-live, phải biết ai được uỷ quyền.
- Đọc RACI của chính công ty bạn cũng quan trọng như của khách: ai ở công ty bạn được hứa ngày, được giảm giá, được nhận
  phí phát sinh?

## 3. Ôn nhanh: headline, memo và kể chuyện bằng số

Track Data Analyst đã dạy cách nhận yêu cầu mơ hồ, viết headline trước, cấu trúc SCQA (Situation, Complication, Question,
Answer), viết memo một trang và trình bày số cho người không kỹ thuật:
[DA 15: Stakeholder, storytelling và phỏng vấn](../../../data-analyst/modules/15-stakeholder-storytelling-interview/README.md).
Module này dùng lại các kỹ năng đó và thêm phần riêng của FDE: người đọc ở **phía khách**, có quyền chặn dự án; văn bản
thường kéo theo một quyết định có hạn (duyệt, ký, cho phép); và văn bản kỹ thuật (runbook, README bàn giao) được người
khác thực thi, không chỉ đọc.

Ba điều mang sang từ DA 15 mà các bài ở đây đều dùng: viết kết luận trước (BLUF, bottom line up front); mỗi con số kèm
nguồn và giới hạn; một văn bản xin đúng một quyết định.

## 4. Status update và RAG

Status update hằng tuần là thứ sponsor đọc nhiều nhất từ bạn, và thường đọc trên điện thoại. Một cấu trúc dùng được ở
hầu hết khách:

1. **Trạng thái và lý do chính**, một câu, có sự việc và con số ("Đỏ: mốc nạp dữ liệu trễ 6 ngày vì …").
2. **Đã xong** trong kỳ, mỗi việc một ngày.
3. **Rủi ro và vướng mắc đang mở**, mỗi cái có tên người xử lý và ngày.
4. **Ngân sách**: đã chi so với kế hoạch tới ngày báo cáo.
5. **Đề nghị**: một việc chỉ người nhận làm được, có hạn, và điều gì xảy ra nếu lỡ hạn.
6. **Tuần tới**: việc, người, ngày.

Màu RAG chỉ có ích khi **quy tắc viết trước** và hai người đọc cùng nhật ký ra cùng màu. Ví dụ quy tắc: mốc quá hạn hơn 7
ngày là đỏ, 1–7 ngày là vàng; rủi ro mức cao chưa có người phụ trách là đỏ; chi vượt kế hoạch trên 10% là đỏ. Màu một chiều
là màu xấu nhất trong các nguyên nhân của nó; màu tổng là màu xấu nhất của các chiều. Ghi luôn **driver**: mã việc, rủi ro
hay vướng mắc làm chiều đó không xanh.

```mermaid
flowchart TD
    L["Nhật ký dự án<br/>(mốc, rủi ro, vướng mắc, chi)"] --> F["Lọc sự kiện tới ngày báo cáo"]
    F --> S["Tiến độ: mốc quá hạn, vướng mắc mở"]
    F --> K["Rủi ro: mức cao còn mở"]
    F --> B["Ngân sách: chi so với kế hoạch"]
    S --> W["Màu tổng = màu xấu nhất"]
    K --> W
    B --> W
    W --> H["Câu đầu bản tin: màu + driver chính"]
```

Ba bệnh của RAG ở hiện trường:

- **Dưa hấu:** xanh bên ngoài, đỏ bên trong. Mỗi tuần "xanh, có vài khó khăn nhỏ" cho tới tuần trước go-live thì đỏ. Quy
  tắc viết trước và driver bắt buộc chữa bệnh này.
- **Vàng mãi:** vàng thành chỗ trốn, không ai hỏi gì. Mỗi màu vàng phải có driver, người và ngày thoát vàng.
- **Sợ đỏ:** đỏ không có nghĩa là nhóm làm kém; nó có nghĩa là cần người nhận giúp. Bản tin đỏ luôn kèm một đề nghị cụ thể.

Tần suất theo người đọc: sponsor mỗi tuần, ban chỉ đạo hai tuần hay mỗi mốc, người "keep satisfied" chỉ khi cần họ duyệt.
Đừng gửi cùng một bản tin cho mọi người.

## 5. Báo tin xấu và escalation

**Báo tin xấu ngay khi bạn biết và có ít nhất một phương án**, không đợi tới khi có giải pháp hoàn hảo. Người nhận cần thời
gian để xoay xở với cấp trên của họ; mỗi ngày chần chừ là một ngày họ mất. Cấu trúc:

1. Câu đầu: điều gì đã xảy ra và ngày mới (hay con số mới). Không mở bằng lời cảm ơn hay "có một số vấn đề phát sinh".
2. Nguyên nhân bằng sự việc, và nhận phần của mình. Nếu lỗi nằm trong sản phẩm của công ty bạn, nói vậy.
3. Ảnh hưởng bằng số: ai, bao nhiêu người, bao nhiêu ngày, bao nhiêu tiền.
4. Phương án, mỗi phương án có ngày và giá; phương án nhóm đề xuất và vì sao.
5. Quyết định cần người nhận đưa ra, trước một hạn có thật (lịch giữ chỗ hết hạn, buổi họp duyệt).
6. Việc nhóm đã bắt đầu làm.

**Escalation** là đưa một việc lên người có quyền hơn khi việc đó vượt quá quyền của những người đang xử lý. Nó không phải
là mách cấp trên, và làm đúng thì nó bảo vệ cả quan hệ.

```mermaid
flowchart TD
    P["Vấn đề vượt quyền của người đang xử lý"] --> T["Nói thẳng với người liên quan trước<br/>(kể cả khi đó là sponsor)"]
    T --> O{"Giải quyết được<br/>ở mức này?"}
    O -->|có| D["Ghi lại quyết định, báo người cần biết"]
    O -->|không| N["Báo người đó là sẽ escalate, và lên ai"]
    N --> M["Ghi chú escalation cho quản lý của bạn<br/>(account lead): dữ kiện, điều đã nói, rủi ro, việc cần, hạn"]
    M --> C["Quản lý hai phía nói chuyện với nhau"]
```

Luật của escalation ở khách:

- **Không vòng qua người ta.** Báo người liên quan trước rằng bạn sẽ đưa việc lên ai. Vòng qua sponsor để báo thẳng giám
  đốc của khách gần như luôn làm mất sponsor.
- **Đi lên phía mình trước.** FDE escalate lên quản lý tài khoản hay quản lý dự án của công ty mình; quản lý hai phía nói
  với nhau. FDE không tự xin gặp giám đốc của khách.
- **Ghi chú escalation đủ để người nhận hành động mà không phải hỏi lại:** tình huống, điều bạn đã nói và với ai, rủi ro,
  việc bạn cần họ làm, hạn.
- **Các kiểm soát an toàn không phải thứ để thương lượng ở mức dự án.** Khi sponsor muốn bỏ một bước bảo mật để kịp ngày,
  tách mục tiêu thật của họ (một buổi trình diễn, một báo cáo lên trên) khỏi giải pháp họ nghĩ ra, và tìm cách đạt mục
  tiêu đó mà không đi tắt. "Tôi chịu trách nhiệm" chỉ có nghĩa khi quy chế cho người đó quyền nhận trách nhiệm ấy.

## 6. Technical writing ở hiện trường: design doc, runbook, README bàn giao, exec summary, demo

Văn bản của FDE có bốn loại người đọc khác nhau, nên có bốn dạng khác nhau:

| Tài liệu | Người đọc | Câu hỏi nó trả lời | Thước đo tốt |
| --- | --- | --- | --- |
| Design doc | Kỹ sư phía khách và công ty bạn | Làm gì, không làm gì, vì sao chọn cách này | Người phản biện tìm thấy giả định để cãi |
| Runbook | Người trực của khách, lúc có sự cố | Làm gì, theo thứ tự nào, khi nào dừng | Người khác làm đúng từng chữ thì hệ thống chạy lại |
| README bàn giao | Đội vận hành nhận hệ thống | Cái gì chạy ở đâu, ai sở hữu, làm sao kiểm, đã biết lỗi gì | Đội mới vận hành được mà không cần gọi bạn |
| Exec summary | Lãnh đạo khách | Kết quả là gì, cần quyết gì, trước khi nào | Đọc một trang, hai phút, quyết được |

**Design doc** ngắn: bối cảnh, mục tiêu và **không phải mục tiêu**, các phương án đã cân nhắc kèm lý do loại, quyết định,
rủi ro, cách kiểm. Phần "không phải mục tiêu" và "phương án bị loại" là phần khách cần nhất khi sáu tháng sau có người hỏi
"sao không làm X?".

**Runbook chạy được** là runbook đã được chạy thử bởi một người (hay một bộ chấm) chỉ làm đúng những gì viết. Những chỗ
hay hỏng:

- Mỗi khối lệnh dựa vào biến hay thư mục của khối trước; người trực mở terminal mới giữa chừng là hỏng.
- "Đợi một chút" hay `sleep 10` thay cho vòng chờ có điều kiện và có giới hạn; máy khách chậm hơn máy bạn.
- Chờ tới khi container "running" thay vì tới khi dịch vụ bên trong nhận việc.
- Không kiểm đầu vào trước khi phá huỷ (bản backup đúng sha256 chưa? database có còn dữ liệu không?).
- Kết thúc ở "lệnh cuối không báo lỗi" thay vì một phép kiểm như người dùng thấy.
- Thiếu phần chữ: dùng khi nào, **không** dùng khi nào, ai chạy, mất bao lâu, mất dữ liệu gì, nếu một bước lỗi thì làm gì.

Ở Vận tải Bắc Nam, runbook khôi phục có bước "chạy lại job đối soát cho các ngày bị mất". Nó đúng trên máy nhóm triển
khai; trên máy khách, job cần biến môi trường đặt ở một bước trước, trong một phiên khác, và người trực chạy nó ra kết quả
rỗng mà không báo lỗi. Từ đó nhóm chạy mọi runbook bằng một script lấy từng khối lệnh ra, mỗi khối một phiên mới.

**README bàn giao** gồm: hệ thống làm gì và không làm gì; thành phần chạy ở đâu; ai sở hữu từng phần phía khách; cách kiểm
hệ thống khoẻ; secret nằm ở đâu và ai giữ (không ghi chính secret); runbook nào cho sự cố nào; lỗi đã biết và cách vòng;
người liên hệ phía nhà cung cấp và hạn hỗ trợ.

**Exec summary** một trang theo BLUF: kết luận và đề nghị ở đoạn đầu; kết quả có số, mỗi số kèm nguồn và giới hạn; điều
chưa làm được và sự cố, nói thẳng; quyết định cần, hạn, hậu quả nếu lỡ hạn. Không thuật ngữ trần.

**Demo** cho khách là một văn bản nói. Demo workflow của chính họ (dữ liệu giống của họ, câu hỏi họ đã hỏi trong khảo sát),
không demo danh sách tính năng. Có kịch bản, có dữ liệu chuẩn bị trước, có đường lùi (bản ghi màn hình) khi mạng hay
model chậm. Không demo trên hệ thống production hay dữ liệu thật ngoài môi trường được phép; nếu cần trình diễn trước khi
hệ thống được phép chạy thật, dùng máy demo riêng với dữ liệu đã che. Kết thúc demo bằng câu hỏi cho khách, không bằng
"còn câu hỏi nào không?".

## 7. Product feedback loop: bằng chứng, ưu tiên, đóng vòng

FDE thấy sản phẩm hỏng ở nhiều khách cùng lúc. Giá trị của vai trò nằm ở việc biến những gì thấy được thành thay đổi của
sản phẩm, rồi báo lại cho khách.

```mermaid
flowchart LR
    T["Ticket, ghi chú hiện trường"] --> G["Gom theo nguyên nhân<br/>phía sản phẩm"]
    G --> E["Đếm: số khách, số ticket,<br/>mức chặn việc, tín hiệu mất khách"]
    E --> P["Đề xuất có chỉ số đo"]
    P --> R["Nhóm sản phẩm xếp lịch"]
    R --> C["Đóng vòng: báo khách<br/>đã nhận, ngày có bản sửa"]
    C --> M["Đo lại ở khách"]
    M --> T
```

- **Gom theo nguyên nhân, không theo câu chữ.** "Không tìm thấy thông tin" ở hai ticket có thể là hai lỗi khác nhau; ghi
  nguyên nhân sau khi đọc hết ticket và, khi cần, hỏi lại khách.
- **Bằng chứng là mã ticket và con số**, không phải "nhiều khách phàn nàn". Ghi: bao nhiêu ticket, bao nhiêu khách, ticket
  nào minh hoạ rõ nhất, khách đang trả giá bằng gì (giờ công, việc bị chặn, hợp đồng có nguy cơ không gia hạn).
- **Xếp ưu tiên bằng các câu hỏi bảo vệ được:** bao nhiêu khách bị ảnh hưởng; vấn đề chặn hẳn công việc mà không có cách
  vòng, có cách vòng, hay chỉ gây phiền; có tín hiệu mất khách không. Vấn đề ồn nhất (nhiều ticket nhất, người gửi chức
  vụ cao nhất) chưa chắc đứng đầu.
- **Đề xuất kèm chỉ số** để biết bản sửa có hiệu quả ở khách (tỉ lệ tài liệu nạp lỗi, p95 thời gian trả lời), không chỉ
  "đã phát hành".
- **Đóng vòng** là một việc có người làm và có ngày: trả lời từng ticket rằng nhóm sản phẩm đã nhận đề xuất, gửi ngày phát
  hành cho đúng những khách bị ảnh hưởng, đo lại sau khi cài. Khách nhận được câu trả lời "chưa sửa, sửa vào quý sau" tin
  bạn hơn khách không nhận được gì.

Ở Vận tải Bắc Nam, 11 ticket "đối soát sai" trong một quý hoá ra có ba nguyên nhân: hoá đơn có hai trang, mã tuyến viết
tắt khác nhau giữa các chi nhánh, và một chi nhánh nhập sai ngày. Chỉ nguyên nhân đầu thuộc về sản phẩm; hai nguyên nhân
sau là việc của quy trình phía khách, và FDE báo chúng cho khách thay vì cho nhóm sản phẩm.

Những điều không làm:

- Không hứa với khách ngày sửa mà nhóm sản phẩm chưa nhận.
- Không chuyển ticket thô cho nhóm sản phẩm mà không gom, không đếm.
- Không để khách nghe về bản sửa từ ghi chú phát hành trước khi nghe từ bạn.

## 8. Tài liệu tham khảo

- Roadmap: [roadmap.sh: Forward Deployed Engineer](https://roadmap.sh/forward-deployed-engineer).
- Stakeholder và RACI: [Wikipedia: Stakeholder analysis](https://en.wikipedia.org/wiki/Stakeholder_analysis);
  [Wikipedia: Responsibility assignment matrix](https://en.wikipedia.org/wiki/Responsibility_assignment_matrix).
- Status và viết: [Wikipedia: Traffic light rating system](https://en.wikipedia.org/wiki/Traffic_light_rating_system);
  [Wikipedia: BLUF (communication)](https://en.wikipedia.org/wiki/BLUF_(communication));
  [Google developer documentation style guide](https://developers.google.com/style);
  [Diátaxis: a systematic approach to technical documentation](https://diataxis.fr/);
  Malte Ubl, [Design Docs at Google](https://www.industrialempathy.com/posts/design-docs-at-google/).
- Sự cố, runbook, escalation: [Google SRE Book: Managing Incidents](https://sre.google/sre-book/managing-incidents/);
  [Google SRE Workbook: On-Call](https://sre.google/workbook/on-call/);
  [PagerDuty Incident Response Documentation](https://response.pagerduty.com/).
- Phản hồi từ khách: Rob Fitzpatrick, *The Mom Test* (2013), về hỏi khách để lấy sự việc thay vì ý kiến.
- Track khác: [DA 15: Stakeholder, storytelling và phỏng vấn](../../../data-analyst/modules/15-stakeholder-storytelling-interview/README.md).
- Track này: module 09 (backup, restore, nâng cấp ở bệnh viện), module 11 (discovery, ràng buộc ẩn), module 13 (ROI, tờ
  trình cho CFO), [README sản phẩm quillo](../../product/README.md) (mục "Backup và restore"), `setup/fde/SOFT-SKILLS.md`
  (cách judge chấm).
