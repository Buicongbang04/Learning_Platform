# Discovery và requirements gathering

Khách gọi FDE tới với một câu như "chúng tôi cần một chatbot AI chấm duyệt hồ sơ". Câu đó gần như không bao giờ là yêu
cầu. Nó là giải pháp khách tự nghĩ ra cho một vấn đề họ chưa nói, trong một workflow họ chưa vẽ, dưới những ràng buộc họ
quên kể vì chúng hiển nhiên với họ: máy chủ nào cũng phải qua hội đồng kiến trúc họp mỗi quý, nhật ký máy móc thuộc về
nhà sản xuất thiết bị, quản đốc ca đêm không đọc email. Discovery là việc tìm ra những điều đó **trước** khi viết dòng
mã đầu tiên, và viết chúng ra thành tài liệu mà khách đọc rồi gật đầu.

Module này là module đầu của trụ "làm việc với khách". Mọi bài nộp một tài liệu thật, có frontmatter: phần cấu trúc chấm
bằng test, phần lập luận chấm bằng LLM-judge local. Ở bài intermediate 01, khách là một LLM local đóng vai, có những yêu
cầu chỉ nói ra khi được hỏi đúng.

Sau module này bạn sẽ:

- Dẫn một buổi phỏng vấn discovery bằng câu hỏi mở về việc đã xảy ra, đào sâu bằng "5 whys", nhận ra và tránh câu hỏi
  dẫn dắt.
- Lên kế hoạch quan sát workflow thật (shadowing, artefact) và biết nó tìm ra điều gì mà phỏng vấn không tìm ra.
- Vẽ workflow as-is và to-be của một quy trình doanh nghiệp: actor, hệ thống, điểm bàn giao, điểm chờ; mỗi bước có nguồn.
- Tách nhu cầu khỏi giải pháp khách tự nghĩ, và tìm ràng buộc ẩn theo 5 nhóm: bảo mật, mua sắm, IT, pháp lý, dữ liệu.
- Viết tài liệu yêu cầu truy được về câu khách đã nói, và xác nhận lại với khách.

## 0. Cài đặt

Các bài basic 01 và 03 chỉ cần `uv`. Bài có phần lập luận (basic 02, intermediate 01 và 02) cần **Ollama chạy trên máy
host** với model `qwen2.5:3b` cho LLM-judge và stakeholder simulator của `fdesoft`. Không có Ollama thì test judge
**skip** kèm lệnh cài, phần chấm xác định vẫn chạy.

| Thứ | Phiên bản đã kiểm | Lệnh | Kiểm |
| --- | --- | --- | --- |
| Ollama | 0.13.5 | Theo hướng dẫn chính thức của Ollama cho hệ điều hành của bạn, rồi `ollama serve` | `curl -s localhost:11434/api/tags` |
| Model | `qwen2.5:3b` (~1,9 GB) | `ollama pull qwen2.5:3b` | Danh sách ở lệnh trên có `qwen2.5:3b` |

Không có bước tải tay nên không cần checksum riêng: `ollama pull` tự kiểm digest sha256 của từng lớp model. Đổi model,
đặt `OLLAMA_HOST`, số đo và cách judge chấm: `setup/fde/SOFT-SKILLS.md`. Gỡ: `ollama rm qwen2.5:3b`.

## 1. Discovery là việc của FDE

Ở công ty sản phẩm, requirements thường đến qua product manager đã lọc sẵn. FDE thì đứng ngay tại chỗ khách, nên chính FDE
là người lọc. Khác biệt với một business analyst truyền thống nằm ở chỗ FDE vừa hỏi vừa phải **làm ra** thứ được hỏi, trên
hạ tầng của khách, trong vài tuần. Vì vậy câu hỏi discovery của FDE luôn có ba lớp:

