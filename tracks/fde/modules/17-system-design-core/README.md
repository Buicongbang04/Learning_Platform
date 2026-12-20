# System Design I: khung trả lời và các khối dựng cơ bản

Vòng system design của FDE khác vòng của kỹ sư sản phẩm ở một điểm: người phỏng vấn thường đóng vai **khách**. Đề mơ hồ cố
ý, ràng buộc lộ ra khi bạn hỏi (dữ liệu phải ở đâu, đội vận hành biết gì, đường truyền bao nhiêu), và câu trả lời tốt nhất
là câu mà khách vận hành được, không phải câu đẹp nhất trên bảng trắng. Module này dựng nền: một khung trả lời bảy bước,
ước lượng nhanh bằng con số, và các khối dựng mà mọi thiết kế dùng lại (cache, hàng đợi, idempotency, rate limit,
replication, sharding, quorum). Module 18 áp chúng vào ràng buộc riêng của khách: on-prem, air-gapped, BYOC, data residency.

Ba bài basic và hai bài intermediate là code có test (ước lượng, token bucket, consistent hashing, idempotency, quorum).
Bài intermediate 03 là design doc: phần có cấu trúc chấm xác định (ước lượng tính lại bằng công thức của bài basic 01),
phần lập luận chấm bằng LLM-judge local để tham khảo, như module 11–13. Hai bài advanced là design doc tự chấm theo rubric.

Sau module này bạn sẽ:

- Trả lời một câu system design theo bảy bước, biết dừng ở đâu và hỏi gì ở mỗi bước.
- Ước lượng QPS, dung lượng, băng thông trong hai phút và dùng con số để ra quyết định.
- Chọn chiến lược cache và cách vô hiệu hoá, chặn cache stampede.
- Thiết kế đường đi at-least-once với idempotency, và rate limit phía client lẫn server.
- Giải thích index, replication, sharding, consistent hashing, quorum, CAP/PACELC bằng hậu quả cho khách.

## 0. Cài đặt

Bài code chỉ cần `uv`. Bài intermediate 03 có phần lập luận chấm bằng **Ollama chạy trên máy host** với model
`qwen2.5:3b`, cài và kiểm như module 13 (`ollama pull qwen2.5:3b`, kiểm bằng `curl -s localhost:11434/api/tags`; chi tiết ở
`setup/fde/SOFT-SKILLS.md`). Không có Ollama thì test judge **skip**, phần chấm xác định vẫn chạy.

## 1. Khung trả lời bảy bước

```mermaid
flowchart LR
    R[1. Yêu cầu<br/>chức năng, phi chức năng,<br/>ràng buộc của khách] --> E[2. Ước lượng<br/>QPS, dung lượng, băng thông]
    E --> A[3. API]
    A --> D[4. Dữ liệu<br/>mô hình, kho]
    D --> H[5. Kiến trúc<br/>sơ đồ khối]
    H --> X[6. Đào sâu<br/>một đường đi khó]
    X --> B[7. Nút cổ chai,<br/>sự cố, đánh đổi]
    B -.->|con số mới| E
```

| Bước | Thời gian (buổi 45 phút) | Hỏi gì | Bẫy |
| --- | --- | --- | --- |
| Yêu cầu | 5–8 phút | Ai dùng, bao nhiêu, đọc hay ghi nhiều, độ trễ chấp nhận, dữ liệu phải nằm ở đâu, ai vận hành | Nhảy vào vẽ hộp ngay |
| Ước lượng | 3–5 phút | Cao điểm gấp mấy lần, giữ bao lâu, bao nhiêu bản sao | Tính xong không dùng con số |
| API | 3 phút | Đồng bộ hay bất đồng bộ, idempotency key ở đâu | Quên phân trang, quên mã lỗi |
| Dữ liệu | 5 phút | Khoá truy cập chính, quan hệ, khối lượng | Chọn NoSQL "vì scale" khi 10 GB |
| Kiến trúc | 8 phút | Mỗi hộp một trách nhiệm, đường ghi và đường đọc | Hộp không ai giải thích được |
| Đào sâu | 10 phút | Người phỏng vấn chọn, hay bạn chọn đường khó nhất | Đào sâu chỗ dễ |
| Nút cổ chai | 5 phút | Cái gì hỏng trước khi tải ×10, ai trực | Liệt kê "single point of failure" chung chung |

