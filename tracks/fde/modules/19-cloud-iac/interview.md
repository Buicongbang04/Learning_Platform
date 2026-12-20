# Câu hỏi phỏng vấn: Cloud và IaC cho BYOC

## Khách muốn sản phẩm chạy trong account AWS của họ. Nhà cung cấp vào bằng cách nào?

Bằng một role trong account khách mà account nhà cung cấp được assume, không bằng access key. Khách tạo role (bằng template
nhà cung cấp đưa, có checksum), trust policy cho đúng account hay role của nhà cung cấp, điều kiện `sts:ExternalId` riêng
cho khách, phiên tối đa một giờ, và gắn permission boundary do Ban An ninh của họ giữ. Mọi lần assume nằm trong CloudTrail của
khách. Khách thu hồi mà không cần chúng tôi hợp tác: sửa trust policy chặn lần assume mới, còn phiên đã cấp thì vẫn dùng
được tới khi hết hạn, nên khách gắn thêm policy Deny mọi hành động với điều kiện `aws:TokenIssueTime` trước thời điểm thu hồi
(nút "Revoke active sessions" của console làm đúng việc này).

## ExternalId chống cái gì? Vì sao không để khách tự chọn?

Confused deputy: nhà cung cấp dùng cùng một account để vào nhiều khách. Nếu chỉ cần ARN role, khách A có thể khai ARN role của
khách B trong cấu hình của A, và nhà cung cấp (được B tin) sẽ assume vào B thay cho A. ExternalId riêng mỗi khách, do nhà cung
cấp sinh và gắn với hồ sơ khách, làm lời gọi sai bị từ chối. Nếu khách tự chọn ExternalId, khách A có thể chọn trùng của B.

## Apply báo AccessDenied khi tạo role trong account khách, dù role triển khai có `iam:CreateRole`. Bạn làm gì?

Đọc chính sách thay vì đoán: statement cho `iam:CreateRole` có thể giới hạn `Resource` theo tiền tố tên và có `Condition`
đòi `iam:PermissionsBoundary` bằng một ARN cụ thể. Tôi xin khách tệp policy của role triển khai và boundary, đối chiếu tên role,
boundary, tag. Sửa xong lỗi tạo role, tôi kiểm tiếp quyền **thật** của role ứng dụng (policy giao boundary) bằng bảng ca
must-allow, vì boundary cắt quyền im lặng và ứng dụng sẽ lỗi lúc chạy. Rồi trả lời ticket của khách bằng đúng bảng đó.

## Permission boundary khác SCP thế nào?

Boundary gắn vào một role hay user, là trần quyền của chính nó; SCP gắn vào account hay OU trong AWS Organizations, là trần
quyền của mọi principal trong account (trừ management account). Cả hai không cấp quyền, chỉ giới hạn. Nhà cung cấp thấy
boundary (nó gắn vào role của mình) nhưng thường không thấy SCP; triệu chứng chỉ là AccessDenied. Tôi hỏi khách ngay từ đầu họ
có SCP nào về vùng, dịch vụ, tag bắt buộc.

## Ban An ninh nói "máy không được ra internet". Bạn vẫn quản trị và cập nhật máy thế nào?

VPC không internet gateway, không NAT, không IP public. Quản trị bằng SSM Session Manager qua interface endpoint `ssm`,
`ssmmessages`, `ec2messages`; khoá qua endpoint `kms`; bundle cập nhật đặt trong S3 và tải qua gateway endpoint S3, bucket
policy chỉ cho từ endpoint đó; image qua endpoint ECR. Security group của máy chỉ ra 443 tới các endpoint. Tôi liệt kê endpoint
trong tài liệu onboarding kèm chi phí theo giờ, vì đó là dòng chi phí khách sẽ hỏi.

## VPC peering hay PrivateLink để nối dịch vụ của nhà cung cấp với khách?

PrivateLink khi khách chỉ cần gọi một dịch vụ của chúng tôi: họ tạo interface endpoint trong VPC của họ, kết nối một chiều,
CIDR trùng cũng được, không ai thấy mạng của ai. Peering khi hai bên thật sự cần thấy nhiều dịch vụ của nhau: cần CIDR không
trùng, route và SG cả hai phía, và Ban An ninh thường phản đối vì nó mở rộng bề mặt. Với BYOC, thường không cần cả hai: data
plane chạy trong account khách và gọi ra control plane qua HTTPS.

