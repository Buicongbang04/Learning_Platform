# Câu hỏi phỏng vấn: BYOC trên GCP và Azure

## Khách dùng GCP. Cái gì thay cho role chéo account và ExternalId?

Impersonate service account: khách tạo một service account trong project của họ, cấp cho nó đúng quyền vận hành, rồi cấp
`roles/iam.serviceAccountTokenCreator` trên chính service account đó cho service account của nhà cung cấp. Nhà cung cấp lấy
token ngắn hạn mang danh tính đó. Không cần ExternalId vì member là một danh tính cụ thể; confused deputy được chặn bằng việc
mỗi khách có một service account riêng bên nhà cung cấp.

## Vì sao cấp `serviceAccountTokenCreator` ở mức project là nguy hiểm?

Vì nó cho impersonate **mọi** service account của project, kể cả service account có Owner hay Editor, và cả service account mặc
định của Compute Engine. Nhà cung cấp chỉ cần quyền vận hành thì nhận được quyền tối đa của project. Tôi cấp trên đúng một
service account bằng `google_service_account_iam_member`.

## VM không có external IP cần đọc bucket. Bạn làm gì?

Bật Private Google Access trên subnet: VM gọi Cloud Storage bằng IP nội bộ, không cần NAT, không tốn thêm tiền. Nếu khách bắt
dùng VPC Service Controls hay chỉ cho VIP riêng, tôi dùng `restricted.googleapis.com` hay Private Service Connect và cấu hình
DNS tương ứng. Kho gói hệ điều hành thì Private Google Access không mở được: gói đi theo bundle hay qua kho nội bộ của khách.

## Bạn quản trị VM không có IP public trên GCP thế nào?

IAP TCP forwarding: SSH đi qua tunnel của Google, firewall chỉ mở cổng 22 cho dải `35.235.240.0/20`, quyền vào theo IAM
(`roles/iap.tunnelResourceAccessor`) và OS Login (`roles/compute.osAdminLogin`). Thu hồi bằng IAM, không phải xoá khoá SSH
trong metadata, và mọi kết nối có trong Cloud Audit Logs.

## VM không khai service account thì chạy bằng gì? Có sao không?

Bằng service account mặc định của Compute Engine, ở nhiều project vẫn có role Editor trên cả project. Một lỗ hổng trong ứng dụng
là kẻ tấn công có quyền sửa gần như mọi thứ. Tôi luôn tạo service account riêng cho VM, chỉ quyền nó cần (ở lab là đọc một
bucket).

## Budget trên GCP khác AWS ở đâu?

Budget gắn với billing account, không phải project, nên cần quyền trên billing account mà thường người khác giữ; filter theo
project bằng **số** project. Cảnh báo đi qua email mặc định của admin billing và các notification channel của Cloud Monitoring.
Budget chỉ cảnh báo, không tự dừng chi tiêu; muốn dừng phải nối Pub/Sub với một function tắt billing, và đó là quyết định của
khách.

## `leftovers gcp` báo còn tài nguyên ngay sau destroy thành công. Bạn kết luận gì?

Chưa kết luận. Cloud Asset Inventory cập nhật trễ vài phút; tôi chờ rồi chạy lại. Nếu vẫn còn, tôi xem loại tài nguyên: disk gắn
thêm không tự xoá cùng VM, IP tĩnh đặt riêng, bucket thiếu `force_destroy`. Tôi xoá tay theo danh sách và ghi lại để sửa cấu hình.

## Khách dùng Azure và không cho nhà cung cấp tài khoản nào trong tenant của họ. Bạn đề xuất gì?

Azure Lighthouse: khách ủy quyền một subscription hay resource group cho một nhóm trong tenant của nhà cung cấp, với role cụ
thể, có thể bật PIM để quyền chỉ hiệu lực khi cần. Khách thấy ủy quyền trong "Service providers", xoá được bất cứ lúc nào, và
thao tác của nhà cung cấp nằm trong Activity Log của họ. Cách khác là service principal đa tenant được khách cấp role, nhưng
Lighthouse rõ ràng hơn cho cả hai bên.

## Managed Identity khác service account của GCP và instance profile của AWS ở đâu?

Cùng vai trò: danh tính của máy, không có secret để lộ. Khác ở vòng đời: system-assigned identity sinh và chết cùng VM,
user-assigned identity tồn tại riêng và gắn được vào nhiều tài nguyên. Quyền cấp bằng RBAC trên scope (Storage account, Key
Vault), không qua policy JSON như AWS.

## Private Endpoint trên Azure đã tạo mà VM vẫn đi ra IP public của Storage. Vì sao?

DNS. Private Endpoint cần Private DNS zone (`privatelink.blob.core.windows.net`) liên kết với VNet để tên của Storage account
phân giải ra IP riêng. Không có zone hay không liên kết thì tên vẫn trỏ IP public. Ở ngân hàng, zone thường do đội mạng trung tâm
giữ trong subscription hub, nên tôi hỏi trước khi tạo.

## RBAC của Azure gắn ở đâu thì an toàn?

Ở scope hẹp nhất dùng được: resource group của sản phẩm, hay chính tài nguyên. Gắn ở subscription là lan xuống mọi resource
group, kể cả những cái tạo sau. Tôi tránh Owner và Contributor ở subscription, dùng role built-in hẹp hay custom role, và đọc
deny assignment cùng Azure Policy của khách trước.

## Bạn có một kiến trúc BYOC chạy tốt trên AWS. Khách mới dùng GCP. Bạn bắt đầu từ đâu?

Từ danh sách nhu cầu, không từ dịch vụ: nhà cung cấp vào bằng gì, trần quyền do khách đặt ra sao, máy gọi API không qua internet
thế nào, quản trị không mở cổng thế nào, kiểm toán ở đâu, dọn theo nhãn gì. Mỗi dòng tìm khái niệm tương ứng của GCP và bẫy của
nó, rồi làm lại các test offline với mock provider `google` trước khi apply thật.
