# Câu hỏi phỏng vấn: grep, sed, awk và jq

## Khi nào dùng `grep`, khi nào `sed`, khi nào `awk`?

`grep` để chọn dòng. `sed` để sửa chữ trên dòng hoặc lấy một khoảng dòng. `awk` khi cần nghĩ theo cột, so sánh số, cộng dồn hay gom nhóm. Chúng chồng lên nhau: `awk '/ERROR/'` cũng lọc dòng được. Tôi chọn lệnh ngắn nhất mà người khác đọc hiểu ngay, và chuyển sang Python khi chương trình `awk` dài quá
chừng mười dòng.

## `grep`, `grep -E`, `grep -F`, `grep -P` khác nhau thế nào?

`grep` dùng regex cơ bản: `+ ? | ( ) { }` chỉ là ký tự bình thường, muốn có nghĩa đặc biệt phải thêm `\`. `-E` thì chúng có nghĩa đặc biệt ngay. `-F` hiểu mẫu nguyên văn, hợp khi tìm chuỗi có nhiều dấu chấm hay ngoặc. `-P` dùng cú pháp Perl, có lookahead và khớp không tham lam `.*?`, nhưng không phải bản
`grep` nào cũng hỗ trợ.

## Regex tham lam là gì? Cho ví dụ gây lỗi.

`*` và `+` lấy phần dài nhất có thể. Rút giá trị trong nháy từ `a="1" b="2"` bằng `".*"` cho ra `"1" b="2"`. Sửa bằng lớp phủ định: `"[^"]*"`. Cách này chạy trong mọi công cụ. `.*?` có ở PCRE, Python, JavaScript, nhưng `grep -E`, `sed` và `awk` không hiểu nó.

## Vì sao không nên dùng `ps aux | grep nginx` trong script để biết nginx có chạy không?

Lệnh `grep nginx` cũng nằm trong danh sách tiến trình nên luôn có ít nhất một dòng khớp. Mẹo `grep '[n]ginx'` tránh được điều đó, nhưng `pgrep -x nginx` rõ ràng hơn và cho exit code đúng. Với dịch vụ systemd thì hỏi thẳng `systemctl is-active nginx`.

## `sed -i` có gì nguy hiểm? Bạn làm thế nào cho an toàn?

Nó ghi đè ngay, không hỏi. Mẫu quá rộng làm hỏng cả tệp. Tôi chạy không có `-i` trước, rồi `sed -i.bak`, rồi `diff` với bản cũ. Hai điều nữa: `sed -i` tạo tệp mới rồi đổi tên, nên hard link bị tách ra và soft link bị thay bằng tệp thường (trừ khi dùng `--follow-symlinks`); và trên macOS cú pháp là
`sed -i ''`.

## Một biến shell chứa dấu `/` làm hỏng lệnh `sed "s/$cu/$moi/"`. Xử lý ra sao?

Đổi dấu ngăn cách sang ký tự không có trong dữ liệu, như `s|$cu|$moi|`. Nhưng đó mới là một nửa: các ký tự `.`, `*`, `[`, `&` trong biến vẫn mang nghĩa đặc biệt. Với dữ liệu không kiểm soát được, tôi dùng công cụ thay chuỗi nguyên văn, ví dụ `${van_ban//"$cu"/"$moi"}` của Bash, hoặc `python3` với
`str.replace`. Nháy ở cả hai chỗ đều cần: từ Bash 5.2, dấu `&` không có nháy ở vế thay nghĩa là phần vừa khớp.

## Viết lệnh `awk` tính tổng cột 3 theo cột 1.

`awk '{t[$1] += $3} END {for (k in t) print k, t[k]}' tep | sort -k2 -nr`. Mảng của `awk` có khoá là chuỗi, phần tử chưa có được coi là 0. Thứ tự của `for (k in t)` không xác định nên phải `sort`. Bộ nhớ tỉ lệ với số khoá khác nhau chứ không phải số dòng, nên chạy được trên log rất dài.

## `NR == FNR` trong awk nghĩa là gì? Có bẫy nào?

`NR` đếm dòng qua mọi tệp, `FNR` đếm lại ở mỗi tệp. Hai số bằng nhau khi đang đọc tệp đầu, nên dùng để nạp bảng tra rồi `next`. Bẫy: nếu tệp đầu rỗng thì điều kiện vẫn đúng ở tệp thứ hai, và lệnh không in gì mà cũng không báo lỗi. Có thể kiểm bằng `FILENAME == ARGV[1]`.

## Làm sao lấy 100 dòng quanh một lỗi trong log 20 GB?

`grep -n -m1 'lỗi' log` để có số dòng và dừng ở lần đầu, rồi `sed -n '12300,12400p;12400q' log`. Chữ `q` quan trọng: không có nó, `sed` đọc tiếp tới hết 20 GB. Hoặc `grep -m1 -C50 'lỗi' log` làm một lần. Không mở tệp cỡ đó bằng trình soạn thảo.

## Vì sao không nên đọc JSON bằng `grep` và `sed`?

JSON không có khái niệm dòng. Cùng một dữ liệu có thể nằm trên một dòng hay xuống dòng khắp nơi, thứ tự khoá có thể đổi, chuỗi có thể chứa `\"` hay `\u1ea1`. Lệnh `grep` đang chạy đúng sẽ hỏng khi phía kia đổi cách định dạng. `jq` đọc theo cấu trúc nên không bị. Chỉ dùng `grep` trên JSON khi muốn tìm nhanh
bằng mắt.

## Trong `jq`, `.[]` và `map(...)` khác nhau thế nào?

`.[]` tách mảng thành một luồng gồm nhiều kết quả riêng, `map(f)` áp `f` rồi gói lại thành mảng. Muốn dùng `length`, `add`, `sort_by` thì cần mảng: `[.[] | select(...)] | length` hoặc `map(select(...)) | length`. Đưa cho lệnh shell phía sau thì cần luồng kết quả và `-r`.

## Lọc các request chậm hơn 1 giây từ log mà cột thời gian có dạng `rt=1.234`.

`awk 'match($0, /rt=[0-9.]+/) {v = substr($0, RSTART + 3, RLENGTH - 3); if (v + 0 > 1) print}' log`. `match` cho vị trí và độ dài phần khớp, `v + 0` ép sang số để so theo số chứ không theo chữ. Nếu `rt=` luôn ở cột cuối thì gọn hơn: `awk -F'rt=' '$2 > 1'`.

## Lệnh `awk` chạy đúng trên máy bạn nhưng sai trên máy chủ. Bạn nghi gì?

Khác bản `awk`. Debian và Ubuntu cài sẵn `mawk`, họ Red Hat dùng `gawk`, macOS dùng bản BSD, Alpine dùng BusyBox. `mawk` cũ không hiểu `{3}` hay `\s` trong regex, `gensub` và `strftime` không phải bản nào cũng có, `length` có thể đếm byte. Kiểm bằng `readlink -f "$(command -v awk)"`. Script cần tính năng riêng thì gọi thẳng `gawk` và
kiểm nó có tồn tại ngay ở đầu.