## Ai sở hữu khoá KMS mã hoá dữ liệu của khách?

Khách, trong account của khách. Key policy cho role ứng dụng `Decrypt` và `GenerateDataKey`, không cho nhà cung cấp
`PutKeyPolicy` hay `ScheduleKeyDeletion`. Khách vô hiệu khoá là dữ liệu không đọc được, kể cả với chúng tôi: đó là quyền
kiểm soát cuối cùng của họ. Tôi nhắc khách rằng xoá khoá sau thời gian chờ là mất dữ liệu vĩnh viễn, và tài liệu bàn giao ghi
ai được làm việc đó.

## Bạn quản lý 20 khách BYOC bằng OpenTofu thế nào?

Một module có version cho môi trường của một khách; mỗi khách một root mỏng gọi module với tên khách, backend và provider
riêng. State tách theo khách (tốt nhất là bucket state trong account khách, mã hoá bằng khoá của khách, versioning, khoá
state). Apply chỉ qua CI: role CI assume vào account khách bằng ExternalId, plan được người thứ hai duyệt. Nâng module cho từng
khách một, khách thí điểm trước. Không ai apply từ laptop.

## State OpenTofu có gì nguy hiểm?

State chứa giá trị thật của mọi thuộc tính, kể cả mật khẩu và khoá sinh ra, dạng rõ. Ai đọc được state đọc được secret; một
bucket state chung cho nhiều khách là vùng nổ chung. Mất state thì OpenTofu không còn biết tài nguyên nào là của mình (phải
import lại). Hai người apply cùng lúc không khoá thì hỏng state. Tôi đẩy secret ra khỏi state khi có thể (dịch vụ tự quản mật
khẩu, secret sinh và giữ trong account khách) và bảo vệ state như một kho secret.

## Làm sao kiểm cấu hình OpenTofu khi không có cloud và không có credential?

`tofu fmt -check`, `tofu validate`, rồi `tofu test` với `mock_provider`: provider giả trả giá trị bịa cho thuộc tính tính toán,
không gọi API, không cần credential. Test khẳng định những điều quan trọng (role nằm ở provider của khách, policy chỉ trỏ tài
nguyên của module, không có internet gateway). Thêm lint IAM và quét secret. Sau đó mới plan trên LocalStack hay một account
thử. Chuỗi này chạy trong CI trước mỗi plan thật.

## Khách dùng Terraform, đội bạn dùng OpenTofu. Có vấn đề gì?

Cùng HCL và giao thức provider nên module thường dùng chung được. Cần ghim đúng công cụ và phiên bản khách dùng trong CI của
khách đó, vì state ghi bằng phiên bản mới có thể không đọc ngược được, và một số tính năng chỉ có ở một bên (mã hoá state phía
client của OpenTofu, tính năng Terraform Cloud). License cũng khác: một số khách có chính sách pháp lý về BSL. Tôi hỏi trước,
không tự chuyển state của khách sang công cụ khác.

## Ban An ninh hỏi "làm sao chúng tôi cắt quyền của các anh trong 5 phút nếu cần?". Bạn trả lời gì?

Hai bước, không cần chúng tôi làm gì. Sửa trust policy của role `vnd-access` để bỏ account của chúng tôi: chặn mọi lần assume
mới. Nhưng phiên đã cấp vẫn chạy tới khi hết hạn (tối đa một giờ theo cấu hình), nên gắn thêm vào role một policy Deny mọi
hành động với điều kiện `DateLessThan` trên `aws:TokenIssueTime` bằng thời điểm thu hồi: mọi phiên cũ bị chặn ngay.
Hệ quả: ứng dụng trong account của anh chị vẫn chạy với role ứng dụng riêng, nhưng chúng tôi
không cập nhật và không hỗ trợ từ xa được cho tới khi anh chị mở lại. Tôi ghi quy trình này trong tài liệu onboarding và đề
nghị diễn tập một lần trong giai đoạn thí điểm.
