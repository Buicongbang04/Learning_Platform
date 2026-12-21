# Câu hỏi phỏng vấn: DSA I cho FDE

## Người phỏng vấn đưa đề "tìm hai hoá đơn có tổng bằng khoản chuyển khoản". Bạn làm gì trong năm phút đầu?

Tôi chưa viết mã. Tôi hỏi lại: danh sách có thể rỗng không, có số âm (hoá đơn điều chỉnh) không, có trùng giá trị không,
trả chỉ số hay giá trị, nhiều cặp thoả thì trả cặp nào, có được sửa danh sách không, cỡ dữ liệu bao nhiêu. Rồi tôi viết
hai ví dụ, một ví dụ có hai giá trị trùng tạo thành cặp. Tôi nói lời giải hai vòng lồng O(n²), rồi chỉ ra phần lặp lại là
"tìm phần bù" và đổi nó thành tra bảng băm O(1), tổng O(n) thời gian, O(n) bộ nhớ. Chỉ sau đó mới viết, và chạy tay lại
hai ví dụ trên mã.

## Vì sao `x in danh_sách` trong vòng lặp là lỗi hay gặp nhất ở script hiện trường?

Vì nó trông như một thao tác nhưng là một vòng lặp ẩn O(n). Trong vòng `for` qua n phần tử, tổng là O(n²). Với 500 máy
của bản demo thì không ai nhận ra; với 200.000 dòng inventory của khách enterprise, script survey chạy hàng giờ trong cửa
sổ bảo trì 30 phút. Cách sửa là giữ thêm một `set` (hoặc `dict`) cho phép kiểm thành viên, giữ `list` cho thứ tự nếu cần.
Cùng nhóm lỗi: `list.pop(0)`, `list.remove`, `list.count`, slice trong vòng lặp.

## Khách nói "script của anh chạy trên máy test 2 giây, sang máy production mất 3 tiếng". Bạn điều tra thế nào?

Đầu tiên tôi hỏi cỡ dữ liệu ở hai máy. Nếu production lớn hơn 100 lần mà chậm hơn 5.000 lần, đó là dấu hiệu O(n²) chứ không
phải máy chậm. Tôi đo script ở hai cỡ dữ liệu trên máy của mình (`n` và `2n`): thời gian gấp 4 lần là bậc hai. Rồi tôi tìm
thao tác O(n) nằm trong vòng lặp (`in` trên list, `pop(0)`, slice, nối chuỗi) bằng `cProfile` hay đơn giản là đọc mã. Song
song, tôi loại các nguyên nhân không phải thuật toán: I/O qua ổ mạng, DNS chậm, giới hạn CPU của container, swap. Sửa
xong tôi đo lại ở cỡ dữ liệu thật của khách trước khi gửi.

## Khi nào bạn chọn hai con trỏ, khi nào bảng băm?

Bảng băm khi cần tra "đã thấy chưa" mà không cần thứ tự, và khi phải giữ chỉ số gốc. Hai con trỏ khi dữ liệu đã sắp (hoặc
sắp được mà không mất thông tin cần thiết) và câu trả lời phụ thuộc vào quan hệ thứ tự: 3Sum sau khi sắp, trộn hai dãy, cửa
sổ trượt. Trên dữ liệu đã sắp sẵn, hai con trỏ chỉ cần O(1) bộ nhớ thêm; bảng băm cần O(n). Nếu phải sắp một bản sao
thì hai con trỏ cũng tốn O(n) bộ nhớ và thêm O(n log n) thời gian. Ở máy khách ít RAM, khác biệt đó có thể quyết định.

## Cửa sổ trượt không dùng được khi nào? Bạn thay bằng gì?

Cửa sổ trượt cần tính đơn điệu: mở rộng cửa sổ thì đại lượng đang theo dõi chỉ tăng (hoặc chỉ giảm). Với "đoạn có tổng
bằng k" mà dãy có số âm, mở rộng có thể làm tổng giảm, nên không biết nên co hay giãn. Khi đó tôi dùng prefix sum: tổng đoạn
là hiệu hai prefix, và đếm bằng bảng băm "đã có bao nhiêu prefix bằng `total − k`". O(n) thời gian, O(n) bộ nhớ.

