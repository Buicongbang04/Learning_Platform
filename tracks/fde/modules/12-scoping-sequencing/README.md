# Scoping, sequencing và trade-off

Discovery cho bạn một danh sách yêu cầu có nguồn. Khách thì cần một câu trả lời khác: làm gì, theo thứ tự nào, bao giờ
xong, và thế nào thì coi là xong. Trả lời sai câu nào cũng đắt. Phạm vi mơ hồ thì tới ngày nghiệm thu hai bên cãi nhau
về chữ "chính xác". Thứ tự sai thì tuần thứ ba mới biết SSO của khách không cấp claim nhóm. Lịch một ngày đơn thì một
nửa số lần trễ. Không có quy trình change request thì mỗi email "thêm cái này nhé" lặng lẽ ăn vào buffer của cả dự án.

Module này dạy phần việc đó như FDE làm ở hiện trường: chia giai đoạn pilot → production có tiêu chí thoát, sắp việc theo
rủi ro và phụ thuộc, ước lượng có khoảng bằng Monte Carlo, viết MoSCoW và phần kỹ thuật của SOW, nói "không" với số liệu,
và xử lý change request. Ví dụ trong phần lý thuyết là một bệnh viện hư cấu chạy pilot quillo; bài tập dùng một khách
hư cấu khác (Khối Pháp chế của một ngân hàng), để ví dụ không thành đáp án. Hai bài code viết công cụ ước lượng và sắp
việc; các bài tài liệu chấm phần cấu trúc bằng test, phần lập luận bằng LLM-judge local như module 11.

Sau module này bạn sẽ:

- Viết phạm vi kỹ thuật có trong/ngoài phạm vi, giả định, việc của khách kèm hạn, và tiêu chí nghiệm thu đo được trên tín
  hiệu có thật của sản phẩm.
- Chia pilot → production thành giai đoạn, mỗi giai đoạn chứng minh một điều và có tiêu chí thoát, người quyết, đường lui.
- Sắp việc theo phụ thuộc và rủi ro; tìm đường găng; ước lượng ba điểm và báo P50/P80/P90 thay vì một ngày đơn.
- Dùng MoSCoW và tam giác scope/speed/quality để nói "không" kèm phương án, và viết change request khi scope trôi.

## 0. Cài đặt

Bài basic 01 và 02 chỉ cần `uv` (`numpy`, `pyyaml` đã có trong môi trường của repo). Bài có phần lập luận (basic 03,
intermediate 01 và 02) cần **Ollama chạy trên máy host** với model `qwen2.5:3b` cho LLM-judge của `fdesoft`. Không có
Ollama thì test judge **skip** kèm lệnh cài, phần chấm xác định vẫn chạy.

| Thứ | Phiên bản đã kiểm | Lệnh | Kiểm |
| --- | --- | --- | --- |
| Ollama | 0.13.5 | Theo hướng dẫn chính thức của Ollama cho hệ điều hành của bạn, rồi `ollama serve` | `curl -s localhost:11434/api/tags` |
| Model | `qwen2.5:3b` (~1,9 GB) | `ollama pull qwen2.5:3b` | Danh sách ở lệnh trên có `qwen2.5:3b` |

Không có bước tải tay nên không cần checksum riêng: `ollama pull` tự kiểm digest sha256 của từng lớp model. Đổi model,
đặt `OLLAMA_HOST`, số đo và cách judge chấm: `setup/fde/SOFT-SKILLS.md`. Gỡ: `ollama rm qwen2.5:3b`.

## 1. Technical scoping: từ danh sách yêu cầu tới phạm vi

Scoping không phải là chọn bớt yêu cầu cho vừa lịch. Nó là việc viết ra **ranh giới** mà hai bên cùng ký: cái gì nằm
trong, cái gì nằm ngoài, điều gì được giả định đúng, và khách phải làm gì để phần của FDE chạy được. Một phạm vi kỹ thuật
dùng được có năm phần:

