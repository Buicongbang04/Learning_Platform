# Câu hỏi phỏng vấn: business acumen, ROI và AI impact

## Trước khi tính ROI cho một khách mới, bạn hỏi những gì?

Tôi hỏi việc nào hệ thống chạm vào, mỗi tháng có bao nhiêu việc như vậy, mỗi việc mất bao lâu và ai đang đo, chi phí đầy
đủ một giờ công (con số của Nhân sự, không phải lương chia giờ), lỗi nào đang xảy ra và mỗi lỗi tốn bao nhiêu (con số của
Tài chính hay Kiểm toán). Về phía chi phí: hạ tầng có sẵn hay phải mua, ai vận hành, hợp đồng hỗ trợ. Cuối cùng là quy
trình duyệt: ai duyệt khoản chi cỡ này, theo lãi suất chiết khấu nào, đánh giá trên mấy năm, và buổi duyệt gần nhất là
khi nào. Mỗi giả định tôi ghi kèm nguồn và người cung cấp.

## Hoàn vốn và NPV khác nhau thế nào? Khi nào chúng mâu thuẫn?

Hoàn vốn là số tháng để dòng tiền cộng dồn bù được khoản đầu tư, thường không chiết khấu. NPV là tổng dòng tiền đã chiết
khấu về hiện tại trừ khoản đầu tư. Chúng mâu thuẫn khi hoàn vốn gần sát thời gian đánh giá: hoàn vốn 34 tháng trên mô
hình 3 năm nghe như "kịp", nhưng tiền năm thứ ba bị chiết khấu nên NPV có thể âm. Hoàn vốn cũng không thấy gì sau mốc
hoàn vốn. Tôi báo cả hai và nói rõ quy ước: đầu tư ở năm 0, dòng tiền cuối mỗi năm, lãi suất do phòng tài chính của khách
cho.

## Vì sao không trừ khấu hao khi tính NPV?

Khấu hao là cách kế toán chia tiền mua máy ra nhiều năm để báo cáo lãi lỗ. Trong NPV, tiền mua máy đã tính một lần ở năm
0. Trừ thêm khấu hao trong dòng tiền hằng năm là trừ tiền máy hai lần, làm NPV thấp hơn thật. Khấu hao vẫn có chỗ của
nó: chi phí năm theo sổ sách, con số mà CFO so với lợi ích năm trong báo cáo lãi lỗ. Và nếu khách đánh giá sau thuế, khấu
hao quay lại dòng tiền theo một cách khác: nó làm giảm thuế phải nộp (tấm chắn thuế bằng khấu hao × thuế suất). Mô hình
trước thuế bỏ qua cả thuế lẫn tấm chắn đó; tôi ghi rõ mô hình là trước hay sau thuế. Tôi giữ hai góc nhìn tách bạch trong
mô hình và trong tờ trình.

## Khách nói "hệ thống giúp tiết kiệm 2.000 giờ mỗi năm, nhân với lương là ra tiền". Bạn phản hồi thế nào?

Tôi hỏi hai điều. Một: 2.000 giờ đó đi đâu. Giờ tiết kiệm chỉ thành tiền khi được dùng vào việc khác có giá trị, khi bớt
tuyển người theo kế hoạch, hay khi giảm giờ làm thêm. Nếu không, đó là thời gian rảnh, có giá trị nhưng không nằm trên
dòng tiền. Hai: "lương" là con số nào. Chi phí đầy đủ một giờ gồm bảo hiểm và phúc lợi, thường cao hơn lương chia giờ
30–50%. Tôi ghi rõ giả định nào được dùng và để phòng tài chính của khách quyết định có tính phần đó không.

## Bạn đo baseline thế nào khi khách chưa có số liệu nào?

Tôi viết kế hoạch đo trước khi cài đặt: đơn vị (phút mỗi hợp đồng, mỗi hoá đơn), đồng hồ bắt đầu và kết thúc ở đâu, ai ghi,
loại việc nào, bao lâu (ít nhất một chu kỳ nghiệp vụ, tránh tuần cao điểm hay nghỉ lễ), và quy tắc loại dữ liệu viết sẵn
(dòng ghi lỗi, ngoại lai theo từng loại việc). Tôi tính cỡ mẫu cần để sai số nhỏ hơn mức tiết kiệm mình định hứa. Nếu
khách không cho đo đủ lâu, tôi nói con số baseline có khoảng rộng và mọi con số tiết kiệm sau đó cũng vậy. Baseline được
khách ký xác nhận trước khi bật hệ thống.

## Vì sao quy tắc loại ngoại lai phải viết trước khi nhìn kết quả?

Vì trên cùng một log, quy tắc khác nhau cho trung bình khác nhau, có khi lệch hơn chính mức tiết kiệm cần đo. Chọn quy
tắc sau khi thấy số là chọn con số mình muốn, dù không cố ý. Tôi viết quy tắc vào kế hoạch đo, áp đúng như vậy cho cả
trước và sau, và báo số dòng bị loại kèm lý do. Tôi cũng rào ngoại lai theo từng loại việc, vì việc dài thật (hợp đồng
phức tạp) không phải lỗi ghi.