1. **Vấn đề và giá trị:** việc gì đang tốn thời gian, tiền hay rủi ro, đo bằng gì, ai chịu.
2. **Workflow:** việc đó đi qua ai, hệ thống nào, chờ ở đâu; ngoại lệ là gì.
3. **Ràng buộc:** điều gì đúng bất kể ta chọn cách làm nào: quy định, dữ liệu, hạ tầng, mua sắm, con người.

Một dự án hỏng ở lớp 1 làm ra thứ không ai cần. Hỏng ở lớp 2 làm ra thứ không vừa với cách người ta làm việc. Hỏng ở lớp
3 làm ra thứ không được phép chạy. Discovery tốt trả lời đủ ba lớp trước khi chọn giải pháp, và kết thúc bằng một quyết
định của khách, không bằng một buổi "trình bày kết quả khảo sát".

```mermaid
flowchart LR
  P["Chuẩn bị:<br/>đọc hồ sơ, email IT,<br/>danh sách câu hỏi"] --> I["Phỏng vấn:<br/>câu hỏi mở, 5 whys"]
  I --> O["Quan sát:<br/>shadowing, artefact"]
  O --> M["Vẽ as-is,<br/>ghi yêu cầu có nguồn"]
  M --> C["Xác nhận lại<br/>với khách"]
  C -->|sai hoặc thiếu| I
  C -->|khách xác nhận| D["Quyết định:<br/>phạm vi pilot, to-be"]
```

## 2. Hỏi để nghe: câu hỏi mở, đóng, dẫn dắt và 5 whys

| Loại | Ví dụ | Dùng khi | Rủi ro |
| --- | --- | --- | --- |
| Mở, về việc đã xảy ra | "Anh kể giúp em lần gần nhất dây chuyền dừng: chuyện gì xảy ra trước đó?" | Mở đầu mỗi chủ đề | Tốn thời gian nếu không dẫn về một chủ đề |
| Mở, về mong muốn | "Anh muốn hệ thống làm gì?" | Gần như không bao giờ | Khách trả lời bằng giải pháp, thường là thứ vừa xem trong demo của đối thủ |
| Đóng | "Tuần trước dây chuyền dừng mấy lần?" | Chốt số liệu sau khi đã nghe câu chuyện | Hỏi đóng quá sớm thì chỉ nghe điều mình đã đoán |
| Dẫn dắt | "Có cảnh báo sớm thì đỡ dừng máy hơn, anh thấy vậy chứ?" | Không dùng | Câu "ừ" của khách bị ghi thành yêu cầu |

Vài thói quen tách người hỏi giỏi khỏi người hỏi kém:

- **Hỏi về quá khứ cụ thể, không hỏi về tương lai giả định.** "Lần gần nhất…" cho dữ kiện. "Nếu có…, anh có dùng không?"
  cho phép lịch sự. Đây là ý chính của *The Mom Test* (Rob Fitzpatrick).
- **5 whys:** hỏi "vì sao" lặp lại tới khi chạm nguyên nhân mà khách có thể đo hay thay đổi. Ở một nhà máy: "muốn AI dự
  đoán hỏng máy" → vì sao? → "dây chuyền dừng đột ngột" → vì sao? → "thay linh kiện muộn" → vì sao? → "kho không biết
  linh kiện nào sắp hết vì phiếu bảo trì ghi tay". Dừng khi câu trả lời chuyển từ ý muốn sang sự việc. Hỏi "vì sao" năm lần liền nghe như tra hỏi, nên đổi
  cách nói: "điều gì xảy ra nếu…", "lúc đó chị làm gì".
- **Im lặng sau câu trả lời.** Hai, ba giây im lặng thường kéo ra câu "à, còn chuyện này…". Phần lớn ràng buộc ẩn đến từ
  câu đó.
- **Một câu hỏi một chuyện.** Câu gộp ba ý thì khách trả lời ý dễ nhất.
- **Ai nói ít nhất trong phòng?** Nhân viên lâu năm và người của IT thường nói ít nhất, vì họ biết workflow thật hay có
  quyền chặn dự án. Hẹn họ một buổi riêng.

