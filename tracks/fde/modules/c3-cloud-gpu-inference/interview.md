# Câu hỏi phỏng vấn: GPU trên cloud cho khách

## Khách muốn thử model lớn hơn trên GPU trước khi mua card. Bạn đề xuất gì?

Thuê một GPU theo giờ để đo, bằng dữ liệu giả hay đã che nếu dữ liệu thật không được rời hạ tầng của khách. Đo tokens/s của đúng
model và đúng độ dài prompt của họ, đổi ra chi phí mỗi triệu token, rồi so với máy on-prem ở mức tải thật. Một buổi benchmark tốn
dưới một đô và trả lời câu hỏi bằng số thay cho bằng thông số của nhà sản xuất.

## Máy GPU quên tắt qua đêm. Làm sao để chuyện đó không xảy ra?

Hạn tắt trên chính máy, sống qua reboot: user-data hẹn `shutdown -h +N` ngay dòng đầu và cài một systemd timer kiểm hạn
tuyệt đối mỗi phút. Hành vi tắt là terminate để tắt là xoá hẳn. Spot có `max_price`, nhưng đó chỉ là trần giá mỗi giờ, không
giới hạn số giờ. Bên ngoài là budget (chỉ cảnh báo, trễ nhiều giờ) và một kiểm toán hằng ngày tìm máy GPU thiếu lớp nào.

## Vì sao không chỉ dựa vào budget?

Budget không gắn action chỉ gửi email, không dừng gì, và số chi tiêu trễ nhiều giờ. Một máy GPU chạy qua đêm đã tiêu xong khi
email tới. Budget là lưới cuối cùng; chặn cứng duy nhất là việc tắt nằm trên chính máy và teardown.

## Spot instance bị thu hồi giữa benchmark. Có sao không?

Với benchmark thì không: chạy lại, và ghi số lần bị thu hồi vào báo cáo vì đó là thông tin về độ ổn định của spot ở region đó.
Với serving production thì có: spot không phù hợp cho dịch vụ phải luôn sẵn sàng trừ khi có máy on-demand đứng sau hay hàng đợi
chịu được gián đoạn. Tôi dùng spot `one-time` cho lab để máy bị thu hồi không tự dựng lại.

## Tài khoản mới không chạy được máy G. Vì sao?

Quota vCPU cho họ G và VT của tài khoản mới thường bằng 0, cả on-demand lẫn spot, và tính theo vCPU, không theo số máy. Tôi kiểm
quota bằng Service Quotas trước khi apply, và xin tăng sớm vì mất một tới ba ngày. Trên GCP cũng vậy với quota GPU theo region và
toàn cầu.

## Bạn đo hiệu năng LLM trên GPU thế nào cho đáng tin?

Đo riêng hai pha: đọc prompt (song song, nhanh) và sinh token (tuần tự, quyết định độ trễ cảm nhận được). Ghi phiên bản
llama.cpp, driver, model và lượng tử hoá cùng số đo, vì đổi một thứ là đổi số. Lặp vài lần lấy trung bình và độ lệch. Con số từ
một lần chạy không ghi phiên bản thì không so được với gì.

## USD mỗi triệu token tính thế nào? Có bẫy gì?

Giá một giờ chia số token sinh ra trong giờ đó, nhân một triệu. Bẫy là giả định tải đầy: máy ít khi bận 100%, nên phải chia thêm
cho mức tải thật. Bẫy thứ hai là quên rằng cloud chỉ trả giờ chạy nếu bạn tắt được máy khi rảnh; nếu máy chạy 24/7 thì so với
on-prem phải tính cả giờ rảnh.

## Khi nào mua GPU on-prem rẻ hơn thuê cloud?

Khi mức dùng mỗi tháng vượt điểm hoà vốn: chi phí năm của máy on-prem (khấu hao, điện, vận hành) chia mười hai, so với số token
có thể mua bằng chừng đó tiền trên cloud. Tải đều và cao thì on-prem thắng; tải thấp hay theo đợt thì cloud thắng. Ràng buộc dữ
liệu có thể quyết trước cả tiền: dữ liệu không được rời hạ tầng của khách thì cloud công cộng bị loại cho production.

## Khách có năm công ty con dùng chung một cụm GPU. Chia tiền thế nào?

Tách phần cố định (máy, khấu hao, vận hành, giờ rảnh) khỏi phần biến đổi. Phần biến đổi chia theo GPU-giây mỗi tenant đo từ log
của server; phần cố định chia theo dung lượng đảm bảo mỗi tenant đặt, hay đều nếu không ai đặt. Mỗi tenant nhận báo cáo của
chính họ để tự đối chiếu. Chia đều là cách nhanh nhất để tenant dùng ít phàn nàn.

## Bạn quản trị máy GPU không mở cổng SSH thế nào?

Qua SSM: role của máy có `AmazonSSMManagedInstanceCore`, tôi chạy lệnh bằng Run Command hay mở shell bằng Session Manager.
Security group không có luật vào nào. AMI Deep Learning có sẵn SSM agent, driver NVIDIA và Docker, nên benchmark chạy được bằng
một lệnh `docker run --gpus all`.

## Benchmark trên T4 cho tokens/s thấp hơn bạn đọc trên mạng. Bạn kiểm gì?

Model có thật sự chạy trên GPU không (số layer đẩy lên GPU, `-ngl`), bản build có CUDA không, độ dài prompt và số token sinh có
giống bài đọc không, lượng tử hoá có giống không, và máy có đang bị giới hạn công suất hay chia sẻ không. Tôi so với một benchmark
công khai cùng cấu hình trước khi kết luận GPU chậm.

## Kiểm toán của bạn báo một máy GPU on-demand chạy 3 ngày trong account của khách. Bạn làm gì?

Không tắt ngay: đó là account của khách, máy có thể là của đội khác. Tôi xem tag (owner, dự án, `fde-run`), CloudTrail ai tạo, và
báo cho đầu mối của khách kèm số tiền đã tiêu. Nếu máy là của chúng tôi (tag `fde-run`), tôi dọn bằng `sweep` theo `run_id` rồi
viết lại vì sao lớp tự tắt không chạy.
