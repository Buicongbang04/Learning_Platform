# Câu hỏi phỏng vấn: giao tiếp, stakeholder và feedback loop

## Tuần đầu ở một khách mới, bạn làm gì để biết ai thật sự quyết định?

Tôi hỏi quy trình trước, người sau: "trước khi hệ thống này phục vụ người dùng, nó phải qua những ai, những cổng nào?". Câu
trả lời thường lộ ra những người không có mặt ở kick-off: CAB của IT, người phụ trách an toàn thông tin, pháp chế, mua
sắm. Rồi tôi xin xem giấy tờ quyền: quyết định uỷ quyền, quy chế duyệt chi, quy chế an toàn thông tin. Tôi vẽ lưới
influence/interest và một RACI nháp cho năm, sáu quyết định sắp tới, rồi kiểm lại với sponsor: "với việc ký phụ lục dữ
liệu, chị chốt hay phải trình Giám đốc?". Bản đồ này tôi cập nhật hai tuần một lần.

## Vì sao RACI chỉ được có một A cho mỗi quyết định?

Vì A là người nói "có" hoặc "không" cuối cùng. Hai người cùng là A thì mỗi người nghĩ người kia đã quyết, hoặc một người
quyết rồi người kia lật lại. "Ban chỉ đạo" cũng không phải A: ban họp và cho ý kiến, nhưng luôn có một người chốt và ký.
Tôi hỏi thẳng "ai ký?" và ghi người đó. Những người còn lại có ý kiến thật thì là C, chỉ cần biết thì là I.

## Khách nói "anh Tuấn bên IT đồng ý rồi, cứ cài đi". Bạn làm gì?

Tôi cảm ơn và hỏi một câu: việc cài lên máy chủ này có cần CAB duyệt cửa sổ bảo trì không, và anh Tuấn đồng ý với tư cách
gì. Nếu quy trình của khách cần một phiếu thay đổi được duyệt, "đồng ý miệng" không bảo vệ ai khi có sự cố. Tôi xin phiếu
hoặc email xác nhận có số phiếu, rồi mới cài. Việc này mất thêm một ngày nhưng tránh tình huống sự cố xảy ra và không ai
nhớ đã cho phép.

## RAG của bạn tuần nào cũng xanh, rồi tuần trước go-live chuyển đỏ. Sponsor hỏi vì sao. Bạn trả lời gì, và sửa thế nào?

Tôi nhận lỗi trước: màu đó do cảm giác chứ không do quy tắc, và tôi đã báo trễ. Rồi tôi sửa cách làm: viết quy tắc màu
ra giấy và gửi sponsor duyệt (mốc trễ bao nhiêu ngày là vàng, là đỏ; rủi ro mức cao không có người phụ trách là đỏ; chi
vượt bao nhiêu là đỏ), tính màu từ nhật ký dự án chứ không từ trí nhớ, và ghi kèm driver cho mỗi chiều không xanh. Từ đó
màu có thể tranh luận được, vì ai cũng tính lại được.

## Màu vàng có nghĩa gì trong status update của bạn?

Vàng nghĩa là có thứ đang lệch, nhóm tự xử lý được, nhưng nếu không xử lý trước một ngày cụ thể thì sẽ đỏ. Mỗi màu vàng có
driver, người phụ trách và ngày thoát vàng. Vàng không phải chỗ để trốn: nếu một chiều vàng ba tuần liền mà không có ngày
thoát, nó là đỏ.

## Bạn biết go-live sẽ trễ, nhưng chưa có giải pháp. Báo ngay hay đợi?

Báo ngay khi có ít nhất một phương án và một con số ảnh hưởng, kể cả chưa hoàn hảo. Sponsor cần thời gian báo lên trên và
xoay xở; mỗi ngày tôi đợi là một ngày họ mất. Email mở bằng ngày mới hoặc khoảng ngày, rồi nguyên nhân (nhận phần của
mình), ảnh hưởng bằng số, phương án có ngày và giá, quyết định cần từ họ và hạn có thật. Nếu chưa có ngày chắc chắn, tôi
nói ngày nào sẽ có.

## Lỗi làm trễ nằm trong sản phẩm của công ty bạn. Bạn có nói thẳng với khách không?

Có. Khách sẽ biết, từ báo cáo kiểm thử hay từ người khác; nghe từ tôi trước thì tôi giữ được lòng tin. Tôi nói lỗi là gì
bằng sự việc, không dùng chữ chung chung như "phát sinh kỹ thuật", nói bản sửa xong khi nào, và nếu công ty tôi gây ra chi
phí phát sinh cho khách thì tôi đưa việc ai chịu chi phí lên quản lý tài khoản của mình, không tự hứa.

## Sponsor muốn bỏ bước kiểm lại an toàn để kịp ngày có đoàn kiểm tra. Bạn làm gì?

