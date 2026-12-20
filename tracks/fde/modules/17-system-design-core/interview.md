# Câu hỏi phỏng vấn: System Design I

## Người phỏng vấn nói "thiết kế hệ thống thông báo". Năm phút đầu bạn hỏi gì?

Ai gửi và ai nhận, bao nhiêu người, mỗi người bao nhiêu thông báo mỗi ngày; loại nào (OTP, giao dịch, marketing) và loại
nào không được trễ hay mất; kênh nào (push, SMS, email, hộp thư trong app); giữ lịch sử bao lâu; cao điểm khi nào và gấp
mấy lần. Với khách doanh nghiệp tôi hỏi thêm ba câu: dữ liệu được phép nằm ở đâu, đội vận hành của họ thạo công nghệ nào,
và hạn mức của nhà cung cấp push hay SMS họ đang dùng. Tôi viết các giả định lên bảng trước khi vẽ hộp đầu tiên.

## Ước lượng nhanh: 5 triệu người dùng, mỗi người 8 thông báo mỗi ngày, cao điểm gấp 4.

4·10⁷ thông báo mỗi ngày chia 10⁵ giây là khoảng 400 mỗi giây (đúng là 463), cao điểm khoảng 1.600–1.900. Nếu mỗi thông
báo lưu 600 byte, giữ 90 ngày, 3 bản sao: 4·10⁷ × 600 × 90 × 3 ≈ 6,5 TB. Điều tôi rút ra: tải ghi nhỏ, một cụm Postgres
đủ; 6,5 TB cần partition theo thời gian để dọn bằng drop partition; và nếu nhà cung cấp push chỉ nhận 2.000 tin/giây thì
đỉnh là chuyện của hàng đợi và thứ tự ưu tiên, không phải của database.

## Cache-aside khác write-through thế nào? Bạn chọn cái nào cho danh mục sản phẩm của khách bán lẻ?

Cache-aside: đọc miss thì đọc DB rồi nạp cache, ghi thì ghi DB rồi xoá khoá. Write-through: ghi qua cache, cache luôn có dữ
liệu mới. Danh mục sản phẩm đọc nhiều, ghi ít, chấp nhận cũ vài giây: cache-aside với TTL ngắn làm lưới an toàn. Tôi xoá
khoá chứ không cập nhật khoá sau khi ghi, để tránh hai lần ghi đua nhau để lại giá trị cũ trong cache. Nếu dữ liệu là giá
đang khuyến mãi theo giờ thì tôi hỏi thêm sai giá vài giây có phải sự cố không.

## Một khoá cache nóng hết hạn và database sập. Chuyện gì đã xảy ra và bạn chặn thế nào?

Cache stampede: hàng nghìn request cùng miss một lúc và cùng truy vấn DB cho cùng một giá trị. Chặn bằng: chỉ một request
nạp lại (khoá theo khoá cache, những request khác chờ hoặc dùng giá trị cũ); nạp lại sớm trước khi hết hạn với xác suất
tăng dần; TTL có jitter để các khoá không cùng hết hạn. Sau sự cố, tôi xem thêm DB có giới hạn kết nối và load shedding
không, vì stampede chỉ là thứ châm ngòi.

## Khách nói "hệ thống của chúng tôi gửi trùng lệnh chi khi mạng chập chờn". Bạn sửa ở đâu?

Ở cả hai đầu. Client sinh idempotency key cho mỗi lệnh và gửi lại đúng khoá đó khi timeout. Server lưu khoá cùng dấu vân
tay yêu cầu và phản hồi: cùng khoá cùng yêu cầu thì trả lại phản hồi cũ, không chạy lại; cùng khoá khác yêu cầu thì báo
lỗi. "Tạo bản ghi nếu chưa có" phải nguyên tử, và lần xử lý lỗi thì không lưu để retry chạy lại được. TTL của khoá dài hơn
cửa sổ retry của client. Nếu lệnh đi tiếp tới hệ thống lõi của ngân hàng, tôi truyền khoá đó xuống luôn.

## Exactly-once có tồn tại không?

Ở biên giữa các hệ thống thì không, theo nghĩa giao một lần qua mạng có thể mất gói và tiến trình có thể chết. Cái làm được
là at-least-once (gửi lại tới khi được xác nhận) cộng xử lý idempotent (nhận hai lần cho cùng kết quả như một lần). Một số
hệ thống quảng cáo "exactly-once" là exactly-once **bên trong** chúng (Kafka transactions), còn khi gọi ra ngoài thì vẫn cần
idempotency. Tôi nói điều này với khách để họ không mua công nghệ vì một lời hứa không có thật.

## Token bucket khác fixed window thế nào? Khi nào bạn cần rate limit phía client?