| Phần | Câu hỏi | Ví dụ hỏng | Ví dụ dùng được |
| --- | --- | --- | --- |
| Trong phạm vi | Làm ra cái gì, cho ai, trên dữ liệu nào? | "Trợ lý AI cho Khối Pháp chế" | "Hỏi đáp có trích dẫn trên 2.400 phác đồ điều trị dạng HTML xuất từ cổng nội bộ, cho 30 điều dưỡng trưởng" |
| Ngoài phạm vi | Cái gì người ta dễ tưởng là có? | Bỏ trống | "Đọc bệnh án; tích hợp với HIS; ứng dụng di động; vận hành sau 15/04" |
| Giả định | Điều gì đúng thì ước lượng mới đúng? | "Hạ tầng sẵn sàng" | "VM 16 vCPU, 64 GB RAM, không GPU, bàn giao trước 28/12" |
| Việc của khách | Ai bên khách làm gì, trước ngày nào? | "Khách hỗ trợ khi cần" | "Phòng CNTT mở cổng từ VLAN lâm sàng tới máy chủ pilot trước 10/03" |
| Nghiệm thu | Đo cái gì, ngưỡng nào, bằng cách nào? | "Trả lời chính xác, nhanh" | "`clause_recall` ≥ 0,85 trên bộ 60 câu do Phòng Điều dưỡng viết, lần thấp nhất trong 2 lần chạy" |

Ba thói quen của FDE khi scoping:

- **Ngoài phạm vi quan trọng ngang trong phạm vi.** Phần lớn tranh cãi cuối dự án đến từ thứ không ai viết là "không làm".
  Ghi cả những thứ khách đã nhắc rồi bỏ qua.
- **Việc của khách có tên người và ngày.** Đường găng của pilot thường đi qua một việc của khách: mở firewall, tạo tài
  khoản dịch vụ, gửi bộ câu hỏi có nhãn. Không có hạn thì không có cách nói "lịch trễ vì việc này".
- **Mỗi yêu cầu trong phạm vi truy được về discovery.** Hạng mục không có nguồn (module 11) là giả định của FDE, và phải
  ghi như vậy.

Trên tài liệu, phạm vi là danh sách. Trong đầu người viết, nó là một đồ thị việc có phụ thuộc. Mục 3 và 4 biến đồ thị đó
thành thứ tự và lịch.

## 2. Pilot → production: giai đoạn và tiêu chí thoát

Pilot chứng minh một giả thuyết hẹp (trên dữ liệu này, cho nhóm người này, chất lượng đủ dùng) bằng ít công nhất. Production
cần nhiều điều pilot không chứng minh: tải thật, phân quyền nhiều nhóm, kiểm thử bảo mật, khách tự vận hành, khôi phục
khi hỏng. Kế hoạch đi từ pilot tới production vì vậy chia theo **điều cần chứng minh**, không theo tháng.

```mermaid
flowchart LR
  P["Pilot<br/>20 người, 1 khối<br/>chứng minh: chất lượng đủ dùng"] -->|cổng 1| L["Mở rộng có giới hạn<br/>cả khối, đủ văn bản<br/>chứng minh: tải, dữ liệu khó"]
  L -->|cổng 2| C["Production có kiểm soát<br/>thêm khối theo tuần<br/>chứng minh: phân quyền, vận hành"]
  C -->|cổng 3| H["Bàn giao<br/>khách vận hành<br/>FDE hypercare 2 tuần"]
  L -.->|tiêu chí trượt 2 lần| P
  C -.->|rò rỉ quyền| L
```

Mỗi cổng có bốn thứ:

1. **Tiêu chí thoát** đo được: chỉ số, ngưỡng số, nguồn đo có thật. Với quillo: chỉ số eval (`citation_precision`,
   `correct_refusal_rate`), `/metrics` (`quillo_ask_seconds`, `quillo_model_up`), `/healthz`, diễn tập `ops/restore.sh`,
   báo cáo kiểm thử của bên bảo mật.
2. **Người quyết:** thường là sponsor; từ cổng mở cho người ngoài nhóm pilot thì cần thêm người của bảo mật và vận hành.
3. **Tài liệu căn cứ** gửi trước buổi họp, để buổi họp là quyết định chứ không phải trình bày.
4. **Đường lui:** trượt thì kéo dài bao lâu, lùi về đâu, đổi phạm vi thế nào. Không có đường lui thì cổng chỉ là thủ tục.