## Giải thích vì sao monotonic stack là O(n) dù có vòng `while` trong `for`.

Đếm thao tác thay vì đếm tầng vòng lặp. Mỗi chỉ số được push đúng một lần. Mỗi lần vòng `while` chạy là một lần pop, và
không thể pop một chỉ số hai lần. Tổng số lần pop ≤ n, nên tổng chi phí là O(n) cho cả lượt quét: đây là phân tích khấu hao.
Trường hợp xấu cho một bước riêng lẻ là O(n) (một phần tử lớn pop cả stack), nhưng nó "trả" cho n lần push trước đó.

## Bạn viết binary search thế nào để không bị lệch một?

Tôi dùng một mẫu duy nhất: khoảng nửa mở `[lo, hi)` và câu hỏi "vị trí đầu tiên mà điều kiện đúng". `mid = (lo + hi) // 2`;
đúng thì `hi = mid`, sai thì `lo = mid + 1`; dừng khi `lo == hi`. Bất biến: đáp án luôn nằm trong `[lo, hi]`. Tôi kiểm ba ca
trước khi nộp: điều kiện đúng ở mọi vị trí, sai ở mọi vị trí, và chỉ đúng ở vị trí cuối. Với `n` lớn trong Python không lo
tràn số; trong ngôn ngữ có số nguyên cố định thì viết `lo + (hi − lo) // 2`.

## Khách báo "bản cài tuần này hỏng, tháng trước còn chạy", giữa hai mốc có 300 bản build. Bạn tìm bản gây lỗi thế nào?

Đây là binary search trên lịch sử phát hành, giống `git bisect`. Trước hết tôi xác nhận tính đơn điệu: lỗi có xuất hiện ổn
định từ một bản trở đi không, hay chập chờn (khi đó mỗi lần thử phải lặp vài lần). Tôi thoả thuận với khách số lần được cài
thử, vì mỗi lần là một lần đụng vào máy của họ: 300 bản cần tối đa 9 lần thử. Mỗi lần thử ghi lại bản, kết quả, bằng chứng.
Khi thu được cặp "bản tốt cuối cùng, bản hỏng đầu tiên", diff giữa hai bản là thứ gửi về đội sản phẩm.

## "Binary search trên đáp án" là gì? Cho một ví dụ hiện trường.

Khi không có mảng để tìm nhưng có một câu hỏi có/không đơn điệu theo đáp án. Ví dụ: site air-gapped nhận bundle theo thứ tự
qua đường truyền có hạn mức mỗi ngày; hạn mức tối thiểu bao nhiêu để xong trong D ngày? Với một hạn mức `q`, tôi kiểm "đủ
hay không" bằng một lượt tham lam O(n). Nếu `q` đủ thì mọi `q` lớn hơn cũng đủ, nên tôi binary search `q` trên đoạn
`[bundle lớn nhất, tổng dung lượng]`. Tổng O(n log S). Tín hiệu nhận ra trong đề: "tối thiểu bao nhiêu để…", "tối đa bao
nhiêu mà vẫn…".

## Khi nào bạn tránh đệ quy trong Python?

Khi độ sâu phụ thuộc dữ liệu đầu vào: linked list, cây cấu hình lồng, đồ thị phụ thuộc. Giới hạn đệ quy mặc định khoảng
1.000 tầng. Tăng `sys.setrecursionlimit` lên rất cao (hàng trăm nghìn) có thể làm tràn stack của tiến trình, và chương
trình chết hẳn thay vì báo `RecursionError` để còn xử lý. Ở hiện trường,
dữ liệu của khách luôn sâu hơn dữ liệu test. Tôi viết vòng lặp với stack tường minh, hoặc dùng thuật toán vốn lặp (đảo
linked list bằng ba con trỏ). Đệ quy vẫn ổn khi độ sâu bị chặn bởi log n, như merge sort.