Với FDE, bước 1 có thêm ba câu luôn phải hỏi: **dữ liệu được phép nằm ở đâu**, **đội vận hành của khách thạo công nghệ
nào**, **site có đường ra internet không**. Ba câu này loại bỏ nửa số lựa chọn trước khi bắt đầu.

## 2. Ước lượng back-of-envelope

Những con số cần thuộc (bậc độ lớn, không cần chính xác):

| Đại lượng | Giá trị xấp xỉ |
| --- | --- |
| Giây trong một ngày | 86.400 ≈ 10⁵ |
| Đọc 1 MB tuần tự từ RAM / SSD / mạng 1 Gbit | ~ 0,05 ms / ~ 0,5 ms / ~ 10 ms |
| Một vòng đi về trong cùng trung tâm dữ liệu / giữa hai thành phố cách 1.000 km | ~ 0,5 ms / ~ 10–15 ms |
| Một node Postgres đơn giản, truy vấn theo khoá có index | vài nghìn tới vài chục nghìn truy vấn/giây |
| Một kết nối WebSocket giữ trên một node | ~ 100.000 kết nối/node là con số an toàn để bắt đầu |

Công thức của bài basic 01 là xương sống: QPS trung bình = người dùng × thao tác / 86.400; cao điểm = trung bình × hệ số
đỉnh; dung lượng = số lần ghi mỗi ngày × byte × số ngày giữ × số bản sao. Sau mỗi con số, nói nó **dẫn tới quyết định gì**:
"2.000 request/giây: một cụm Postgres là đủ, không cần sharding"; "1,2 PB sau 7 năm: phải có tầng lưu trữ lạnh". Con số
không dẫn tới quyết định nào là con số thừa.

Hệ số đỉnh là chỗ hay sai nhất. Hỏi khách: ngày lương, giờ mở cửa, đợt khuyến mãi, cuối tháng chốt sổ. Hệ thống ngân hàng
có đỉnh gấp 4–10 lần trung bình; hệ thống nội bộ văn phòng có đỉnh 9 giờ sáng gấp 3.

## 3. Cache: chiến lược, vô hiệu hoá, stampede

| Chiến lược | Đọc | Ghi | Khi nào |
| --- | --- | --- | --- |
| Cache-aside (lazy) | Miss thì đọc DB, nạp cache | Ghi DB, xoá khoá cache | Mặc định; dữ liệu đọc nhiều hơn ghi |
| Read-through | Thư viện cache tự nạp | Như cache-aside | Khi có thư viện hỗ trợ |
| Write-through | Luôn có trong cache | Ghi cache và DB đồng bộ | Cần đọc lại ngay sau khi ghi |
| Write-back | Luôn có trong cache | Ghi cache, DB sau | Ghi rất nhiều, chấp nhận mất khi cache chết |

**Vô hiệu hoá** là phần khó. Xoá khoá sau khi ghi DB (không cập nhật khoá) tránh được phần lớn đua ghi; TTL là lưới an
toàn cho mọi trường hợp quên xoá. Dữ liệu dùng chung nhiều tenant thì khoá cache phải có tenant (lỗi cache rò dữ liệu giữa
khách là sự cố bảo mật, không phải lỗi hiệu năng).

**Cache stampede:** một khoá nóng hết hạn, hàng nghìn request cùng miss và cùng đập vào DB. Ba cách chặn: một người nạp,
những người khác chờ (khoá theo khoá cache, cùng ý tưởng với idempotency ở bài intermediate 01); hết hạn sớm có xác suất
(nạp lại trước khi hết hạn thật); TTL có jitter để các khoá không hết hạn cùng lúc.