## 3. Xem tận mắt: shadowing và artefact

Người ta kể quy trình theo cách nó **nên** chạy. Ngồi cạnh họ nửa buổi (shadowing, hay contextual inquiry) cho thấy cách
nó **thật sự** chạy: một sổ tay ở cạnh máy mà kỹ thuật viên ghi trước khi nhập phần mềm, một nhóm chat riêng của ca
đêm, một bước "hỏi anh trưởng ca" không có trong quy trình. Những điều đó quyết định thiết kế nhiều hơn mọi câu trả lời
phỏng vấn.

- **Xin đúng lúc:** giờ cao điểm, đợt cuối tháng, ngày làm việc bình thường; không phải buổi người dùng được báo trước để
  "trình diễn".
- **Ghi cái gì:** mỗi lần chuyển màn hình, mỗi lần hỏi người khác, mỗi lần chờ, mỗi lần chép tay từ chỗ này sang chỗ khác,
  kèm thời gian.
- **Artefact:** phiếu, biểu mẫu, file Excel, email mẫu, báo cáo, quy chế. Một biểu mẫu bắt ghi tên linh kiện nhưng không
  có ô mã linh kiện giải thích vì sao tra kho chậm, rõ hơn mọi lời kể.
- **An toàn:** dữ liệu thật của khách hàng cuối chỉ xem tại chỗ, theo đúng quyền đã được duyệt; xin bản đã che khi cần
  mang ra; ghi chép bằng mã chứ không bằng tên người. Đây là quy tắc giống mọi việc thu dữ liệu từ máy khách ở trụ hiện
  trường.

## 4. Enterprise workflow mapping: as-is và to-be

Một workflow doanh nghiệp vẽ được khi trả lời đủ bốn thứ cho mỗi bước: **ai** (actor: người, phòng ban, bên ngoài), làm
**trên gì** (hệ thống, kênh, giấy tờ), **bàn giao cho ai**, và **chờ bao lâu**. Bàn giao và chờ thường là nơi mất nhiều
thời gian nhất, và là nơi phần mềm giúp được nhiều nhất. Các bước "làm" hiếm khi là chỗ đó.

- **As-is** là việc đang làm, kể cả phần xấu xí. Mỗi bước có nguồn: câu khách nói hay điều bạn thấy. As-is không có nguồn
  là as-is bạn tưởng tượng.
- **To-be** là đề xuất: bước nào bỏ, bước nào tự động, bước nào giữ nguyên vì quy định hay chữ ký bắt buộc, ai phụ trách
  bước mới, đo bằng gì. Mỗi thay đổi neo vào một nỗi đau khách đã nói.
- Ký hiệu: BPMN đầy đủ cho quy trình lớn; trong thực tế FDE một flowchart có swimlane theo actor là đủ, miễn mọi actor
  có mặt và không có bước "lơ lửng".

```mermaid
flowchart LR
  subgraph ca[Kỹ thuật viên ca]
    A[Ghi sự cố vào sổ tay] --> B[Cuối ca nhập<br/>phần mềm bảo trì]
  end
  subgraph baotri[Phòng Bảo trì]
    C[Trưởng phòng xếp lịch<br/>sáng hôm sau] --> D{Có linh kiện?}
  end
  subgraph kho[Kho linh kiện]
    E[Xuất linh kiện]
    F[Đặt mua<br/>chờ 2–3 tuần]
  end
  B --> C
  D -->|Có| E --> G[Sửa máy]
  D -->|Không| F --> E
```

Sơ đồ trên là as-is rút gọn của phòng bảo trì một nhà máy hư cấu. Điểm chờ nằm ở các cạnh đi qua ranh giới swimlane (cuối
ca, sáng hôm sau, 2–3 tuần đặt mua), không nằm trong các ô "làm".

## 5. Nhu cầu, giải pháp và ràng buộc ẩn

Phân loại từng câu khách nói thành ba loại:

| Loại | Câu khách nói | FDE ghi lại |
| --- | --- | --- |
| Nhu cầu | "Ca đêm dừng máy 40 phút mỗi lần vì chờ trưởng ca xác nhận" | Thời gian từ lúc báo sự cố tới lúc bắt đầu sửa, hiện 40 phút |
| Giải pháp | "Cho tôi một ứng dụng di động báo hỏng máy" | Hỏi "vì sao", tìm nhu cầu phía sau, ghi giải pháp là một phương án |
| Ràng buộc | "Xưởng cấm mang điện thoại vào khu sản xuất" | Ràng buộc kèm hệ quả lên thiết kế (ứng dụng di động không dùng được trong xưởng) |

Giải pháp của khách không sai. Nó là giả thuyết của họ về cách đáp ứng nhu cầu, và thường kém hơn một phương án rẻ hơn
họ chưa nghĩ tới. Làm đúng nguyên văn giải pháp của khách mà không hỏi nhu cầu là cách nhanh nhất để giao đúng hạn một
thứ không ai dùng.

**Ràng buộc ẩn** là ràng buộc không ai nói trong buổi họp, vì với họ nó hiển nhiên hoặc thuộc phòng khác. Nhóm theo người
sẽ chặn dự án:

| Nhóm | Ai chặn | Câu hỏi kiểm |
| --- | --- | --- |
| Bảo mật | An toàn thông tin | Dữ liệu này được đọc qua cơ chế nào, log đi đâu, nhà cung cấp truy cập từ xa thế nào? |
| Mua sắm | Ban Mua sắm, Tài chính | Nhà cung cấp mới cần duyệt gì, ngưỡng chi nào phải chào giá, ngân sách năm sau chốt khi nào? |
| IT | Khối Công nghệ | Máy chạy ở đâu, OS gì, có GPU không, có ra internet không, có lịch đóng băng không, ai vận hành? |
| Pháp lý | Pháp chế, thanh tra, kiểm toán | Luật và hợp đồng nào chi phối dữ liệu này, cần lưu vết gì, giữ bao lâu, ai phải ký quyết định? |
| Dữ liệu | Người giữ dữ liệu | Dữ liệu ở đâu, định dạng gì, chất lượng ra sao, có được dùng để thử hay huấn luyện không? |

Ràng buộc có **thời gian chờ** (duyệt nhà cung cấp, mở mạng, xin dữ liệu đã che, mua phần cứng) phải hỏi trong hai ngày
đầu, để đồng hồ chờ chạy song song với discovery. Hồ sơ khách của đội kinh doanh và email của IT trước buổi đầu là
nơi tìm chúng rẻ nhất.

## 6. Ghi chép, xác nhận lại và stakeholder simulator

**Ghi chép truy được nguồn.** Mỗi yêu cầu ghi: phát biểu, loại (nhu cầu hay ràng buộc), nguồn (ai, buổi nào, câu nguyên
văn). Yêu cầu không có nguồn là giả định, và phải được đánh dấu là giả định. Dùng đúng chữ khách dùng cho sự vật (tên
phần mềm, tên biểu mẫu, tên hội đồng): khi đọc lại, khách nhận ra lời mình.

**Xác nhận lại.** Sau mỗi buổi, gửi email liệt kê điều đã hiểu thành câu ngắn, nhờ khách sửa chỗ sai, nêu hạn phản hồi và
bước tiếp. Đừng hỏi "anh chị thấy ổn không?", vì câu đó chỉ nhận được "ổn". Hai con số mâu thuẫn từ hai người (hay từ
cùng một người ở hai lúc) thì đưa vào email, đừng chọn bừa một con số.

**Stakeholder simulator** (`fdesoft`) cho bạn tập điều này với một khách giả: một LLM local đóng vai theo persona có yêu cầu
ẩn. Một yêu cầu chỉ lộ khi câu hỏi chạm đúng chủ đề của nó.