Hai lỗi hay gặp. Tiêu chí kiểu "người dùng hài lòng" không đo được, nên tới cổng nó thành cuộc tranh luận. Và việc có
thời gian chờ dài ngoài tay FDE (mua GPU 8–10 tuần, lịch kiểm thử bảo mật của khách) được khởi động khi "chắc chắn cần", tức
là quá muộn. Hồ sơ mua GPU nên được chuẩn bị song song với bài thử tải, dù có thể không dùng tới.

## 3. Sequencing theo rủi ro và phụ thuộc

Thứ tự việc có hai luật cứng và một luật mềm. Luật cứng: việc chỉ bắt đầu khi phụ thuộc của nó xong, và kế hoạch không
được có chu trình ("SSO chờ nghiệm thu, nghiệm thu chờ SSO" là dấu hiệu hai người viết hai phần kế hoạch mà không đọc
nhau). Luật mềm: trong những việc đã sẵn sàng, làm việc **rủi ro cao nhất** trước. Rủi ro ở đây là "nếu hỏng thì pilot
dừng hoặc phải đổi kiến trúc", không phải "khó làm".

Lý do rất thực dụng: rủi ro gỡ sớm thì còn thời gian đổi hướng. SSO với hệ thống danh tính của khách, quyền đọc dữ liệu,
máy chủ có chịu tải không, định dạng tài liệu lạ: mỗi thứ có thể làm cả lịch vô nghĩa, và mỗi thứ rẻ nhất khi biết sớm.
Việc khách thấy rõ giá trị (giao diện, xuất Word) an toàn để sau, và dùng để phân định các việc cùng mức rủi ro.

```mermaid
flowchart LR
  A["Cài đặt<br/>m = 2"] --> B["Kết nối LDAP bệnh viện<br/>m = 4, rủi ro 5"]
  B --> C["Phân quyền theo khoa<br/>m = 2"]
  C --> D["Tập huấn<br/>m = 1"]
  A --> E["Nạp phác đồ<br/>m = 3"]
  E --> F["Bộ câu hỏi đánh giá<br/>m = 2"]
  D --> G["Dùng thử ở 3 khoa<br/>m = 5"]
  F --> G
  A --> H["Backup<br/>m = 1"]
  classDef crit stroke-width:3px
  class A,B,C,D,G crit
```

**Đường găng** là chuỗi phụ thuộc dài nhất; mọi ngày trễ trên nó là một ngày trễ của cả dự án. Sơ đồ là pilot hỏi đáp
phác đồ ở một bệnh viện hư cấu. Theo `m` (khả năng cao nhất), đường găng là cài đặt → LDAP → phân quyền → tập huấn → dùng
thử, dài 14 ngày. Nhánh nạp phác đồ và bộ câu hỏi dài 12 ngày, chỉ kém hai ngày. Hai nhánh sát nhau như vậy nghĩa là chỉ cần nhánh thứ hai trễ một chút, nó thành đường găng mới.
Đó là lý do mục 4 không tin vào một con số tính theo `m`.

Bài basic 02 viết luật sắp việc thành mã (Kahn với hàng đợi ưu tiên theo rủi ro rồi giá trị) và báo chu trình đúng tên
việc. Luật đó tham lam: nó không tự kéo một việc rủi ro thấp lên sớm chỉ vì việc đó mở khoá một việc rủi ro cao. Người lập
kế hoạch nhìn kết quả, nâng rủi ro của việc mở khoá, và ghi lý do.

## 4. Ước lượng ba điểm và Monte Carlo

Hỏi người làm "mất bao lâu" thì nhận được con số khả năng cao nhất, và con số đó lạc quan: việc phần mềm trễ dễ hơn sớm
(đuôi phải dài), và cộng các con số khả năng cao nhất bỏ qua chuyện nhánh song song phải chờ nhánh chậm nhất. Ước lượng
ba điểm hỏi ba con số: lạc quan `o`, khả năng cao nhất `m`, bi quan `p`.

Hai phân phối hay dùng cho một việc:

- **PERT-beta**, trung bình $$\mu = \frac{o + 4m + p}{6}$$ và độ lệch chuẩn xấp xỉ $$\sigma \approx \frac{p - o}{6}$$.
  Phổ biến trong quản lý dự án; đuôi mỏng.
- **Tam giác**, trung bình $$\frac{o + m + p}{3}$$, hàm ngược CDF có công thức đóng nên ai cũng viết lại được. Với cùng ba
  điểm, nó thận trọng hơn PERT-beta.

