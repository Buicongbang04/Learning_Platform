# Câu hỏi phỏng vấn: prototype full-stack nhanh cho khách

## Khách muốn một tính năng sản phẩm không có, demo vào thứ Sáu. Bạn quyết định làm ở đâu?

Đi từ tầng rẻ nhất về lâu dài: cấu hình có sẵn có đáp ứng được không; nếu không, API extension công khai có đủ không;
nếu thiếu một điểm mở rộng, đó là việc của sản phẩm (patch + issue) và trong lúc chờ tôi làm vòng trong extension; fork
mã sản phẩm là phương án cuối, và nếu bắt buộc thì có ngày kết thúc được ghi ra. Tiêu chí: thứ tôi làm phải sống qua lần
nâng cấp sau mà không cần tôi có mặt, và không mở rộng quyền của ai.

## Vì sao không fork sản phẩm cho nhanh?

Fork rẻ trong tuần đầu và đắt từ bản phát hành thứ hai: mỗi bản mới phải merge, test lại, và mọi bản vá bảo mật phải chép
tay. Khách chạy một phần mềm khác với tài liệu và với bản đội hỗ trợ biết. Chi phí tăng theo số fork nhân số thay đổi,
và người trả thường là FDE kế tiếp, không phải người tạo ra fork.

## Bạn viết một extension liệt kê tài liệu và nó chạy đúng khi demo. Rủi ro lớn nhất là gì?

Quyền. Demo thường dùng tài khoản quản trị, nên một endpoint không lọc theo quyền người xem vẫn "chạy đúng". Tôi kiểm
bằng ít nhất một người dùng thường và một người không có quyền gì, so với danh sách sản phẩm cho người đó thấy. Lọc phải
nằm trong truy vấn, trước khi sắp xếp và giới hạn, để vừa không kéo dữ liệu mật qua tiến trình vừa không làm top-k sai.
Nếu sản phẩm chưa cho extension cách hỏi quyền, tôi dùng đúng quy tắc của sản phẩm và gửi patch để mọi extension dùng
chung.

## Một thay đổi bạn vừa triển khai ở máy khách làm dịch vụ không lên. Thứ tự việc của bạn là gì?

Trước hết đưa dịch vụ về trạng thái trước khi triển khai để người dùng không bị gián đoạn: script triển khai tốt tự lùi,
nếu không thì lùi bằng tay theo đúng các bước đã ghi. Sau đó mới chẩn đoán, bắt đầu từ log của chính dịch vụ trên máy
khách, không từ giả thuyết. So điều khác nhau giữa nơi nó chạy được và nơi nó hỏng. Sửa sao cho bản sửa đi theo lần
triển khai sau, không sửa tay trên máy (mất ở lần tạo lại), rồi thêm một bước kiểm vào script để lỗi này lộ ra trước khi
dịch vụ bị đổi.

## Luật sư muốn câu trả lời theo quy ước của nghề họ. Bạn đổi prompt thế nào?

Không sửa prompt mặc định của sản phẩm: nó phục vụ mọi người dùng khác và bị ghi đè ở lần nâng cấp. Tôi thêm một
endpoint riêng giữ nguyên truy hồi và phân quyền của sản phẩm, prompt nằm trong tệp template do chuyên gia của khách
viết và duyệt, có test so prompt gửi đi và một bộ eval nhỏ chạy lại mỗi khi template đổi. Câu từ chối cố định giúp họ
lọc và đo được.

## Một khách thứ hai muốn một phần tính năng bạn làm cho khách thứ nhất. Bạn làm gì?

Không chép extension thành bản mới. Một mã nguồn, mỗi khách một tệp cấu hình bật tính năng và nhóm được dùng. Cấu hình
kiểm chặt lúc khởi động để lỗi gõ lộ ra lúc cài. Đồng thời ghi nhận đây là tín hiệu: cơ chế mà hai khách cần là ứng viên
đưa vào sản phẩm.

## Tính năng chưa bật cho một nhóm thì trả 403 hay 404?

