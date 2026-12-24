# Câu hỏi phỏng vấn: Tệp và thư mục

## Đường dẫn tuyệt đối khác đường dẫn tương đối thế nào? Trong script nên dùng loại nào?

Đường dẫn tuyệt đối bắt đầu bằng `/` và luôn chỉ cùng một chỗ. Đường dẫn tương đối tính từ thư mục hiện hành.

Script chạy bằng cron hay systemd có thư mục hiện hành khác lúc bạn thử tay. Vì vậy hoặc dùng đường dẫn tuyệt đối, hoặc tự `cd` tới một
thư mục đã biết ở đầu script và dừng lại nếu `cd` thất bại.

## Inode là gì? Tên tệp nằm ở đâu?

Inode là bản ghi của filesystem về một tệp: loại, quyền, chủ, cỡ, các mốc thời gian, số hard link và vị trí khối dữ liệu. Inode **không** chứa
tên. Tên nằm trong thư mục, và thư mục là bảng ghép tên với số inode. Vì thế đổi tên trong cùng filesystem rất nhanh dù tệp lớn: chỉ bảng tên thay đổi.

## Hard link và soft link khác nhau ở đâu? Khi nào dùng loại nào?

Hard link là thêm một tên cho cùng inode. Các tên ngang hàng, dữ liệu chỉ mất khi tên cuối cùng bị xoá. Nó không qua được filesystem khác và không
dùng cho thư mục.

Soft link là tệp chứa một đường dẫn. Nó trỏ được tới thư mục và filesystem khác, nhưng gãy khi đích mất.

Dùng soft link cho phần lớn việc hằng ngày, ví dụ `hien-tai` trỏ tới bản đang chạy. Hard link hợp với công cụ sao lưu: các bản chụp chia sẻ tệp không đổi để tiết
kiệm đĩa.

## Vì sao không tạo được hard link tới thư mục?

Vì cây thư mục có thể thành vòng: một thư mục con trỏ ngược về cha. Khi đó các công cụ duyệt cây như `find` hay `du` có thể chạy mãi, và không còn cách đơn giản để biết khi nào
một thư mục thật sự hết người dùng. Kernel cấm luôn. Riêng `.` và `..` do filesystem tự quản lý.

## Bạn xoá một tệp nhưng đĩa không nhẹ đi. Những lý do nào có thể?

- Tệp còn hard link khác, nên inode và dữ liệu vẫn còn. Kiểm bằng `ls -l` trước khi xoá (cột số link) hoặc `find -samefile`.
- Một tiến trình đang mở tệp. Dữ liệu chỉ được trả lại khi tiến trình đóng tệp hoặc kết thúc.
- Bạn xoá soft link chứ không xoá đích.
- Bạn đang nhìn filesystem khác với nơi chứa tệp.

## `rm *.log` chạy thế nào? Ai thay dấu `*`?

Shell thay. Bash tìm các tên khớp trong thư mục hiện hành, sắp xếp, rồi gọi `rm` với từng tên là một tham số. `rm` không biết bạn đã gõ mẫu. Hệ quả:

- Không tên nào khớp thì Bash giữ nguyên chuỗi `*.log`, và `rm` báo không có tệp đó.
- Tên bắt đầu bằng `-` có thể bị hiểu là tuỳ chọn. Dùng `rm -- *.log` hoặc `rm ./*.log`.
- Quá nhiều tệp thì gặp lỗi `Argument list too long`.

## Glob khác regex thế nào?

Glob dùng cho tên tệp và do shell xử lý; regex dùng cho văn bản và do `grep`, `sed`, `awk` xử lý. Cùng ký hiệu nhưng nghĩa khác: trong glob `*` là
"đoạn bất kỳ", còn trong regex `*` là "lặp lại phần tử đứng trước". Glob phải khớp cả tên, regex mặc định khớp một phần dòng.

## `{1..5}` và `[1-5]` khác nhau ra sao?

`{1..5}` là brace expansion: Bash viết ra năm chuỗi, không cần tệp nào tồn tại. `[1-5]` là glob: chỉ khớp những tệp đang có. Muốn tạo tệp thì dùng brace, muốn chọn tệp
đã có thì dùng glob. `rm tep-{1..5}` sẽ báo lỗi cho mỗi số không có tệp, `rm tep-[1-5]` thì không, miễn là có ít nhất một tệp khớp.

## Bạn chạy `cp -r cau-hinh sao-luu` mỗi đêm. Đêm thứ hai có gì lạ?

Đêm đầu `sao-luu` chưa có nên nó thành bản sao của `cau-hinh`. Từ đêm thứ hai, `sao-luu` đã có nên `cp` chép vào bên trong, thành `sao-luu/cau-hinh`. Từ đêm thứ ba, bản này bị
đè dần, và tệp đã xoá ở nguồn vẫn còn ở đích.

Cách sửa: chép ruột bằng `cp -a cau-hinh/. sao-luu`, hoặc tốt hơn là mỗi đêm một thư mục có ngày. `rsync -a --delete cau-hinh/ sao-luu/` xử lý được cả tệp đã xoá.

## Làm sao chuyển một ứng dụng sang bản mới mà gần như không gián đoạn, chỉ bằng tệp và link?

Mỗi bản một thư mục, ví dụ `ban-1.4` và `ban-1.5`. Soft link `hien-tai` trỏ tới bản đang chạy, dịch vụ đọc qua `hien-tai`. Triển khai là chép xong bản mới rồi đổi link.

`ln -sfn` của GNU coreutils đời mới tạo link dưới tên tạm rồi đổi tên đè lên link cũ, nên không có lúc nào thiếu link. Bản cũ hoặc `ln` của hệ khác có thể xoá trước rồi mới tạo. Muốn chắc trên mọi máy thì tự
làm hai bước: tạo link tên tạm, rồi `mv -T tam hien-tai`, vì đổi tên là thao tác nguyên tử. Quay lui là trỏ link về bản cũ.

## `mv` một tệp 50 GB lúc thì xong ngay, lúc thì mất nhiều phút. Vì sao?

Cùng filesystem thì `mv` chỉ đổi bảng tên, không đụng dữ liệu. Khác filesystem thì `mv` phải chép toàn bộ rồi xoá bản cũ. Trường hợp sau còn có rủi ro đứt giữa chừng, nên với dữ
liệu lớn hãy dùng `rsync`, kiểm lại, rồi mới xoá nguồn. `df nguon dich` cho biết hai đường dẫn có chung filesystem không.

## Làm sao xoá một tệp tên `-rf`, và vì sao gõ `rm *` trong thư mục đó nguy hiểm?

Xoá bằng `rm -- -rf` hoặc `rm ./-rf`. `--` báo hết tuỳ chọn, còn `./` làm tên không bắt đầu bằng `-` nữa.

`rm *` nguy hiểm vì shell thay `*` bằng danh sách tên, trong đó có `-rf`. `rm` coi nó là tuỳ chọn: xoá đệ quy và không hỏi. Trong script, luôn viết `./*` hoặc thêm `--`.

## Một soft link chạy đúng trên máy bạn nhưng gãy sau khi chép thư mục sang máy khác. Bạn kiểm gì?

Xem link chứa gì bằng `readlink ten`. Nếu là đường dẫn tuyệt đối như `/home/an/web/kho/logo.png` thì máy kia không có chỗ đó. Tạo lại bằng đường dẫn tương đối, tính từ thư mục chứa link: `ln -s
../kho/logo.png`, hoặc để `ln -sr` tính hộ. Sau đó liệt kê link gãy còn lại bằng `find . -xtype l`.