Cộng trung bình của từng việc trên đường găng vẫn sai, vì đường găng đổi theo từng lần "chơi". **Monte Carlo** giải quyết
bằng cách chơi nhiều lần: mỗi lần lấy ngẫu nhiên thời gian của mọi việc, tính lại đường dài nhất qua đồ thị phụ thuộc,
ghi tổng. Sau 20.000 lần, P80 là con số mà 80% số lần xong trước nó.

```mermaid
flowchart LR
  S["seed cố định<br/>u = rng.random((T, n))"] --> D["Thời gian mỗi việc<br/>hàm ngược CDF tam giác"]
  D --> F["Mỗi mẫu: finish = max(finish của deps) + thời gian"]
  F --> T["Tổng = max(finish)<br/>n mẫu"]
  T --> P["P50, P80, P90<br/>percentile tuyến tính"]
```

Với kế hoạch bệnh viện ở mục 3, ba điểm `(o, m, p)` là: cài đặt (1, 2, 3), LDAP (2, 4, 9), phân quyền (1, 2, 4), tập
huấn (1, 1, 2), nạp phác đồ (2, 3, 6), bộ câu hỏi (1, 2, 5), dùng thử (4, 5, 8), backup (1, 1, 2). Đường găng theo `m` là 14
ngày, nhưng mô phỏng (seed 2026, 20.000 mẫu) cho P50 khoảng 16,3 và P80 khoảng 17,9; xác suất xong trong 14 ngày chỉ
khoảng 8%. Khoảng chênh đó là "merge bias": hai nhánh song song gặp nhau thì ngày gặp là ngày của nhánh
chậm hơn, và với đuôi phải dài, nhánh chậm hơn thường chậm hơn `m` của nó.

Cách dùng con số với khách:

- **Hứa theo P80**, lập kế hoạch nội bộ theo P50. Khoảng giữa P50 và P80 là buffer của dự án, không phải của từng việc.
- **Seed cố định** để con số tái lập được: hôm nay báo P80 là 17,94 thì người khác chạy lại cũng ra 17,94. Đó là điều kiện
  để change request (mục 7) có sức nặng. Quy tắc đầy đủ, từng bước, nằm trong README của bài basic 01; bài intermediate 02
  và milestone m12 chấm lại con số của bạn bằng đúng quy tắc đó.
- **Biết con số không tính gì.** Mô phỏng này coi mọi việc không phụ thuộc nhau là chạy song song, tức số người làm không
  giới hạn. Với đội hai người, đó là giả định lạc quan; nói nó ra cùng con số.
- **Thêm người không giảm tuyến tính** (luật Brooks): người mới cần làm quen, người cũ mất thời gian hướng dẫn, và việc
  trên đường găng thường không chia nhỏ được.

## 5. Scope, speed, quality, MoSCoW và nói "không"

Tam giác dự án: phạm vi, thời gian, chất lượng, với nguồn lực là cạnh thứ tư. Khi khách đòi thêm phạm vi mà giữ ngày, một
góc khác phải đổi. Câu hỏi của FDE không phải là "làm được không" mà là "đổi góc nào, và ai quyết". Góc nguy hiểm nhất là
chất lượng, vì nó đổi được mà không ai nói ra: bỏ eval, bỏ thử tải, bỏ kiểm thử bảo mật để kịp ngày. FDE không đổi góc đó
ngầm; nếu nó phải đổi thì viết ra và để sponsor ký.

**MoSCoW** chia phạm vi thành bốn nhóm:

| Nhóm | Nghĩa ở pilot | Kiểm |
| --- | --- | --- |
| Must | Thiếu nó thì pilot không có nghĩa hoặc không được phép chạy | Có câu trong quy định, hợp đồng hay tiêu chí nghiệm thu; mọi thứ nó phụ thuộc cũng là must |
| Should | Quan trọng, có cách tạm nếu thiếu | Dùng phần dự phòng nếu còn |
| Could | Có thì tốt | Chỉ làm khi should đã xong |
| Won't (lần này) | Đã cân nhắc và quyết không làm | Có lý do sponsor đọc được và điều kiện để bàn lại |