## Agent của bạn treo khi đọc cấu hình alias của khách. Nghi có vòng. Máy chỉ còn vài chục KB RAM. Bạn làm gì?

Phát hiện vòng bằng Floyd: hai con trỏ, một đi một bước, một đi hai bước; gặp nhau thì có vòng, và đưa một con trỏ về đầu
rồi đi cùng tốc độ thì gặp lại ở khoá đầu tiên của vòng. Thời gian O(n), bộ nhớ O(1), không cần lưu tập khoá đã thăm.
Không sửa cấu hình của khách để đánh dấu đã thăm. Sau khi biết khoá vào vòng, tôi báo cho IT của khách chuỗi alias cụ thể
và sửa agent để có giới hạn số bước theo alias, báo lỗi rõ thay vì treo.

## Thiết kế cache LRU O(1). Khi nào bạn dùng `OrderedDict`, khi nào tự dựng?

Cần hai thứ: bảng băm từ khoá tới node, và danh sách liên kết đôi giữ thứ tự dùng gần đây, có node canh ở hai đầu. `get`
đưa node lên đầu; `put` khoá mới khi đầy thì bỏ node cuối và xoá khỏi bảng băm. Mọi thao tác O(1). Trong mã thật bằng
Python tôi dùng `OrderedDict` (`move_to_end`, `popitem(last=False)`) hoặc `functools.lru_cache` cho hàm thuần, vì ít lỗi
hơn. Trong phỏng vấn tôi viết bản tự dựng để chứng minh hiểu cấu trúc, rồi nói bản thư viện. Câu hỏi tiếp hay gặp: nhiều
luồng cùng dùng (cần khoá), và cache ở nhiều instance (cần kho chung hoặc chấp nhận lệch).

## Gộp lịch bảo trì của ba phòng ban: hai lịch chạm nhau đúng phút có gộp không?

Đó là câu hỏi tôi phải hỏi lại, không tự quyết. Với lịch bảo trì, thường là có: hệ thống không kịp lên giữa hai cửa sổ liền
nhau, nên báo cáo SLA phải coi là một khoảng gián đoạn. Với lịch onsite của kỹ sư thì ngược lại: lịch kết thúc 12 giờ và lịch
bắt đầu 12 giờ không chồng nhau. Về mã, tôi dùng quy ước nửa mở `[start, end)` và đổi đúng một dấu so sánh (`≤` hay `<`)
theo câu trả lời. Tôi ghi quy ước vào tài liệu bàn giao để người sau không đổi ngược.

## Đề hỏi "cần ít nhất bao nhiêu kỹ sư để phủ các lịch onsite chồng nhau". Lời giải và cách chứng minh?

Đáp án bằng số lịch chồng nhau nhiều nhất tại một thời điểm. Cận dưới: tại thời điểm đó cần ngần ấy người. Đủ: xếp lịch
theo giờ bắt đầu, mỗi lịch giao cho kỹ sư đã rảnh (min-heap giờ kết thúc), chỉ thuê thêm khi không ai rảnh; số người không
bao giờ vượt mức chồng tối đa. Cài đặt: sắp riêng giờ bắt đầu và giờ kết thúc rồi quét như trộn hai dãy, O(n log n). Ở hiện
trường, tôi thêm thời gian di chuyển giữa hai khách vào giờ kết thúc trước khi tính.

## Bạn có 45 phút, ba câu. Câu đầu tiên bạn kẹt sau 15 phút. Bạn làm gì?

Tôi nói rõ mình đang kẹt ở đâu và đề xuất: viết lời giải vét cạn chạy được cho câu này trong năm phút, nêu độ phức tạp và
hướng tối ưu tôi đang nghĩ, rồi chuyển sang câu hai và quay lại nếu còn thời gian. Người phỏng vấn đánh giá cách quản lý thời
gian và giao tiếp khi gặp khó, giống như ở hiện trường khi cửa sổ bảo trì sắp hết: có một bản chạy được và kế hoạch rõ ràng
tốt hơn một bản tối ưu dở dang. Nhiều người phỏng vấn sẽ gợi ý khi bạn nói to được mình kẹt ở đâu.