**Consistent hashing** (bài basic 03) quyết định khoá nằm ở node cache nào; nó làm việc thêm hay bớt node cache chỉ làm lạnh
khoảng 1/n số khoá thay vì gần như tất cả.

## 4. Hàng đợi, at-least-once, idempotency và rate limit

```mermaid
sequenceDiagram
    participant C as Client
    participant A as API
    participant DB as DB + outbox
    participant Q as Hàng đợi
    participant W as Worker
    participant X as Hệ thống ngoài
    C->>A: POST, Idempotency-Key: k
    A->>DB: ghi bản ghi + outbox (một giao dịch)
    A-->>C: 202 (lặp lại k: trả đúng phản hồi cũ)
    DB->>Q: relay đọc outbox
    Q->>W: giao (có thể giao lại)
    W->>X: gọi kèm k
    X-->>W: OK (đã xử lý k: trả kết quả cũ)
    W->>Q: ack
```

- **Exactly-once** gần như không có ở biên hệ thống; thứ có thật là **at-least-once cộng idempotency**. Hàng đợi giao lại
  khi worker chết trước khi ack; mỗi bước nhận phải chịu được việc nhận hai lần.
- **Outbox:** ghi sự kiện vào bảng outbox trong **cùng giao dịch** với dữ liệu nghiệp vụ, một tiến trình relay đẩy outbox
  sang hàng đợi. Tránh lỗi "ghi DB xong, chết trước khi gửi hàng đợi".
- **Idempotency key** (bài intermediate 01): cùng khoá cùng yêu cầu trả cùng phản hồi; cùng khoá khác yêu cầu là lỗi; lần
  đầu lỗi thì không lưu. Ở hệ thống thật, "tạo nếu chưa có" phải nguyên tử (`SET NX`, `INSERT … ON CONFLICT`).
- **Retry:** backoff mũ với jitter và trần số lần. Retry ngay lập tức nhiều lần là cách biến một sự cố nhỏ thành sự cố lớn.
- **Dead-letter queue** cho tin hỏng: một tin không xử lý được không được chặn cả hàng đợi.
- **Rate limit:** token bucket (bài basic 02) cho phép dồn ngắn và giữ trung bình; sliding window log (module 15 bài 21)
  chính xác hơn nhưng tốn bộ nhớ. Ở site khách, rate limit **phía client** để không vượt hạn mức của hệ thống lõi của khách
  quan trọng không kém rate limit phía server.

## 5. Database: index, replication, sharding

**Index** là quyết định đầu tiên và rẻ nhất. Truy vấn chính dùng khoá nào thì có index trên khoá đó; index ghép theo thứ tự
cột lọc bằng trước, cột khoảng sau. Mỗi index làm ghi chậm hơn và tốn chỗ. Trước khi nói "cần sharding", hỏi "đã có index
đúng chưa".

**Replication:**

- Leader–follower: ghi vào leader, đọc từ follower. Follower trễ (replication lag) nên "đọc lại ngay sau khi ghi" phải đọc từ
  leader hoặc chờ.
- Đồng bộ hay không đồng bộ: đồng bộ thì không mất dữ liệu khi leader chết nhưng mỗi lần ghi chờ follower (qua 1.000 km là
  +10–15 ms); không đồng bộ thì nhanh nhưng mất vài giây dữ liệu khi chuyển leader. Đây là con số **RPO** bạn hứa với khách.
- Failover tự động cần cơ chế chống hai leader (fencing, quorum); failover tay đơn giản hơn và hợp với đội vận hành nhỏ.

**Sharding** chia dữ liệu theo khoá: theo tenant (cô lập tốt, tenant lớn thành shard nóng), theo hash (đều, nhưng truy vấn
ngang nhiều shard đắt), theo khoảng thời gian (dọn dữ liệu cũ dễ, shard mới nhất nóng). Chuyển shard khi thêm node là phần
khó; consistent hashing giảm lượng dữ liệu phải chuyển. Partition theo thời gian **trong một** Postgres (drop partition cũ)
giải quyết được nhiều bài "dữ liệu lớn dần" mà không cần sharding.

