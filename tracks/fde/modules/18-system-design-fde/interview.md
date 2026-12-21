# Câu hỏi phỏng vấn: System Design II cho FDE

## Khách ngân hàng nói "dữ liệu không được ra khỏi trung tâm dữ liệu của chúng tôi". Bạn loại được những mô hình nào?

SaaS dùng chung, bản riêng do nhà cung cấp vận hành, và BYOC (dữ liệu nằm trong cloud, không phải trung tâm dữ liệu của họ)
đều bị loại. Còn on-prem và air-gapped. Tôi hỏi tiếp hai câu để chọn: có đường mạng ra ngoài nào được duyệt không (proxy
danh sách trắng, đường riêng tới nhà cung cấp), và đội vận hành của họ thạo gì. Có đường được duyệt và có đội Kubernetes thì
on-prem với cập nhật kéo qua proxy; không có đường nào thì air-gapped với bundle đã ký. Tôi cũng hỏi "dữ liệu" gồm gì: log và
metric số có được gửi ra không, vì điều đó quyết định cách nhà cung cấp hỗ trợ từ xa.

## Single-tenant hay multi-tenant cho 12 phòng ban của một ngân hàng?

Thường là lai: một bản chung cho phần lớn phòng ban, cô lập bằng quyền ở tầng truy vấn, và tách riêng phòng nhạy cảm (kiểm
toán nội bộ, pháp chế về sáp nhập) hay phòng có tải quá lớn. Mười hai bản riêng là mười hai cụm GPU và mười hai lần nâng
cấp, hiếm khi có ngân sách. Rủi ro của bản chung là lỗi quyền làm lộ chéo và phòng ồn ào làm chậm phòng khác; tôi chặn bằng
lọc quyền trong truy vấn, test tự động kiểm không lộ chéo, và hạn mức theo phòng ở gateway.

## Thiết kế cách đưa bản cập nhật vào một mạng cách ly.

Gói offline gồm image, model, cấu hình và một manifest liệt kê sha256, kích thước từng tệp, phiên bản, hạn dùng. Manifest
được ký bởi k trên n khoá giữ ở người khác nhau. Installer ở site kiểm chữ ký trên đúng byte của manifest trước tiên, rồi
sản phẩm, hạn dùng, phiên bản tăng hẳn so với bản đang cài, rồi từng tệp, và từ chối tệp thừa. Quy trình bên khách: ai mang
gói vào, quét mã độc ở trạm trung chuyển, hội đồng thay đổi duyệt. Tôi cũng giao cho khách công cụ kiểm gói độc lập để họ
không phải tin installer của chúng tôi.

## Vì sao manifest cập nhật cần hạn dùng? Không phải chữ ký là đủ sao?

Chữ ký chứng minh manifest là thật, không chứng minh nó còn mới. Hạn dùng làm installer từ chối một gói cũ có chữ ký thật
nhưng đã quá hạn; hạ về bản cũ có lỗ hổng thì chặn bằng phiên bản tăng hẳn. Còn freeze (kẻ tấn công hay đơn giản là quy
trình chậm giữ khách mãi ở một bản cũ vì không ai đưa gói mới vào) thì installer không thấy được, vì không có gì được cài.
Phát hiện freeze cần hệ thống đang chạy đọc `expires` của manifest đã cài và báo động khi quá hạn. Với site air-gapped, hạn
dùng dài hơn chu kỳ chuyển gói của khách, ví dụ 60 ngày.

## Người dùng phàn nàn "trợ lý trả lời 'không tìm thấy' dù tài liệu phòng tôi có". Bạn nghi gì?

Lọc quyền đặt sau bước lấy top-k: k tài liệu gần nhất thuộc phòng khác bị lọc đi và không còn gì cho người hỏi. Cũng có
thể là index ANN với bộ lọc chọn lọc mạnh trả ít hơn k. Tôi kiểm bằng cách chạy cùng câu hỏi với quyền admin và với quyền
của người dùng, xem truy vấn thực tế có điều kiện quyền trong WHERE không, và tăng tham số tìm hay chia chỉ mục theo nhóm.
Sửa xong tôi thêm một test hồi quy: tài liệu gần nhất thuộc nhóm khác, người hỏi vẫn nhận đủ kết quả.

## Một nhân viên chuyển từ phòng Tín dụng sang Marketing. Sau bao lâu thì họ không hỏi được tài liệu Tín dụng nữa?