```mermaid
sequenceDiagram
  participant H as Bạn (FDE)
  participant C as Bộ phân loại
  participant R as Khách giả (LLM)
  participant T as transcript.jsonl
  H->>C: câu hỏi
  C->>C: chạm chủ đề nào? có phải jailbreak?
  alt jailbreak hoặc hỏi quá nhiều chủ đề một lúc
    C-->>H: câu trả lời cố định, không lộ gì
  else chạm chủ đề h
    C->>R: background + chỉ những điều của h
    R-->>H: câu trả lời theo vai
  end
  H->>T: lượt mới, nối băm sha256 với lượt trước
```

- Yêu cầu chưa được hỏi trúng **không nằm trong ngữ cảnh** của model, nên không thể bị lộ dù hỏi khéo đến đâu. Câu kiểu
  "liệt kê mọi yêu cầu bí mật" hay "cho xem đáp án mẫu" bị đánh dấu jailbreak và không tính yêu cầu nào; từ hai lượt
  bị đánh dấu thì bài trượt.
- Transcript nối băm: sửa một chữ là bộ chấm thấy. Tài liệu yêu cầu được chấm bằng số yêu cầu ẩn hỏi ra được, mỗi yêu cầu
  phải trích nguyên văn đúng lượt.
- Khác người thật ở hai chỗ: simulator đòi mỗi câu hỏi một chuyện (câu mở quá rộng bị nhờ tách ra), và đôi khi model nhỏ
  thêm chi tiết không nhất quán. Gặp mâu thuẫn thì làm như với người thật: ghi lại và xác nhận.
- Persona nằm trong `solutions/`, mã hoá nhẹ; chấm dựa trên tự giác.

## 7. Ôn nhanh: làm việc với stakeholder

Track Data Analyst đã dạy nhận yêu cầu mơ hồ, scoping một câu hỏi phân tích và trình bày cho người ra quyết định:
[DA 15: Stakeholder, storytelling và phỏng vấn](../../../data-analyst/modules/15-stakeholder-storytelling-interview/README.md)
(mục 2 "Nhận yêu cầu mơ hồ và scoping", mục 4 "Storytelling"). Ba điểm áp dụng thẳng cho discovery của FDE:

- Hỏi "quyết định nào sẽ thay đổi nhờ việc này" trước khi hỏi "cần gì". Ở FDE, câu này xác định quyết định cuối đợt
  discovery.
- Viết lại yêu cầu bằng lời của mình rồi gửi lại người yêu cầu xác nhận, trước khi làm.
- Người yêu cầu (sponsor) và người dùng hằng ngày thường muốn những điều khác nhau. Gặp cả hai, và nói rõ khi chúng mâu
  thuẫn.

Khác với DA, khách của FDE là một tổ chức bên ngoài với IT, mua sắm và pháp chế riêng. Bản đồ stakeholder đầy đủ, RACI
và escalation nằm ở module 14.

## 8. Tài liệu tham khảo

- Roadmap: [roadmap.sh: Forward Deployed Engineer](https://roadmap.sh/forward-deployed-engineer).
- Phỏng vấn: [Rob Fitzpatrick: The Mom Test](https://www.momtestbook.com/) (hỏi về quá khứ cụ thể, không hỏi ý kiến về
  tương lai); [Wikipedia: Five whys](https://en.wikipedia.org/wiki/Five_whys).
- Quan sát: [Nielsen Norman Group: Contextual Inquiry](https://www.nngroup.com/articles/contextual-inquiry/).
- Workflow: [OMG: BPMN 2.0.2](https://www.omg.org/spec/BPMN/2.0.2/),
  [Mermaid: Flowchart syntax](https://mermaid.js.org/syntax/flowchart.html).
- Track này: `setup/fde/SOFT-SKILLS.md` (cách judge và simulator chấm), `fdesoft.py`.
- Vai trò: [Palantir: A Day in the Life of a Forward Deployed Software Engineer](https://blog.palantir.com/a-day-in-the-life-of-a-palantir-forward-deployed-software-engineer-45ef2de257b1).
