# Câu hỏi phỏng vấn: DSA II cho FDE

## Viết hàm tính độ sâu của cây cấu hình. Rồi người phỏng vấn nói "cây của khách sâu 50.000 tầng". Bạn sửa gì?

Bản đệ quy `1 + max(depth(c))` ngắn và đúng, nhưng Python dừng ở khoảng 1.000 tầng. Tôi chuyển sang stack tường minh chứa
cặp `(node, độ sâu)`: lấy ra, cập nhật đáp án, đẩy các con với độ sâu + 1. Cùng O(n) thời gian, O(chiều rộng hoặc độ sâu) bộ
nhớ, nhưng giới hạn giờ là RAM chứ không phải stack của interpreter. Tôi không giải quyết bằng `sys.setrecursionlimit`: đặt
quá cao có thể làm tiến trình chết hẳn vì tràn stack thay vì báo lỗi để xử lý.

## Kiểm một cây có phải BST. Lỗi nào ứng viên hay mắc?

Chỉ so mỗi node với hai con. Tính chất BST là toàn cục: mọi khoá trong cây con trái nhỏ hơn node, kể cả cháu chắt. Cây
`10 → trái 5 → phải 12` qua phép so cha con nhưng sai. Tôi truyền khoảng `(cận dưới, cận trên)` xuống: con trái nhận cận trên
là khoá của cha, con phải nhận cận dưới. Hoặc duyệt trung tự và kiểm dãy tăng hẳn. Tôi cũng hỏi khoá trùng được không, vì
luật đó đổi dấu `<` thành `≤`.

## Khi nào dùng heap thay vì sắp toàn bộ?

Khi chỉ cần k phần tử tốt nhất với k nhỏ hơn nhiều so với n: heap kích thước k cho O(n log k) và O(k) bộ nhớ. Khi dữ liệu là
luồng không giữ hết được (độ trễ lớn thứ k sau mỗi số đo), heap là cách duy nhất hợp lý. Khi k gần n hay dữ liệu đã nằm hết
trong RAM, `sorted` viết bằng C thường nhanh hơn trong thực tế dù cùng bậc hay kém một chút: tôi đo trước khi kết luận.

## Khách có 2.000 tệp log container đã sắp theo thời gian, tổng 30 GB. Bạn ghép thành một dòng thời gian thế nào?

Trộn k dãy bằng heap: heap chứa dòng đầu của mỗi tệp kèm chỉ số tệp; lấy dòng nhỏ nhất ra, đọc dòng kế của đúng tệp đó đẩy
vào. Bộ nhớ chỉ là k dòng, đọc tuần tự từng tệp, O(N log k). Tôi không gom hết rồi sắp vì 30 GB không vừa RAM máy khách. Cần
thêm: chuẩn hoá thời gian về UTC trước khi so, và luật hoà (cùng thời điểm thì tệp nào trước) để kết quả tái lập được.

## Union-find là gì, và vì sao cần nén đường đi?

Cấu trúc gộp nhóm: mỗi phần tử trỏ tới cha, gốc đại diện cho nhóm; `find` đi lên tới gốc, `union` nối hai gốc. Không có tối
ưu nào, một chuỗi gộp xấu tạo cây dạng chuỗi và `find` thành O(n), cả bài thành O(n²). Nén đường đi (gán cha về gốc hay về
ông khi đi lên) và hợp theo kích thước (treo cây nhỏ vào cây lớn) làm mỗi thao tác gần như O(1) (hàm Ackermann ngược). Ở
hiện trường tôi dùng nó để đếm phân đoạn mạng từ danh sách link hàng trăm nghìn dòng, hay gộp bản ghi trùng của cùng một
khách hàng qua nhiều khoá.

## Installer báo "vòng phụ thuộc" mà không nói vòng nào. Bạn sửa thế nào?

Thuật toán Kahn tự phát hiện vòng: còn gói chưa cài mà không gói nào sẵn sàng. Mọi gói còn lại đều có ít nhất một phụ thuộc
chưa cài nằm trong chính nhóm còn lại. Tôi bắt đầu từ một gói bất kỳ trong nhóm, đi theo một phụ thuộc chưa cài, lặp lại; vì
nhóm hữu hạn nên sẽ gặp lại một gói đã đi qua, đoạn từ lần gặp đầu là một chu trình. In chu trình đó ra (`a -> b -> c -> a`)
cho người đóng gói sửa. Tôi cũng phá hoà theo tên bằng heap để hai lần cài ra cùng một thứ tự, log so được với nhau.

## Dijkstra sai khi nào? Khách có đường WAN "âm" thì sao?

Dijkstra cần trọng số không âm, vì nó chốt khoảng cách của đỉnh ngay khi lấy ra khỏi heap. Với trọng số âm, một đường đi qua
cạnh âm sau đó có thể ngắn hơn. Độ trễ mạng không bao giờ âm; nếu dữ liệu có số âm thì đó là lỗi đo (đồng hồ lệch giữa hai
đầu) và tôi hỏi lại nguồn trước khi đổi thuật toán. Nếu thật sự cần trọng số âm (chi phí có khoản hoàn tiền), dùng
Bellman–Ford O(n·m) và kiểm chu trình âm.

## Làm sao nhận ra một bài cần quy hoạch động?