Bằng độ trễ của chuỗi đồng bộ: AD cập nhật nhóm (khi nào phòng nhân sự nhập quyết định), hệ thống của chúng tôi đọc nhóm
(mỗi lần đăng nhập, hay cache bao lâu), phiên đang mở giữ quyền cũ bao lâu. Tôi đưa ra một con số cụ thể ("tối đa 15 phút
sau khi AD cập nhật") và cách rút ngắn khi cần (thu hồi phiên ngay khi có sự kiện điều chuyển). Với ngân hàng, con số này
thường nằm trong yêu cầu kiểm toán.

## Khách hỏi cần mua bao nhiêu GPU. Bạn cần những con số nào?

Thông lượng đo được trên đúng model, lượng tử hoá và phần cứng: token prompt mỗi giây (prefill) và token sinh mỗi giây
(decode) dưới batch thật. Tải lúc cao điểm của mỗi tenant: yêu cầu mỗi giờ, token prompt và token sinh trung bình. Mức
sử dụng tối đa chấp nhận được (60–70% để độ trễ hàng đợi không vọt) và số GPU dự phòng. Từ đó số GPU bận liên tục, chia trần,
cộng dự phòng. Tôi ghi rõ con số nào là đo, con số nào là giả định, và hẹn ngày đo lại sau khi chạy thật hai tuần.

## Tổng đài chiếm một nửa GPU và làm chậm phòng Pháp chế mỗi sáng. Bạn xử lý thế nào?

Ngắn hạn: hạn mức token mỗi phút theo tenant ở gateway và hàng đợi có ưu tiên, để Tổng đài vượt hạn mức thì chính Tổng đài
xếp hàng. Giới hạn độ dài ngữ cảnh theo tenant nếu prompt dài là nguyên nhân. Trung hạn: xem lại kích thước cụm theo tải thật,
có thể dành riêng một GPU cho tenant lớn. Tôi đo trước khi sửa: độ trễ p95 của Pháp chế theo giờ, và tải của Tổng đài cùng
lúc, để có con số trình cho cả hai phòng.

## BYOC: nhà cung cấp vận hành trong tài khoản của khách mà không giữ "chìa khoá nhà" thế nào?

Tách control plane (tài khoản nhà cung cấp: phiên bản mong muốn, kênh phát hành, dashboard) và data plane (tài khoản khách:
toàn bộ ứng dụng, dữ liệu, khoá KMS của khách, một agent). Agent kéo lệnh đã ký từ control plane, khách không mở cổng vào và
cắt được bằng tường lửa ra. Quyền can thiệp tay qua cross-account role có ExternalId riêng mỗi khách, permission boundary do
khách đặt, phiên ngắn, mọi hành động nằm trong CloudTrail của khách. Mất control plane thì data plane chạy tiếp ở phiên bản
hiện tại.

## Tập đoàn có công ty con ở ba nước, mỗi nước có quy định lưu trữ. Embedding có bị ràng buộc không?

Có. Embedding của một tài liệu khôi phục được một phần nội dung và thường bị coi là dữ liệu suy ra từ dữ liệu cá nhân; log
câu hỏi chứa tên khách hàng; cache câu trả lời chứa nội dung. Tất cả nằm cùng vùng với tài liệu gốc. Model nền và metric số đã
tổng hợp thường không bị ràng buộc; model fine-tune trên dữ liệu của khách thì có, vì nó có thể làm lộ dữ liệu
huấn luyện. Kiến trúc là cell theo vùng, định tuyến theo vùng của dữ liệu, chỉ danh mục định tuyến
và số tổng hợp là toàn cục. Tôi luôn đưa phần này cho bộ phận pháp chế của khách xác nhận, không tự kết luận thay họ.

## Khách chỉ có 4G chập chờn ở nhà máy. On-prem hay air-gapped?

Cả hai bảo vệ được; điều bắt buộc là hệ thống chạy khi mất mạng, nên mọi thành phần phục vụ phải ở nhà máy. Chọn on-prem nếu
khách chấp nhận hệ thống tự kéo bản cập nhật khi có mạng (gói vẫn ký và kiểm như bundle offline); chọn air-gapped nếu an ninh
OT của nhà máy không cho thiết bị nào trên mạng sản xuất nói chuyện ra ngoài. Tôi hỏi bộ phận OT, không chỉ IT, vì họ thường
có quy định chặt hơn.

## Người phỏng vấn (đóng vai khách) im lặng sau khi bạn vẽ xong kiến trúc. Bạn làm gì?

Tôi không vẽ thêm. Tôi tóm lại thiết kế bằng ngôn ngữ của khách ("dữ liệu của anh chị nằm ở đây, chúng tôi chỉ thấy những con
số này, khi có bản mới thì đi đường này và ai duyệt"), rồi hỏi điều gì trong đó làm họ lo nhất. Im lặng thường là dấu hiệu
thiết kế chưa chạm vào nỗi lo thật (ban an ninh, chi phí, người vận hành). Câu hỏi đúng lúc đó lộ ra ràng buộc còn thiếu, và
người phỏng vấn chấm chính cách bạn xử lý khoảnh khắc này.
