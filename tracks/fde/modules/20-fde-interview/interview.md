# Câu hỏi phỏng vấn: các vòng phỏng vấn FDE

## Vì sao vòng phỏng vấn FDE có người phỏng vấn đóng vai khách ở gần như mọi vòng?

Vì việc hằng ngày của FDE là làm việc kỹ thuật trước mặt khách: đề không bao giờ đầy đủ, ràng buộc quan trọng nhất thường
không được nói ra, và có những việc mình không có quyền quyết. Vòng đóng vai chấm đúng những thứ đó: bạn có hỏi trước khi
làm, có nói rõ giả định, có cam kết điều làm được thay vì điều khách muốn nghe. Kỹ năng thuật toán vẫn được chấm, nhưng ở
mức "đủ để viết công cụ ở hiện trường", không ở mức thi đấu.

## Người phỏng vấn nói "khách muốn AI đọc hoá đơn". Năm phút đầu bạn làm gì?

Hỏi trước khi chia. Ba loại câu tôi hỏi đầu: khối lượng và dạng của đầu vào (bao nhiêu, định dạng nào, phần nào đã có cấu
trúc sẵn), đầu ra đi vào hệ thống nào và hệ thống đó nhận dữ liệu bằng cách nào, và dữ liệu có được rời hạ tầng của khách
không. Câu thứ nhất có thể làm một nhánh lớn của cây biến mất; câu thứ hai quyết phần tích hợp; câu thứ ba quyết mô hình chạy
ở đâu. Sau đó tôi vẽ cây theo dòng chảy của một đơn vị dữ liệu, nói rõ những gì tôi đang giả định cho phần chưa hỏi.

## Vì sao ước lượng theo khoảng [min, max] thay vì một con số?

Một con số giấu chỗ chưa biết. Khoảng rộng nói rằng còn một điều chưa biết, và gợi ngay việc cần làm để thu hẹp nó, thường
là một thí nghiệm một ngày trên dữ liệu mẫu. Khách và quản lý đọc được rủi ro từ độ rộng của khoảng. Để ra khoảng của cả dự
án, tôi không cộng hai đầu của các lá (ra một khoảng rộng vô lý và bỏ qua đường găng) mà chạy Monte Carlo trên ước lượng ba
điểm như [module 12 mục 4](../12-scoping-sequencing/README.md), rồi báo P50 và P80.

## Mốc đầu tiên nên là gì? Vì sao không phải "huấn luyện xong mô hình"?

Mốc đầu là việc nhỏ nhất khách tự kiểm được bằng dữ liệu của họ, thường là phần chắc chắn nhất của luồng chạy trên dữ liệu
thật và được đặt cạnh kết quả khách đang làm tay, để chính người dùng đếm được bao nhiêu dòng khớp. "Huấn luyện xong mô
hình" là việc khách không nhìn thấy và không kiểm được, nên những tuần đầu trôi qua mà không có niềm tin nào được xây.

## Ở vòng system design, người phỏng vấn đóng vai khách và không gợi ý gì. Bạn hỏi gì trước?

Tôi hỏi theo nhóm ràng buộc, mỗi câu một chuyện: quy mô và giờ cao điểm (con số), dữ liệu là gì và có gì không được đưa vào,
mạng ở các điểm xa, dữ liệu được đặt ở đâu, đội vận hành bên khách quen gì, độ trễ chấp nhận được, ngân sách. Mỗi câu trả
lời quyết một phần thiết kế: đội vận hành nhỏ và chưa dùng một nền tảng nào đó thì tôi không chọn nền tảng đó; mạng ở điểm
xa hay đứt thì cần một phần chạy cục bộ. Phần nào không hỏi kịp, tôi nói rõ giả định.

## Nếu người phỏng vấn trả lời "tuỳ anh" cho một câu hỏi làm rõ thì sao?

Tôi đặt một giả định có số, nói ra, và thiết kế để giả định đó dễ đổi. Ví dụ: "tôi giả định câu trả lời trung bình 200 token;
nếu dài gấp đôi thì cần thêm một GPU, phần còn lại không đổi". Người phỏng vấn thường chấm chính việc bạn nói ra giả định và
chỉ ra chỗ thiết kế nhạy với nó, không chấm con số bạn chọn.

## CTO của khách gọi họp sau sự cố, đang rất giận. Bạn mở đầu thế nào?

Tôi để người đó nói hết, rồi nhắc lại điều khách đã chịu bằng con số (bao lâu, ảnh hưởng tới bao nhiêu việc của họ), và nhận
phần lỗi của mình mà không vội giải thích kỹ thuật. Sau đó tôi hỏi từng chuyện cụ thể về việc đã xảy ra, mỗi lượt một chuyện.
Cơn giận thường là triệu chứng của vài lo ngại cụ thể; mỗi lo ngại cần một việc có người và ngày.