Thường là 404: người không được dùng không cần biết tính năng tồn tại, nhất là tính năng làm riêng cho một phòng ban.
Đổi lại, phải có cách chẩn đoán cho người trong nhóm bị 404 (log lúc khởi động nói tính năng nào bật cho nhóm nào; kiểm
token có nhóm đó không). Với API mà client hợp lệ cần phân biệt "không có" và "không được", 403 có lý hơn; điều quan trọng
là nhất quán và ghi vào tài liệu.

## Lỗi trong tệp cấu hình của khách nên làm sản phẩm dừng hay bỏ qua?

Dừng lúc khởi động, thông báo nêu đúng khoá sai. Bỏ qua thì tính năng lặng lẽ tắt và khách phát hiện sau nhiều tuần,
khi không ai còn nhớ đã sửa gì. Dừng lúc cài biến lỗi đó thành thứ người cài sửa ngay. Ngoại lệ: cấu hình đổi lúc đang
chạy (hot reload) thì giữ cấu hình cũ và báo lỗi, đừng làm sập dịch vụ đang phục vụ.

## Bạn chuẩn bị demo 30 phút cho khách. Kịch bản của bạn bắt đầu từ đâu?

Từ quyết định tôi muốn có khi rời phòng và ai trong phòng ra quyết định đó. Sau đó: workflow của chính họ trên máy và
dữ liệu của họ, người dùng đã thử kể và thao tác, giới hạn được nói trước khi bị hỏi, bản quay dự phòng cho mọi bước, và
phút cuối dành cho câu hỏi thu yêu cầu và bước tiếp có người, ngày, tiêu chí. Không mở bằng kiến trúc.

## Giữa buổi demo, model trả lời sai trước mặt người quyết định. Bạn làm gì?

Không chối và không gỡ lỗi tại chỗ. Mở trích dẫn, đọc đoạn gốc, chỉ ra rằng chính vì model có lúc sai nên mỗi câu trả lời
có nguồn để kiểm trong vài giây. Ghi lại câu hỏi để đưa vào bộ eval. Sau buổi, phân tích nguyên nhân (truy hồi hay sinh)
và gửi kết quả. Uy tín đến từ việc thấy giới hạn trước khách, không từ một buổi demo không lỗi.

## Làm sao biết một prototype nên vứt đi hay thành tính năng sản phẩm?

Bằng dữ liệu: mức sử dụng thật sau tháng đầu, số khách cần cùng cơ chế, và chi phí duy trì lặp lại (kiểm lại mỗi bản
phát hành, vá thư viện, đồng bộ bản chép, hỗ trợ) so với chi phí làm một lần trong sản phẩm. Tách cơ chế khỏi nội dung:
cơ chế nhiều khách cần thì vào sản phẩm; nội dung của một nghề hay một khách thì ở lại khách; thứ không ai dùng thì bỏ.
Đề xuất nào không bỏ gì thường là chưa nhìn số liệu.

## Bạn gửi thay đổi về đội sản phẩm thế nào để họ thực sự nhận?

Một issue có bằng chứng (vấn đề từ hiện trường, ảnh hưởng, cách làm tạm, đề xuất) và, khi thay đổi nhỏ, một patch áp
sạch lên nhánh của họ: thay đổi nhỏ nhất, test hỏng trước và đạt sau, tài liệu cập nhật, commit message giải thích vì sao
và vì sao an toàn, không dọn dẹp tiện tay. Không mang tên hay dữ liệu khách vào sản phẩm. Sau khi phát hành, tôi chuyển
khách sang tính năng mới và gỡ cách làm tạm.

## Đội sản phẩm từ chối patch của bạn. Tiếp theo là gì?

Hỏi lý do cụ thể: hướng thiết kế khác, ưu tiên, hay rủi ro tôi chưa thấy. Nếu họ muốn cách khác, làm lại theo hướng đó;
nếu là ưu tiên, thống nhất cách làm tạm ở khách được hỗ trợ đến khi nào và ai chịu chi phí. Ghi quyết định lại để FDE
khác gặp cùng vấn đề không mở lại từ đầu. Patch bị từ chối có lý do vẫn là thông tin có giá trị cho cả hai bên.