Quy tắc thực hành: tổng ước lượng của must **không lấp kín** năng lực. DSDM khuyên must không quá khoảng 60% công sức;
ở pilot tại chỗ khách, phần trống là dự phòng cho những việc chắc chắn xảy ra (chờ mở mạng, chờ duyệt, sửa sau lần chạy
thử đầu). Must đóng theo phụ thuộc: một việc must mà chờ một việc should thì không phải must thật.

**Nói "không"** là nói "không, vì…, thay vào đó…". Ba phần đều cần:

- Lý do bằng con số hoặc ràng buộc khách đã đồng ý (P80, năng lực, quy định), không bằng cảm giác.
- Điều làm thay rẻ hơn, phục vụ cùng nhu cầu (một trang tra cứu nhanh mở sẵn trên máy trạm của khoa thay cho ứng dụng di động).
- Điều kiện để bàn lại (sau nghiệm thu, khi có số đo lượt dùng). Won't không phải never.

Nói "không" sớm và bằng văn bản rẻ hơn nhiều so với nói "có" rồi trễ. Lời "có" không có số đi kèm là lời hứa của cả công
ty, không chỉ của FDE.

## 6. SOW phần kỹ thuật và tiêu chí nghiệm thu đo được

SOW (statement of work) là phần hợp đồng mô tả việc. Phần thương mại (giá, điều khoản thanh toán) không thuộc FDE. Phần
kỹ thuật thì FDE viết, vì chỉ FDE biết điều gì đo được và cái gì có thể hỏng. Nó gồm phạm vi ở mục 1, môi trường, dữ liệu
nằm đâu và ai đọc được, việc của khách, và quan trọng nhất là **tiêu chí nghiệm thu**.

Một tiêu chí nghiệm thu dùng được có năm thành phần: chỉ số theo cách khách hiểu, tín hiệu đo có thật, ngưỡng số và
chiều so, cách đo (dữ liệu nào, bao lâu, bao nhiêu lần, lấy lần nào), và người chạy.

| Lời khách (bệnh viện hư cấu) | Tiêu chí | Tín hiệu quillo | Cách đo |
| --- | --- | --- | --- |
| "Hỏi liều thuốc nào thì phải ra đúng đoạn phác đồ đó, ít nhất 85% số lần" | Tỉ lệ tìm ra đúng đoạn ≥ 0,85 | `clause_recall` | eval trên bộ câu có nhãn, 2 lần, lấy lần thấp nhất |
| "Có trong phác đồ mà nó bảo không biết thì điều dưỡng bỏ dùng" | Từ chối sai ≤ 0,10 trên câu có căn cứ | `false_refusal_rate` | eval, câu có nhãn |
| "Ca đêm cần trả lời trong 15 giây, 9 trên 10 lần" | P90 thời gian trả lời ≤ 15 giây | `quillo_ask_seconds` (histogram trên `/metrics`) | scrape mỗi 60 s trong 7 đêm trực |
| "Model không được tắt giữa ca" | Tỉ lệ lần scrape model sẵn sàng ≥ 0,995 | `quillo_model_up` | scrape mỗi 60 s, 24 giờ trong 7 ngày |
| "Đủ cả 2.400 phác đồ" | Số tài liệu đã nạp ≥ 2.400 | `quillo_documents` | đọc `/metrics` sau lần nạp cuối |

Chỉ số eval là của module 09 (bài basic 01); `/metrics` và `/healthz` là của sản phẩm (`tracks/fde/product/README.md`).
Ba chỗ hay hỏng:

- **Ngưỡng lỏng hơn lời khách.** Khách nói 9/10 mà SOW ghi 0,85 thì buổi nghiệm thu thành buổi giải thích.
- **Đo một lần trong buổi demo.** P95 chỉ có nghĩa trên nhiều ngày dùng thật; một lần bấm giờ là giai thoại.
- **Không có đường "khi không đạt".** Ghi trước: trượt thì bao nhiêu ngày sửa, đo lại thế nào, trượt lần hai thì ai quyết
  dừng hay đổi phạm vi; ai ký biên bản và trong bao nhiêu ngày.

## 7. Change request khi scope trôi