## Dashboard nói "nhanh hơn 35% từ khi bật AI". Khách muốn đưa con số đó lên ban giám đốc. Bạn làm gì?

Tôi không phủ nhận ngay, mà hỏi con số so cái gì với cái gì: nhóm nào, giai đoạn nào, loại việc nào, đồng hồ đo phần
nào. Rồi tôi tìm một nhóm chưa dùng AI trong cùng giai đoạn để trừ phần thay đổi chung (mùa vụ, loại việc). Tôi kiểm
thêm chất lượng: tỉ lệ bị trả lại sửa có tăng không. Sau đó tôi đưa khách một câu thay thế có khoảng và phạm vi, kèm kế
hoạch đo để có con số chắc hơn, và nói rõ rủi ro nếu con số lớn phải rút lại trước ban giám đốc.

## Difference-in-differences dựa trên giả định gì, và bạn kiểm nó thế nào ở hiện trường?

Giả định xu hướng song song: nếu không có AI, nhóm dùng AI và nhóm đối chứng sẽ thay đổi giống nhau. Không kiểm trực
tiếp được phần "nếu không có", nhưng tôi nhìn các tuần trước khi bật: khoảng chênh giữa hai nhóm có đứng yên không. Tôi
cũng hỏi khách có gì đổi riêng ở một nhóm trong giai đoạn sau: người mới, quy trình mới, loại việc khác, nhóm này biết
mình đang được đo. Hai nhóm khác nhau về mức là không sao; khác nhau về xu hướng mới làm hỏng ước lượng.

## Khách không cho giữ nhóm đối chứng vì "ai cũng muốn dùng". Bạn làm gì?

Tôi đề xuất bật theo đợt thay vì bật cùng lúc: đợt hai bắt đầu sau đợt một 6–8 tuần, và trong khoảng đó đợt hai là đối
chứng tự nhiên. Lý do kỹ thuật cũng có thật: bật theo đợt giảm rủi ro vận hành và cho đội hỗ trợ thời gian. Nếu khách vẫn
muốn bật hết, tôi đo trước/sau trên nhiều chu kỳ, so với cùng kỳ năm trước, và nói rõ con số không tách được mùa vụ.

## Khi nào bạn khuyên khách thuê cloud thay vì mua máy, và ngược lại?

Tôi tính TCO cả hai trên cùng số năm, gồm điện theo PUE, chỗ đặt máy, bảo trì, giờ quản trị, lưu trữ, dữ liệu đi ra, rồi
tìm số giờ chạy mỗi tháng mà hai bên bằng nhau. Dùng ít giờ (trợ lý giờ hành chính) thì thuê thường rẻ hơn; chạy 24/7
nhiều năm thì mua thường rẻ hơn. Nhưng nhiều khi con số không quyết: dữ liệu không được ra khỏi trung tâm dữ liệu, hay
mua sắm không có ngân sách opex. Tôi hỏi ràng buộc đó trước khi trình bảng, và ghi ngày lấy giá cùng nguồn trên mọi con
số cloud.

## CFO hỏi "nếu các anh chị đoán sai thì sao?". Bạn trả lời bằng gì?

Bằng phân tích độ nhạy và trường hợp xấu đã có sẵn trong tờ trình. Tornado cho thấy giả định nào làm NPV đổi nhiều nhất,
thường là giờ tiết kiệm, cũng là giả định có nguồn yếu nhất. Tôi nêu trường hợp xấu kèm NPV, kể cả khi âm, và điểm hoà
vốn: mức tiết kiệm tối thiểu để dự án hoà vốn. Rồi tôi đề xuất cách giảm rủi ro: đo thêm trước khi mua, hợp đồng hỗ trợ
có điều khoản dừng, hoặc duyệt theo giai đoạn với ngưỡng theo dõi cụ thể.

## Sales của công ty bạn đã hứa với khách "ROI 300% trong năm đầu". Số đo của bạn ra thấp hơn nhiều. Bạn làm gì?

Tôi báo nội bộ trước, với số đo, giả định và khoảng, để sales và quản lý tài khoản không bị bất ngờ trước khách. Tôi
không chỉnh giả định cho khớp lời hứa. Với khách, tôi trình con số đo được, giải thích chênh lệch nằm ở giả định nào
(thường là giờ tiết kiệm hay số việc), và đề xuất đường tới giá trị lớn hơn nếu có: mở rộng loại việc, giảm thời gian
duyệt lại. Uy tín của FDE nằm ở việc con số của mình đứng được khi khách tự đo lại.

## CTO muốn dựa vào con số tiết kiệm để không tuyển thêm người. Bạn nói gì?

Tôi tách hai quyết định. Con số tiết kiệm đo trên một nhóm, một loại việc, một giai đoạn chưa đủ cho quyết định nhân sự
trên cả bộ phận. Tôi hỏi phần việc chưa được thử (loại việc phức tạp nhất thường nằm ngoài pilot), thời gian chuyển sang
người duyệt lại, và rủi ro khi thiếu người đúng chỗ khó. Tôi đề xuất một kế hoạch đo có ngày trả lời, và một phương án an
toàn trong lúc chờ, ví dụ tuyển trước một phần cho mảng chưa được thử.