Fixed window đếm theo từng phút: 100 request cuối phút trước cộng 100 request đầu phút sau là 200 trong một giây. Token
bucket nạp đều theo thời gian và cho dồn tối đa `capacity`, nên trung bình được giữ mà vẫn chịu được dồn ngắn. Rate limit
phía client cần khi hệ thống **của khách** đặt hạn mức cho chúng ta: ERP, core banking, API đối tác. Vượt hạn mức có thể làm
khoá API key hay gây sự cố cho chính khách. Ở nhiều worker, bucket cần nằm ở kho chung (Redis) hoặc chia hạn mức cho từng
worker.

## Leader–follower đồng bộ hay không đồng bộ? Khách có hai trung tâm dữ liệu cách 1.000 km.

Đồng bộ: mỗi lần ghi chờ follower ở trung tâm kia, thêm khoảng 10–15 ms vòng đi về, nhưng mất một trung tâm không mất dữ liệu
đã xác nhận (RPO 0). Không đồng bộ: ghi nhanh, nhưng mất vài giây dữ liệu khi chuyển. Tôi hỏi khách hai con số: mất bao
nhiêu giây giao dịch thì chấp nhận được (RPO) và bao lâu phải chạy lại (RTO). Ngân hàng thường chọn đồng bộ cho giao dịch
và không đồng bộ cho dữ liệu phụ. Failover tự động cần chống hai leader; với đội vận hành nhỏ, failover tay có quy trình rõ
đôi khi an toàn hơn.

## Khi nào thì cần sharding? Khách nói "dữ liệu tăng nhanh, chúng tôi cần sharding".

Tôi hỏi con số trước: bao nhiêu GB hay TB, tăng bao nhiêu mỗi tháng, truy vấn nào chậm. Thường thì vấn đề là thiếu index,
truy vấn quét cả bảng, hay bảng lịch sử không bao giờ dọn. Partition theo thời gian trong một Postgres và drop partition cũ,
replica đọc cho báo cáo, cache cho phần đọc nóng giải quyết phần lớn trường hợp dưới vài TB. Sharding đáng làm khi một node
không chứa nổi dữ liệu nóng hay không chịu nổi tải ghi; khi đó chọn khoá shard theo truy vấn chính (thường là tenant) và lên
kế hoạch cho shard nóng.

## Consistent hashing giải quyết vấn đề gì? Virtual node để làm gì?

`hash(key) % n` đổi chủ cho gần như mọi khoá khi n đổi, nên thêm một node cache làm lạnh cả cụm. Consistent hashing đặt node
và khoá trên một vòng; thêm hay bớt một node chỉ đổi chủ phần khoá thuộc cung của node đó, khoảng 1/n. Với một điểm mỗi node,
các cung dài ngắn rất khác nhau và tải lệch; mỗi node nhiều điểm (virtual node) làm tải đều hơn và cho phép gán trọng số
theo sức của node. Một bẫy thực tế: dùng hàm băm ổn định giữa các tiến trình, không dùng `hash()` có sẵn của Python.

## Giải thích R + W > N cho một khách không phải kỹ sư.

"Chúng ta giữ 3 bản sao. Mỗi lần lưu, ta chờ 2 bản sao xác nhận. Mỗi lần đọc, ta hỏi 2 bản sao. Vì 2 + 2 lớn hơn 3, lần đọc
nào cũng hỏi trúng ít nhất một bản sao đã có thay đổi mới nhất. Nếu một bản sao hỏng, việc lưu và đọc vẫn chạy với 2 bản còn
lại; nếu hỏng 2, hệ thống từ chối thay vì trả số cũ." Rồi tôi nói cái giá: mỗi lần đọc và ghi chờ bản sao chậm hơn trong
hai bản.

## CAP với PACELC: bạn dùng cái nào khi nói chuyện với khách?

PACELC, vì CAP chỉ nói về lúc mạng phân vùng, mà phần lớn thời gian mạng không phân vùng. PACELC hỏi thêm: khi mọi thứ bình
thường, bạn đổi độ trễ lấy nhất quán hay ngược lại. Với khách, tôi nói bằng tình huống: "nếu đường truyền giữa hai chi nhánh
đứt, chi nhánh B đọc số dư được nhưng có thể chậm vài giây; còn bình thường thì mỗi giao dịch chờ thêm 12 ms để hai trung
tâm cùng có dữ liệu". Rồi để khách chọn theo từng loại dữ liệu.

## Design doc của nhà thầu cũ có "retry ngay lập tức tối đa 100 lần". Bạn nhận xét thế nào?

Đó là cách biến một lần trung tâm chậm thành sự cố kéo dài: khi trung tâm quá tải, mọi client cùng retry ngay, tải tăng gấp
trăm lần đúng lúc trung tâm yếu nhất, và trung tâm không bao giờ hồi được (thundering herd, cascading failure). Tôi đề xuất
backoff mũ có jitter, trần thời gian chứ không chỉ trần số lần, và phía server có load shedding (trả 429 hay 503 kèm
`Retry-After`). Tôi viết nhận xét theo mức độ và kèm con số, và không công kích nhà thầu cũ: khách cần biết làm gì tiếp,
không cần biết ai sai.