## 6. Consistency: quorum, CAP và PACELC

**Quorum** (bài intermediate 02): N bản sao, ghi chờ W, đọc hỏi R. `R + W > N` thì mọi tập đọc giao mọi tập ghi, nên đọc
thấy lần ghi thành công gần nhất. `W = N` làm ghi dừng khi một bản sao hỏng; `R = 1, W = 1` nhanh nhất và có thể đọc cũ.
Giới hạn thật: phiên bản cần đồng hồ hay vector clock, ghi thất bại có thể để lại dữ liệu "nửa vời", sloppy quorum phá đảm
bảo giao nhau.

**CAP** chỉ nói về lúc mạng phân vùng: chọn trả lời (có thể cũ) hay từ chối. **PACELC** thêm phần đời thường: **khi không
phân vùng**, chọn giữa độ trễ và nhất quán. Với khách, nói bằng hậu quả: "nếu đường truyền giữa hai trung tâm đứt, chi nhánh
B vẫn đọc được số dư nhưng có thể chậm vài giây so với chi nhánh A; ghi chuyển khoản ở B bị từ chối cho tới khi nối lại".

Mức nhất quán cần chọn theo dữ liệu, không theo hệ thống: số dư và tồn kho cần nhất quán mạnh; số lượt xem, gợi ý, thông báo
khuyến mãi chịu được nhất quán cuối cùng.

## 7. Ôn nhanh: các module hạ tầng liên quan

Phần này chỉ trỏ về module đã học ở track khác; đọc lại khi một câu system design chạm tới.

- Proxy, load balancer, TLS termination: [DevOps 05: Web server và reverse proxy](../../../devops/modules/05-web-server-proxy/README.md).
- Quan sát hệ thống (metric, log, trace, SLO) để trả lời "biết hỏng bằng cách nào": [DevOps 13: Observability](../../../devops/modules/13-observability/README.md).
- Hàng đợi và stream (Kafka, at-least-once, consumer group): [DE 07: Streaming và Kafka](../../../data-engineer/modules/07-streaming-kafka/README.md).
- Mô hình dữ liệu, index, OLTP và OLAP: [DE 02: Data modeling](../../../data-engineer/modules/02-data-modeling/README.md),
  [DE 03: NoSQL](../../../data-engineer/modules/03-nosql/README.md).
- SLO, error budget, vận hành trực: [DevOps 16: SRE operations](../../../devops/modules/16-sre-operations/README.md).

## 8. Tài liệu tham khảo

- Lộ trình vai trò: [roadmap.sh: Forward Deployed Engineer](https://roadmap.sh/forward-deployed-engineer);
  [roadmap.sh: System Design](https://roadmap.sh/system-design).
- Martin Kleppmann, *Designing Data-Intensive Applications* (O'Reilly, 2017), chương 5 (replication), 6 (partitioning), 7
  (transactions), 9 (consistency và consensus).
- Alex Xu, *System Design Interview: An Insider's Guide* (2020), chương 2 (back-of-the-envelope), 4 (rate limiter), 5
  (consistent hashing).
- Giuseppe DeCandia và cộng sự, [Dynamo: Amazon's Highly Available Key-value Store](https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf)
  (SOSP 2007): quorum, sloppy quorum, consistent hashing với virtual node.
- Daniel Abadi, [Consistency Tradeoffs in Modern Distributed Database System Design](https://www.cs.umd.edu/~abadi/papers/abadi-pacelc.pdf)
  (IEEE Computer, 2012): PACELC.
- Stripe, [Designing robust and predictable APIs with idempotency](https://stripe.com/blog/idempotency).
- [Microservices.io: Transactional outbox](https://microservices.io/patterns/data/transactional-outbox.html).
- [Google SRE Book: Handling Overload](https://sre.google/sre-book/handling-overload/) và
  [Addressing Cascading Failures](https://sre.google/sre-book/addressing-cascading-failures/) (retry, backoff, load shedding).