## Khách đòi bồi thường ngay trong cuộc họp. Bạn trả lời gì?

Tôi không hứa con số, vì tiền phạt theo hợp đồng không do nhóm triển khai quyết. Tôi nói rõ ai quyết (giám đốc kinh doanh
hoặc người ký hợp đồng bên tôi) và khi nào khách nhận văn bản trả lời, rồi ghi việc đó vào thư sau cuộc họp. Hứa một con
số mình không có quyền là cách chắc chắn nhất để mất niềm tin lần thứ hai.

## Kể về một lần bạn sai ở chỗ khách.

Khung tôi dùng: việc gì, tôi sai ở đâu (một câu, không đổ cho người khác), tôi làm gì ngay lúc đó, và tôi đổi gì để nó không
lặp lại, có số. Câu chuyện hay gặp ở FDE là đổi một cấu hình mà bỏ qua bước kiểm tra, khách phát hiện trước mình; phần đáng
kể là quay lui nhanh và đưa bước kiểm tra đó vào quy trình tự động. Phần "đã đổi gì" quan trọng hơn phần "đã sai gì".

## Kể về một lần bạn nói "không" với khách.

Tôi chọn câu chuyện có lựa chọn thay thế: từ chối một yêu cầu sát hạn chót, nhưng đưa ra một đường khác cho khách thấy được
giá trị sớm. Người phỏng vấn nghe hai thứ: lý do từ chối dựa trên cam kết với ai (thường là một mốc mà cấp trên của khách đã
chốt), và quan hệ sau đó ra sao, bằng một việc cụ thể khách đã làm.

## Vì sao câu chuyện behavioral cần "tôi" thay vì "chúng tôi"?

Vì người phỏng vấn đang tuyển bạn, không tuyển đội của bạn. "Chúng tôi đã cải thiện độ chính xác" không cho biết bạn viết
eval, chọn ngưỡng hay chỉ ngồi họp. Tôi nói "tôi" cho phần mình làm, gọi tên vai trò cho phần người khác. Nói rõ ranh giới
đó cũng cho thấy bạn biết làm việc nhóm.

## Bạn làm take-home thế nào khi biết có test ẩn?

Tôi coi mỗi câu trong spec là một ca test và viết chúng trước khi viết code, đặc biệt các câu về dòng hỏng, định dạng lạ và
lỗi đầu vào. Tôi tách phần đọc dòng khỏi phần đếm để test riêng được, đọc file dạng bytes để một byte hỏng không làm sập cả
chương trình, và viết README nêu giả định ở chỗ spec không nói. Test ẩn thường chỉ là những câu trong spec mà người làm đọc
lướt.

## Trong vòng coding 45 phút, bạn bí ở bài thứ hai. Bạn làm gì?

Nói ra lời giải vét cạn và độ phức tạp của nó, viết nó nếu còn thời gian, rồi chỉ ra chỗ nó chậm và cấu trúc dữ liệu nào có
thể gỡ chỗ đó. Một lời giải O(n²) đúng, có test ca biên, kèm một câu nói rõ cấu trúc dữ liệu sẽ dùng để làm nhanh hơn, được
chấm cao hơn một lời giải nhanh dở dang không chạy.

## Portfolio FDE nên có gì? Bạn chọn gì từ một dự án 16 milestone?

Ba sản phẩm, phủ ba loại việc: hạ tầng ở site khách (cài air-gapped, chạy không có quyền admin), niềm tin (eval chống bịa,
nâng cấp có ngưỡng chặn), khách và tiền (scoping, ROI, bàn giao). Mỗi sản phẩm có vấn đề của khách, quyết định của tôi và
phương án đã bỏ, bằng chứng trong repo có số, và điều tôi sẽ làm khác. Người phỏng vấn đọc trong 10 phút, nên tóm tắt một
đoạn ở đầu quan trọng hơn chiều dài.

## Bạn có bốn tuần trước buổi phỏng vấn. Bạn chuẩn bị thế nào?

Đo trước: làm lại một bài mỗi loại vòng và ghi điểm, rồi dồn giờ vào vòng yếu nhất. Mỗi tuần có chỉ tiêu kiểm được bằng số
(số bài qua trong thời gian giới hạn, số ràng buộc hỏi ra được), và ít nhất hai buổi thử với người thật có đổi vai. Tuần có buổi thật thì không học bài mới: ôn bốn câu STAR và portfolio, ngủ đủ.
