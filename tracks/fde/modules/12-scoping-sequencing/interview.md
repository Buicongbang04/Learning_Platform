# Câu hỏi phỏng vấn: scoping, sequencing và trade-off

## Bạn viết phạm vi kỹ thuật cho một pilot thế nào?

Năm phần: trong phạm vi (làm gì, cho ai, trên dữ liệu nào), ngoài phạm vi (kể cả những thứ khách đã nhắc rồi bỏ), giả định
(hạ tầng, dữ liệu, người), việc của khách có tên người và ngày hạn, và tiêu chí nghiệm thu đo được. Mỗi mục trong phạm vi
truy được về một câu khách đã nói trong discovery. Tôi coi phần "ngoài phạm vi" quan trọng ngang phần "trong", vì tranh
cãi cuối dự án gần như luôn đến từ thứ không ai viết là không làm.

## Vì sao không hứa một ngày đơn? Bạn báo lịch thế nào?

Ngày đơn thường là tổng các ước lượng "khả năng cao nhất", và con số đó lạc quan theo hai cách: việc trễ dễ hơn sớm, và
nhánh song song phải chờ nhánh chậm nhất. Tôi lấy ba điểm cho mỗi việc, chạy Monte Carlo trên đồ thị phụ thuộc với seed cố
định, rồi báo P80 cho khách và lập kế hoạch nội bộ theo P50. Khoảng giữa hai con số là buffer của dự án. Tôi cũng nói con
số giả định gì, ví dụ không giới hạn số người làm song song.

## P50 và P80 khác nhau thế nào, và vì sao P80 của tổng không bằng tổng các P80?

P50 là mốc mà một nửa số lần mô phỏng xong trước nó, P80 là mốc của 80% số lần. Cộng P80 của từng việc trong một chuỗi cho
ra con số quá bi quan, vì hiếm khi mọi việc cùng rơi vào đuôi xấu. Với hai nhánh song song thì ngược lại: tính theo `m` thì
quá lạc quan, vì ngày gặp là ngày của nhánh chậm hơn. Vì vậy phải mô phỏng cả đồ thị, không cộng percentile.

## Vì sao làm việc rủi ro cao trước, dù khách chưa thấy giá trị của nó?

Rủi ro gỡ sớm thì còn thời gian đổi hướng. Nếu tuần ba mới biết hệ thống danh tính của khách không cấp claim nhóm, mọi việc
phân quyền và đào tạo phải làm lại, và không còn thời gian. Tôi sắp theo phụ thuộc trước, rồi trong những việc sẵn sàng thì
rủi ro cao trước, giá trị cao trước khi cùng mức rủi ro. Việc khách thấy rõ (giao diện, báo cáo) an toàn để sau. Tôi nói
thẳng thứ tự này với sponsor để họ không ngạc nhiên khi tuần đầu "chưa thấy gì".

## Khách nói "cả danh sách này đều là must". Bạn làm gì?

Tôi cộng ước lượng của danh sách và đặt cạnh năng lực, trước mặt khách. Rồi hỏi với từng mục: thiếu nó thì pilot có còn
nghĩa, có được phép chạy không. Must thật là thứ có câu trong quy định, hợp đồng hay tiêu chí nghiệm thu, cộng những thứ
chúng phụ thuộc. Phần còn lại là should hay could, và won't có lý do. Tôi giữ phần trống làm dự phòng, vì ở chỗ khách luôn
có việc chờ mở mạng, chờ duyệt. Khách thường đồng ý khi thấy con số, không đồng ý khi chỉ nghe "không kịp".

## Tiêu chí nghiệm thu tốt trông thế nào? Cho một ví dụ hỏng và cách sửa.

Hỏng: "hệ thống tìm đúng tài liệu và trả lời nhanh". Sửa: "tỉ lệ tìm ra đúng đoạn (`clause_recall`) ≥ 0,85 trên bộ 60
câu có nhãn do Phòng Điều dưỡng viết, chạy 2 lần, lấy lần thấp nhất" và "P90 thời gian trả lời ≤ 15 giây, đo từ histogram
trên /metrics trong 7 đêm trực". Mỗi tiêu chí có chỉ số, ngưỡng số, chiều so, nguồn đo có thật, cách đo và người chạy. Thêm phần "khi không đạt":
bao nhiêu ngày sửa, đo lại thế nào.

## Khách giữa pilot đòi thêm một tính năng lớn. Bạn trả lời ngay trong buổi họp thế nào?

Tôi không nói "được" hay "không" tại chỗ. Tôi ghi nhận, hỏi quy mô vấn đề phía sau (bao nhiêu câu hỏi, bao nhiêu người bị
ảnh hưởng), và hẹn một change request trong một hai ngày. Trong đó có P80 hiện tại và P80 của từng phương án tính cùng
cách, ít nhất hai phương án (làm đủ và dời ngày, dời yêu cầu, thu nhỏ yêu cầu), đề xuất, người quyết theo hợp đồng, hạn
quyết định và mặc định khi quá hạn.

