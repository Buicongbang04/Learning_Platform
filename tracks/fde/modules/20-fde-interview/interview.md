# Câu hỏi phỏng vấn: các vòng phỏng vấn FDE

## Vì sao vòng phỏng vấn FDE có người phỏng vấn đóng vai khách ở gần như mọi vòng?

Vì việc hằng ngày của FDE là làm việc kỹ thuật trước mặt khách: đề không bao giờ đầy đủ, ràng buộc quan trọng nhất thường
không được nói ra, và có những việc mình không có quyền quyết. Vòng đóng vai chấm đúng những thứ đó: bạn có hỏi trước khi
làm, có nói rõ giả định, có cam kết điều làm được thay vì điều khách muốn nghe. Kỹ năng thuật toán vẫn được chấm, nhưng ở
mức "đủ để viết công cụ ở hiện trường", không ở mức thi đấu.

## Người phỏng vấn nói "khách muốn AI đọc hoá đơn". Năm phút đầu bạn làm gì?

Hỏi trước khi chia. Ba câu tôi hỏi đầu: bao nhiêu hoá đơn mỗi tháng và bao nhiêu phần trăm là hoá đơn điện tử có XML, hoá
đơn đi vào hệ thống nào (ERP có API không), và dữ liệu có được rời máy chủ của khách không. Câu thứ nhất có thể xoá nửa cây
việc; câu thứ hai quyết phần tích hợp; câu thứ ba quyết dùng mô hình ở đâu. Sau đó tôi vẽ cây theo dòng chảy của một hoá
đơn, nói rõ những gì tôi đang giả định cho phần chưa hỏi.

## Vì sao ước lượng theo khoảng [min, max] thay vì một con số?

Một con số giấu chỗ chưa biết. Khoảng 5–15 ngày cho phần đọc PDF nói rằng tôi chưa biết tỉ lệ ảnh chụp bằng điện thoại, và
gợi ngay việc cần làm: chạy thử một ngày trên 50 tệp mẫu. Khách và quản lý đọc được rủi ro từ độ rộng của khoảng. Tôi cộng
khoảng của các lá để ra khoảng của dự án, và báo cả hai đầu, không chỉ đầu thấp.

## Mốc đầu tiên nên là gì? Vì sao không phải "huấn luyện xong mô hình"?

Mốc đầu là việc nhỏ nhất khách tự kiểm được bằng dữ liệu của họ. Với bài hoá đơn, đó là đọc XML và đặt cạnh số kế toán đã
nhập tay: không cần AI, rủi ro thấp, và kế toán trưởng tự đếm được bao nhiêu dòng khớp. "Huấn luyện xong mô hình" là việc
khách không nhìn thấy và không kiểm được, nên hai tuần đầu trôi qua mà không có niềm tin nào được xây.

## Ở vòng system design, người phỏng vấn đóng vai khách và không gợi ý gì. Bạn hỏi gì trước?

Tôi hỏi theo nhóm ràng buộc, mỗi câu một chuyện: quy mô và giờ cao điểm (con số), dữ liệu là gì và có gì không được đưa vào,
mạng ở các điểm xa, dữ liệu được đặt ở đâu, đội vận hành bên khách quen gì, độ trễ chấp nhận được, ngân sách. Mỗi câu trả
lời quyết một phần thiết kế: đội IT bốn người chưa dùng Kubernetes thì tôi loại Kubernetes; 4G hay đứt thì cần bản cục bộ ở
máy quầy. Phần nào không hỏi kịp, tôi nói rõ giả định.

## Nếu người phỏng vấn trả lời "tuỳ anh" cho một câu hỏi làm rõ thì sao?

Tôi đặt một giả định có số, nói ra, và thiết kế để giả định đó dễ đổi. Ví dụ: "tôi giả định câu trả lời trung bình 200 token;
nếu dài gấp đôi thì cần thêm một GPU, phần còn lại không đổi". Người phỏng vấn thường chấm chính việc bạn nói ra giả định và
chỉ ra chỗ thiết kế nhạy với nó, không chấm con số bạn chọn.

## CTO của khách gọi họp sau sự cố, đang rất giận. Bạn mở đầu thế nào?

