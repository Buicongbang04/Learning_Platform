# Câu hỏi phỏng vấn: triển khai vào account AWS của khách

## Bạn được giao một account AWS mới để thử BYOC. Việc đầu tiên bạn làm là gì?

Đặt budget có cảnh báo trước khi dựng bất kỳ thứ gì, trong đúng account sẽ chi tiền: budget tháng bằng trần của lab, cảnh báo
ACTUAL ở 80% và FORECASTED ở 100%, gửi tới một hộp thư có người đọc. Tôi nói rõ với mọi người rằng budget chỉ gửi email, số
chi tiêu trễ nhiều giờ, và không dừng gì; thứ dừng được là teardown. Sau đó kiểm tôi đang đăng nhập bằng gì: profile SSO có
MFA, credential sống vài giờ, không root, không access key dài hạn. Chỉ khi hai việc đó xong tôi mới apply phần còn lại.

## Vì sao không dùng access key dài hạn cho lab, chỉ vài giờ thôi mà?

Key dài hạn không tự hết hạn, nằm lại trong shell history, dotfile, ảnh chụp màn hình và bản sao lưu, và bị quét trên GitHub
trong vài phút nếu lỡ commit. Lab vài giờ nhưng key sống tới khi có người nhớ xoá. SSO cho credential ngắn hạn, có MFA, và
gắn với người thật trong CloudTrail.

## AssumeRole sang account khách báo AccessDenied. Bạn kiểm những đâu?

Hai phía. Bên tôi: identity policy của danh tính đang gọi có Allow `sts:AssumeRole` trên đúng ARN role của khách không, và
có SCP nào của tổ chức tôi chặn không. Bên khách: trust policy có Principal là đúng danh tính của tôi (role hay account),
điều kiện `sts:ExternalId` tôi có truyền đúng chưa, và role đó còn tồn tại. Tôi không đọc được trust policy của khách, nên
nhờ khách gửi bản JSON, và dùng CloudTrail bên tôi để xem lời gọi đã đi tới đâu.

## Trust policy nên trỏ vào account vendor (`:root`) hay vào một role cụ thể?

Một role cụ thể. Trỏ vào `:root` nghĩa là mọi danh tính trong account vendor có quyền `sts:AssumeRole` đều vào được, kể cả
những role không liên quan tới khách đó. Trỏ đúng ARN role triển khai thu hẹp xuống một danh tính, CloudTrail của khách ghi
đúng tên đó, và việc cấp quyền phía vendor trở thành một quyết định có chủ đích.

## Máy trong account khách không có internet. Làm sao bạn cài và quản lý nó?

Qua SSM: ba interface endpoint `ssm`, `ssmmessages`, `ec2messages` và DNS riêng của VPC cho phép agent đăng ký mà không cần
đường ra ngoài. Bundle và gói hệ thống đi qua S3 gateway endpoint (Amazon Linux 2023 để kho gói trên S3). Tôi chạy cài đặt
bằng Run Command, mở shell bằng Session Manager nếu cần; không có cổng SSH, không có khoá để lộ, và mọi lệnh có vết.

## Vì sao không thêm một NAT gateway cho đơn giản?

Vì nó mở đường ra internet mà khách muốn đóng, và vì chi phí: NAT tính theo giờ cộng phí mỗi GB, chạy cả khi không dùng.
Với máy chỉ cần nói chuyện với dịch vụ AWS, endpoint đủ, và S3 gateway endpoint miễn phí. Nếu khách thật sự cần ra ngoài
(ví dụ kho gói nội bộ ở chỗ khác), đó là quyết định của khách, đi qua proxy có danh sách cho phép của họ.

## Interface endpoint có rẻ không?

Không miễn phí: tính theo mỗi ENI mỗi AZ mỗi giờ cộng phí dữ liệu. Bốn endpoint trên hai AZ là tám đơn vị giờ, gần bằng giá một
máy cỡ vừa. Trong lab tôi đặt chúng vào bảng chi phí như một dòng riêng. Ở khách nhiều VPC, họ thường gom endpoint vào một VPC
dùng chung; tôi hỏi trước khi tạo thêm bộ mới.

## Destroy chạy lỗi lúc 11 giờ đêm. Bạn làm gì trước khi đi ngủ?

Không đi ngủ khi chưa biết cái gì còn tính phí. Tôi đọc lỗi destroy, chạy lại nếu là lỗi tạm (ENI chưa nhả), rồi chạy
`leftovers` theo `run_id` để có danh sách thật. Còn sót mà không sửa được ngay thì `sweep --run-id` các tài nguyên tính phí,
ghi lại những thứ cần xoá tay, và giữ budget. Sáng hôm sau mới gỡ budget khi `leftovers` sạch.

## Vì sao budget phải gỡ sau cùng? Nó có tự dừng chi tiêu không?

Không. Budget không gắn action chỉ gửi email, và số chi tiêu trễ nhiều giờ; budget action có thể gắn policy hay dừng một số máy,
nhưng lab không dùng và không nên coi đó là phanh. Dù vậy budget là thứ duy nhất còn cảnh báo khi mọi thứ khác đã hỏng. Gỡ nó trước rồi destroy lỗi thì không còn gì báo cho bạn biết
máy còn chạy. Script dọn của lab chỉ gỡ budget khi `leftovers` đã sạch.

## Mọi tài nguyên có tag `fde-run`. Tag đó để làm gì?

Để dọn được đúng thứ của một lần chạy mà không đụng thứ khác trong account: `leftovers` liệt kê theo tag, `sweep` chỉ xoá tài
nguyên mang đúng `run_id`. Tag `fde-expires` cho người khác nhìn vào account biết cái gì đã quá hạn. Ở khách thật, quy ước tag
là của khách (cost center, owner); tôi hỏi và gắn theo quy ước đó, vì hoá đơn của họ chia theo tag.

## Khách hỏi "chạy trong account chúng tôi tốn bao nhiêu một tháng?". Bạn trả lời thế nào?

Bằng một bảng: mỗi tài nguyên tính phí một dòng, đơn giá có nguồn và ngày lấy giá, số giờ chạy, tổng, và một dòng dự phòng.
Tôi tách phần cố định (endpoint, ổ, sao lưu chạy cả tháng) khỏi phần theo giờ chạy (máy), vì khách hay nghĩ "tắt máy là hết
tiền". Tôi đề nghị họ đặt budget riêng cho account đó và nói rõ ai trả, ai tối ưu.

## Khách muốn tự quản lý boundary và SCP. Điều đó đổi gì trong cách bạn làm?

Mọi role tôi tạo phải mang boundary của họ và nằm trong tên hay đường dẫn họ cho phép; tôi không thấy SCP nên phải hỏi danh
sách sớm (region, dịch vụ bị cấm). Tôi kiểm quyền thật bằng bảng ca must-allow và must-deny tính cả boundary trước khi apply,
và khi có AccessDenied tôi coi đó là chính sách của khách, không phải sự cố để xin nới.

## Thời gian thiết lập lab live là 30–45 phút. Sao không chạy trong CI mỗi lần push?

Vì nó tốn tiền, tốn thời gian và cần credential cloud thật trong CI, nên tôi tách: CI chạy phần offline (mock provider, lint,
bảng chi phí, script dọn với công cụ giả) mỗi lần push; phần live chạy bằng tay theo lịch hay trước mỗi phát hành, bằng
profile riêng, có budget và `leftovers`. Kết quả live được ghi lại cùng ngày chạy, không đoán.