## Kỹ sư bên khách nhắn thẳng cho bạn "thêm giúp một cột nhỏ thôi". Bạn làm gì?

Việc nhỏ đó vẫn là thay đổi phạm vi, và nhiều việc nhỏ như vậy ăn hết buffer mà không ai quyết. Tôi cảm ơn, ghi vào danh
sách yêu cầu với nguồn, ước lượng. Nếu nó thật sự nhỏ và nằm ngoài đường găng, tôi gom vào lần cập nhật phạm vi kế tiếp để
sponsor thấy và gật đầu bằng văn bản. Nếu nó chạm đường găng thì nó đi qua change request như mọi thay đổi khác. Tôi không
làm "tiện tay" rồi để sponsor phát hiện sau.

## Sponsor đòi bỏ bước kiểm thử bảo mật để kịp ngày ra mắt. Bạn trả lời thế nào?

Tôi không đổi chất lượng ngầm, và bảo mật không phải góc mà FDE hay sponsor của một khối được tự bỏ. Tôi đưa phương án đổi
góc khác: mở trước cho nhóm đã qua kiểm thử, dời ngày cho nhóm còn lại, hoặc bớt phạm vi. Nếu sponsor vẫn muốn bỏ, quyết
định đó phải được người chịu trách nhiệm bảo mật bên khách ký bằng văn bản. Tôi ghi rủi ro vào tài liệu. Chi tiết
escalation nằm ở module 14.

## Thêm người vào dự án có rút ngắn lịch không?

Ít hơn người ta nghĩ, và có khi làm dài thêm. Người mới cần làm quen với hạ tầng và quy trình của khách; người cũ mất thời
gian hướng dẫn; việc trên đường găng thường không chia nhỏ được, và ở chỗ khách còn cần thêm tài khoản, thêm quyền truy
cập. Thêm người hiệu quả nhất khi có những việc song song tách bạch nằm ngoài đường găng, và khi người đó tới sớm.

## Pilot đạt nghiệm thu, sponsor muốn bật cho cả công ty ngay tuần sau. Bạn đề xuất gì?

Tôi liệt kê những điều pilot chưa chứng minh: tải thật với nhiều người cùng lúc, dữ liệu khó (bản scan, định dạng lạ),
phân quyền nhiều nhóm, kiểm thử bảo mật, khách tự vận hành và tự khôi phục. Rồi chia thành giai đoạn, mỗi giai đoạn chứng
minh vài điều và có tiêu chí thoát đo được, người quyết, đường lui. Những việc chờ lâu ngoài tay đội (mua GPU, lịch kiểm
thử) khởi động ngay. Lịch báo theo khoảng P50/P80, mở dần từng nhóm người dùng.

## Bạn xử lý thế nào khi việc của khách (mở firewall, tạo client OIDC) trễ và kéo cả lịch?

Việc đó phải có tên người và ngày hạn trong SOW ngay từ đầu, và nằm trong đồ thị ước lượng như mọi việc khác. Khi nó trễ,
tôi chạy lại ước lượng, báo sponsor P80 mới kèm nguyên nhân bằng tên việc, không bằng lời trách. Tôi đề xuất việc làm được
trong lúc chờ (dựng trên môi trường thử, viết bộ eval) và hỏi sponsor có muốn tôi nhờ cấp quản lý của người đó không. Ghi
rõ như vậy để buổi nghiệm thu không biến thành tranh cãi "ai làm trễ".

## Kế hoạch của bạn có chu trình phụ thuộc. Làm sao chuyện đó xảy ra và bạn gỡ thế nào?

Thường là hai người viết hai phần kế hoạch: một người ghi "SSO chờ bộ eval để có tài khoản thử", người kia ghi "eval chờ
SSO để đăng nhập". Công cụ sắp việc phải báo chu trình bằng tên việc, không chỉ "lỗi". Gỡ bằng cách tách một việc thành hai
(tài khoản thử tạm, rồi SSO thật), hoặc hỏi xem một phụ thuộc có thật sự cứng không. Chu trình gần như luôn là dấu hiệu
một giả định chưa ai nói ra.

## Bạn đo xem ước lượng của mình có tốt không bằng cách nào?

Ghi ước lượng ba điểm và ngày xong thật của từng việc qua nhiều dự án. Nếu ước lượng hiệu chỉnh tốt, khoảng 80% việc xong
trước P80 của chính nó; nếu chỉ 50% thì tôi đang lạc quan có hệ thống và phải nới `p`. Tôi cũng xem việc nào hay vượt: thường
là việc phụ thuộc người của khách và việc tích hợp với hệ thống của họ. Lần sau, những việc đó có `p` rộng hơn và được bắt
đầu sớm hơn.