Scope trôi hiếm khi đến bằng một yêu cầu lớn. Nó đến bằng email "tiện thể…", câu nói trong buổi demo, hay một chuyên viên
nhắn trực tiếp kỹ sư. Mỗi lần nhận một chút, cả dự án mất buffer mà không ai quyết. Change request đổi chuyện đó thành một
quyết định có giá.

```mermaid
sequenceDiagram
  participant K as Sponsor
  participant F as FDE
  participant E as estimate.py
  K->>F: "Thêm hỏi bằng giọng nói cho ca đêm trong pilot"
  F->>F: Ghi nhận, chưa hứa; xác định quy mô vấn đề
  F->>E: Kế hoạch hiện tại và từng phương án
  E-->>F: P50/P80/P90 (seed cố định)
  F->>K: Change request: tác động, ≥2 phương án, đề xuất, hạn quyết định, mặc định khi quá hạn
  K-->>F: Chọn phương án (bằng văn bản)
  F->>F: Cập nhật phạm vi, kế hoạch, tiêu chí nghiệm thu
```

Một change request tốt gồm:

1. **Yêu cầu và quy mô vấn đề:** ai yêu cầu, ngày nào, vấn đề lớn cỡ nào (bao nhiêu lượt hỏi, bao nhiêu người bị ảnh hưởng).
2. **Tác động** tính bằng **cùng cách** đã dùng cho kế hoạch: P80 hiện tại so với P80 của từng phương án. Con số tái lập
   được (seed cố định) thì không ai cãi được về số, chỉ còn bàn về lựa chọn.
3. **Ít nhất hai phương án**, mỗi phương án đổi một góc: làm đủ và dời ngày; dời yêu cầu sang giai đoạn sau; thu nhỏ yêu cầu
   sao cho phần lớn giá trị đến sớm. Phương án thu nhỏ thường thắng khi việc thêm nằm ngoài đường găng.
4. **Điều con số không tính tới** (số người làm, việc của khách có thể trễ) và hệ quả của nó.
5. **Đề xuất**, **người quyết** theo hợp đồng, **hạn quyết định**, và **mặc định khi quá hạn**. Không có mặc định thì change
   request nằm trong hộp thư tới tận ngày nghiệm thu, trong khi đội vừa làm vừa đoán.

Khi khách chọn, cập nhật cả ba thứ: phạm vi (MoSCoW), kế hoạch (ước lượng), và tiêu chí nghiệm thu (thêm câu eval cho
phần mới chẳng hạn). Thay đổi chỉ nằm trong email là thay đổi sẽ bị quên.

## 8. Tài liệu tham khảo

- Roadmap: [roadmap.sh: Forward Deployed Engineer](https://roadmap.sh/forward-deployed-engineer).
- Ước lượng: [Wikipedia: Three-point estimation](https://en.wikipedia.org/wiki/Three-point_estimation);
  [Wikipedia: Program evaluation and review technique](https://en.wikipedia.org/wiki/Program_evaluation_and_review_technique);
  [Wikipedia: Triangular distribution](https://en.wikipedia.org/wiki/Triangular_distribution); Steve McConnell,
  *Software Estimation: Demystifying the Black Art* (Microsoft Press, 2006).
- Đường găng và thứ tự: [Wikipedia: Critical path method](https://en.wikipedia.org/wiki/Critical_path_method);
  [Wikipedia: Topological sorting](https://en.wikipedia.org/wiki/Topological_sorting) (thuật toán Kahn).
- Monte Carlo trong numpy: [NumPy: Random Generator](https://numpy.org/doc/stable/reference/random/generator.html);
  [NumPy: numpy.percentile](https://numpy.org/doc/stable/reference/generated/numpy.percentile.html).
- Ưu tiên và trade-off: [Wikipedia: MoSCoW method](https://en.wikipedia.org/wiki/MoSCoW_method);
  [Wikipedia: Project management triangle](https://en.wikipedia.org/wiki/Project_management_triangle);
  [Wikipedia: Brooks's law](https://en.wikipedia.org/wiki/Brooks%27s_law);
  [Basecamp: Shape Up](https://basecamp.com/shapeup) (cố định thời gian, co giãn phạm vi).
- Track này: module 09 (chỉ số eval), `tracks/fde/product/README.md` (`/metrics`, `/healthz`, `ops/`),
  `setup/fde/SOFT-SKILLS.md` (cách judge chấm).