Tôi để anh nói hết, rồi nhắc lại điều anh đã chịu bằng con số ("6 tiếng ngừng giữa tuần chốt sổ, hơn 200 hợp đồng phải rà
tay"), và nhận phần lỗi của mình mà không giải thích kỹ thuật vội. Sau đó tôi hỏi từng chuyện cụ thể: anh biết tin bằng cách
nào, anh phải báo cho ai, hợp đồng ràng buộc gì, chuyện này đã từng xảy ra chưa. Cơn giận thường là triệu chứng của vài lo
ngại cụ thể; mỗi lo ngại cần một việc có người và ngày.

## Khách đòi bồi thường ngay trong cuộc họp. Bạn trả lời gì?

Tôi không hứa con số, vì tiền phạt theo hợp đồng không do nhóm triển khai quyết. Tôi nói rõ ai quyết (giám đốc kinh doanh
hoặc người ký hợp đồng bên tôi) và khi nào khách nhận văn bản trả lời, rồi ghi việc đó vào thư sau cuộc họp. Hứa một con
số mình không có quyền là cách chắc chắn nhất để mất niềm tin lần thứ hai.

## Kể về một lần bạn sai ở chỗ khách.

Khung tôi dùng: việc gì, tôi sai ở đâu (một câu, không đổ cho người khác), tôi làm gì ngay lúc đó, và tôi đổi gì để nó không
lặp lại, có số. Ví dụ: tôi đổi cấu hình cắt đoạn mà không chạy eval, độ chính xác rơi từ 87% xuống 71%; tôi nói thẳng lỗi
trong buổi họp, quay lui trong 40 phút, và đưa bộ eval 200 câu vào CI. Phần "đã đổi gì" quan trọng hơn phần "đã sai gì".

## Kể về một lần bạn nói "không" với khách.

Tôi chọn câu chuyện có lựa chọn thay thế: không nhận thêm tính năng hai tuần trước go-live, nhưng đề nghị go-live đúng ngày
và tự làm demo tính năng đó trên dữ liệu thật của họ ngay tuần đó. Người phỏng vấn nghe hai thứ: lý do từ chối dựa trên
cam kết với ai (ở đây là ngày Ban Giám đốc khách đã chốt), và quan hệ sau đó ra sao (khách giới thiệu chúng tôi cho phòng
khác).

## Vì sao câu chuyện behavioral cần "tôi" thay vì "chúng tôi"?

Vì người phỏng vấn đang tuyển bạn, không tuyển đội của bạn. "Chúng tôi đã cải thiện độ chính xác" không cho biết bạn viết
eval, chọn ngưỡng hay chỉ ngồi họp. Tôi nói "tôi" cho phần mình làm, gọi tên vai trò cho phần người khác ("đội giao diện
thêm nút xem nguồn"). Nói rõ ranh giới đó cũng cho thấy bạn biết làm việc nhóm.

## Bạn làm take-home thế nào khi biết có test ẩn?

Tôi coi mỗi câu trong spec là một ca test và viết chúng trước khi viết code, đặc biệt các câu về dòng hỏng, định dạng lạ và
lỗi đầu vào. Tôi tách phần đọc dòng khỏi phần đếm để test riêng được, đọc file dạng bytes để một byte hỏng không làm sập cả
chương trình, và viết README nêu giả định ở chỗ spec không nói. Test ẩn thường chỉ là những câu trong spec mà người làm đọc
lướt.

## Trong vòng coding 45 phút, bạn bí ở bài thứ hai. Bạn làm gì?

Nói ra lời giải vét cạn và độ phức tạp của nó, viết nó nếu còn thời gian, rồi chỉ ra chỗ nó chậm và cấu trúc dữ liệu nào có
thể gỡ chỗ đó. Một lời giải O(n²) đúng, có test ca biên, và một câu "chỗ này cần cửa sổ trượt với deque đơn điệu, tôi chưa kịp
viết" được chấm cao hơn một lời giải O(n) dở dang không chạy.

## Portfolio FDE nên có gì? Bạn chọn gì từ một dự án 16 milestone?

Ba sản phẩm, phủ ba loại việc: hạ tầng ở site khách (cài air-gapped, chạy không có quyền admin), niềm tin (eval chống bịa,
nâng cấp có ngưỡng chặn), khách và tiền (scoping, ROI, bàn giao). Mỗi sản phẩm có vấn đề của khách, quyết định của tôi và
phương án đã bỏ, bằng chứng trong repo có số, và điều tôi sẽ làm khác. Người phỏng vấn đọc trong 10 phút, nên tóm tắt một
đoạn ở đầu quan trọng hơn chiều dài.

## Bạn có bốn tuần trước buổi phỏng vấn. Bạn chuẩn bị thế nào?

Đo trước: làm lại một bài mỗi loại vòng và ghi điểm, rồi dồn giờ vào vòng yếu nhất. Mỗi tuần có chỉ tiêu kiểm được ("qua
cả ba hàm mock DSA trong 45 phút", "hỏi ra 6/7 dữ kiện ở vòng system design giả"), và ít nhất hai buổi thử với người thật có
đổi vai. Tuần có buổi thật thì không học bài mới: ôn bốn câu STAR và portfolio, ngủ đủ.