Tôi tách mục tiêu thật (đoàn thấy hệ thống chạy) khỏi giải pháp sponsor nghĩ ra (go-live sớm, bỏ kiểm). Tôi nói rõ ngay
là không đưa hệ thống chưa kiểm lên môi trường thật, với lý do không phải ý kiến của tôi: quy chế của khách, hợp đồng của
công ty tôi, và rủi ro cho dữ liệu của họ. Rồi tôi đưa cách đạt mục tiêu: demo trên máy riêng với dữ liệu đã che, hoặc cách
rút ngắn đường kiểm lại nếu người có quyền đồng ý. Tôi báo sponsor là sẽ báo quản lý của mình, và gửi ghi chú escalation
đủ dữ kiện để quản lý gọi lại sponsor. Tôi không vòng qua sponsor để báo người phụ trách an toàn hay giám đốc của khách.

## Escalation khác "mách cấp trên" ở đâu?

Ở thứ tự và ở người nhận. Escalation đúng nói thẳng với người liên quan trước, báo họ là sẽ đưa việc lên và lên ai, rồi đi
lên phía công ty mình (quản lý tài khoản, quản lý dự án) để quản lý hai phía nói với nhau. Ghi chú escalation có tình
huống, điều đã nói, rủi ro, việc cần người nhận làm và hạn. Mách cấp trên là vòng qua người ta, thường thẳng lên cấp cao
của khách, không cho họ cơ hội giải quyết trước.

## Runbook của bạn đúng trên máy bạn nhưng người trực của khách làm theo thì hỏng. Bạn sửa quy trình viết runbook thế nào?

Tôi coi runbook là mã: chạy thử trước khi bàn giao, bởi người không phải tôi, hoặc bằng script lấy từng khối lệnh ra chạy
mỗi khối một phiên mới, dừng ở lỗi đầu tiên. Cách đó bắt được các lỗi hay gặp: khối sau dựa vào biến hay thư mục của khối
trước, `sleep` cố định thay vì vòng chờ có điều kiện, thiếu bước kiểm đầu vào trước khi xoá hay ghi đè, và kết thúc mà
không kiểm như người dùng thấy. Tôi chạy lại runbook trên môi trường giống khách mỗi khi sản phẩm hay hạ tầng đổi.

## README bàn giao cho đội vận hành của khách cần có gì?

Hệ thống làm gì và không làm gì; thành phần nào chạy ở đâu; ai sở hữu từng phần phía khách; cách kiểm hệ thống khoẻ; secret
nằm ở đâu và ai giữ (không ghi chính secret); runbook nào cho sự cố nào; lỗi đã biết và cách vòng; lịch sao lưu và lần
khôi phục thử gần nhất; người liên hệ phía nhà cung cấp và thời hạn hỗ trợ. Thước đo: đội mới vận hành được một tháng mà
không cần gọi tôi.

## Bạn có 30 ticket từ bốn khách. Làm sao chọn một vấn đề để đề xuất với nhóm sản phẩm?

Tôi đọc hết từng ticket và gom theo nguyên nhân phía sản phẩm, không theo câu chữ. Với mỗi nhóm tôi đếm số ticket, số khách,
và ghi mức: chặn hẳn không có cách vòng, có cách vòng, hay chỉ phiền; và có khách nào báo sẽ bỏ sản phẩm không. Vấn đề số
1 là vấn đề tôi bảo vệ được bằng các dữ kiện đó, không nhất thiết là vấn đề có nhiều ticket nhất hay do người chức cao
nhất gửi. Đề xuất gồm hiện tượng, bằng chứng (mã ticket, số khách), thiệt hại, thay đổi đề xuất kèm chỉ số đo, và vì sao
nó đứng trên vấn đề số 2.

## Khách hỏi "bao giờ sửa?" cho một lỗi nhóm sản phẩm chưa xếp lịch. Bạn trả lời gì?

Tôi không hứa ngày mà nhóm sản phẩm chưa nhận. Tôi nói điều tôi biết chắc: lỗi đã được ghi nhận với bằng chứng từ khách của
họ và các khách khác, tôi đã đề xuất nó với nhóm sản phẩm, và ngày nào tôi sẽ báo lại kết quả xếp lịch. Nếu có cách vòng,
tôi đưa cách vòng. Rồi tôi báo lại đúng ngày đã hẹn, kể cả khi câu trả lời là "chưa có trong quý này".

## Khách muốn xem demo trước Ban Giám đốc tuần sau. Bạn chuẩn bị gì?

Tôi hỏi Ban Giám đốc cần thấy gì để quyết điều gì, rồi demo đúng workflow đó bằng dữ liệu giống của khách và câu hỏi họ đã
hỏi trong khảo sát, không demo danh sách tính năng. Tôi viết kịch bản, chạy thử trên đúng máy sẽ demo, chuẩn bị đường lùi
(bản ghi màn hình) khi mạng hay model chậm, và để một người dùng của khách tự hỏi thay vì tôi. Không demo trên dữ liệu thật
ở môi trường chưa được phép. Kết thúc bằng câu hỏi về quyết định cần đưa ra, không bằng "còn câu hỏi nào không?".