Hai dấu hiệu: đáp án tối ưu của bài lớn dựng được từ đáp án tối ưu của bài nhỏ hơn, và lời giải vét cạn gặp lại cùng bài con
nhiều lần. Tôi hỏi "quyết định cuối cùng là gì?": batch cuối, món cuối có lấy không, lần gộp cuối chia ở đâu. Bỏ quyết định
đó đi là ra trạng thái. Rồi tôi viết bản từ dưới lên vì dữ liệu thật thường đủ lớn để đệ quy có nhớ vỡ giới hạn đệ quy, và
giữ bảng để dựng lại lời giải, không chỉ con số.

## Sponsor bảo "làm tính năng có tỉ lệ giá trị trên ngày công cao nhất trước cho tới khi hết ngân sách". Bạn trả lời sao?

Đó là tham lam theo tỉ lệ, tối ưu cho bài knapsack **chia được** (làm một phần tính năng), không tối ưu khi mỗi tính năng làm
trọn hoặc không. Phản ví dụ: ngân sách 10 ngày, A 6 ngày giá trị 10 (tỉ lệ 1,67), B và C mỗi cái 5 ngày giá trị 6 (tỉ lệ
1,2): tham lam chọn A được 10, còn B + C được 12. Với vài chục tính năng, tôi chạy quy hoạch động O(n·B) ra đúng tập tối
ưu trong chưa tới một giây, và đưa sponsor xem cả hai phương án cùng lý do.

## Diff hai tệp cấu hình trên máy khách không có `git`. Bạn viết thế nào?

LCS bằng quy hoạch động: bảng độ dài LCS của các hậu tố, rồi đi từ đầu, hai dòng bằng nhau thì giữ, không thì đi theo hướng
LCS lớn hơn, xuất `-` hay `+`. O(n·m) thời gian và bộ nhớ, đủ cho tệp vài nghìn dòng. Tệp lớn hơn thì cắt phần đầu và cuối
giống nhau trước (thường chiếm gần hết), hoặc dùng thuật toán Myers O((n + m)·D) mà `git` dùng. `difflib` có sẵn nhưng không
bảo đảm diff ngắn nhất; khi cần con số "bao nhiêu dòng drift" chính xác cho báo cáo, tôi dùng bản DP.

## Chứng minh tham lam "kết thúc sớm nhất trước" là tối ưu cho bài chọn nhiều job không chồng nhau nhất.

Lập luận đổi chỗ: gọi `g` là job kết thúc sớm nhất. Lấy một lời giải tối ưu bất kỳ, job đầu tiên `o` của nó kết thúc không
sớm hơn `g`. Thay `o` bằng `g`: mọi job còn lại bắt đầu sau khi `o` kết thúc, nên cũng sau khi `g` kết thúc, lời giải vẫn hợp
lệ và cùng số job. Vậy luôn có lời giải tối ưu chứa `g`; bỏ `g` và các job chồng với nó, lặp lại trên phần còn lại. Hai luật
khác sai: "bắt đầu sớm nhất" thua khi job đầu tiên dài cả ngày; "ngắn nhất" thua khi job ngắn nằm chắn giữa hai job dài.

## Đề take-home: "từ log gateway, đếm phiên làm việc của mỗi user". Log có hai định dạng và dòng hỏng. Bạn tiếp cận thế nào?

Trước khi viết, tôi viết luật thành câu: định dạng nào hợp lệ, trường nào bắt buộc, dòng hỏng thì đếm hay bỏ, khoảng lặng
đúng bằng ngưỡng thì cùng phiên hay phiên mới, múi giờ nào. Chỗ đề không nói thì ghi giả định ở đầu README nộp bài. Mã gồm
một hàm parse cho mỗi định dạng trả `(user, ts)` hoặc `None`, bắt đúng ngoại lệ cần bắt; gom theo user bằng `dict`; sắp từng
user; một lượt cắt phiên. Tôi viết test cho từng kiểu dòng hỏng trước, vì đó là phần người chấm take-home soi kỹ nhất. Không
sắp cả log theo thời gian rồi tìm phiên của user bằng cách quét danh sách: O(N × số phiên).

## Hai nguồn sự kiện lệch đồng hồ và gửi trùng. Khách hỏi "có bao nhiêu sự kiện thật". Bạn làm gì?

Đầu tiên đo độ lệch: so thời điểm của các sự kiện chắc chắn là một (cùng id, cùng request) giữa hai nguồn, lấy trung vị độ
lệch thay vì đoán. Hiệu chỉnh về một đồng hồ, trộn theo thời gian, rồi khử trùng theo id trong một cửa sổ: cùng id cách lần
giữ gần nhất không quá cửa sổ thì là bản gửi lại; xa hơn thì là lần chạy lại thật và phải giữ. Độ rộng cửa sổ là quyết định
nghiệp vụ (thời gian retry tối đa của queue), tôi hỏi khách thay vì chọn. Báo cáo nêu cả số trước và sau khử trùng, độ lệch
đã dùng, và cửa sổ.

## Bạn được hỏi độ phức tạp của lời giải backtracking. Trả lời thế nào cho trung thực?

Trường hợp xấu nhất là O(2ⁿ) (hay O(n·2ⁿ) nếu tính chép tổ hợp ra), vì có thể phải thăm mọi tập con. Nhưng thời gian thật
là số nút cây tìm kiếm được thăm, phụ thuộc dữ liệu và độ hiệu quả của cắt nhánh. Tôi nói rõ cả hai, nêu điều kiện làm cắt
nhánh mạnh (sắp đầu vào, dừng khi phần tử kế đã vượt phần còn thiếu, khử trùng ở mỗi tầng), và chỉ ra khi nào đầu ra tự nó
đã lớn theo hàm mũ (khi đó không thuật toán nào nhanh hơn kích thước đầu ra).
