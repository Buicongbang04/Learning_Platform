# Câu hỏi phỏng vấn: Chuyển hướng và pipe

## Vì sao có cả stdout và stderr?

Để kết quả và thông báo đi hai đường khác nhau. Kết quả thường được đưa tiếp vào tệp hoặc lệnh khác; nếu lỗi lẫn vào đó thì dữ liệu hỏng mà không ai thấy. Với hai đường, bạn lưu kết quả vào tệp mà vẫn đọc được lỗi trên màn hình. Khi tự viết script, hãy in lỗi và thông báo tiến độ ra
stderr bằng `>&2`.

## `lệnh > f 2>&1` khác `lệnh 2>&1 > f` thế nào?

Shell xử lý từ trái sang phải. Cách đầu: đường 1 vào `f`, rồi đường 2 chép hướng của đường 1, nên cả hai vào `f`. Cách sau: đường 2 chép hướng hiện tại của đường 1 là màn hình, rồi đường 1 mới chuyển sang `f`, nên lỗi vẫn ra màn hình.

Cách sau có ích khi đứng trước pipe: `lệnh 2>&1 > /dev/null | ...` đưa riêng lỗi vào pipe.

## Chuyện gì xảy ra khi chạy `sort f > f`?

Mất dữ liệu. Shell mở `f` để ghi và cắt nó về rỗng trước khi `sort` chạy. Dùng `sort -o f f`: `sort` chỉ mở tệp để ghi sau khi đọc xong. Với lệnh không có tuỳ chọn tương tự thì ghi ra tệp tạm rồi `mv`, việc này còn an toàn khi lệnh hỏng giữa chừng.

## Các lệnh trong pipe chạy lần lượt hay cùng lúc?

Cùng lúc. Kernel giữ một vùng đệm có hạn giữa hai lệnh: đầy thì bên ghi phải chờ, trống thì bên đọc phải chờ. Nhờ vậy pipe xử lý được tệp lớn hơn bộ nhớ. Ngoại lệ là các lệnh phải đọc hết mới in được, như `sort`; `sort` dùng tệp tạm trên đĩa khi dữ liệu lớn.

## Exit code của một pipe là gì? Trong script nên làm gì với nó?

Mặc định là mã của lệnh cuối, nên `tải | giải-nén | sort` có thể báo thành công dù việc tải hỏng. Bật `set -o pipefail` để pipe trả về mã của lệnh hỏng nằm gần cuối nhất. Cần biết lệnh nào hỏng thì đọc `PIPESTATUS` ngay sau pipe.

Lưu ý `pipefail` với `head`: lệnh phía trước có thể chết vì SIGPIPE với mã 141, và đó không phải lỗi.

## Bạn cần top 10 địa chỉ IP trong một log. Viết và giải thích.

`cut -d' ' -f1 access.log | sort | uniq -c | sort -rn | head`. `cut` lấy cột IP, `sort` đưa dòng giống nhau cạnh nhau, `uniq -c` gộp và đếm, `sort -rn` xếp theo số lần, `head` lấy mười dòng đầu.

Nếu log rất lớn, `awk '{c[$1]++} END {for (i in c) print c[i], i}' access.log | sort -rn | head` chỉ phải sắp xếp danh sách IP khác nhau thay vì mọi dòng.

## Vì sao `cat f | while read x; do n=$((n+1)); done; echo $n` in ra 0?

Mỗi phần của pipe chạy ở tiến trình con. Biến `n` tăng trong bản sao đó rồi mất. Sửa bằng `while read -r x; do ...; done < f`, hoặc `done < <(lệnh)` khi dữ liệu đến từ một lệnh. Bash còn có `shopt -s lastpipe`, chỉ có tác dụng khi job control tắt, tức là trong script.

## `<(lệnh)` là gì? Khi nào cần nó thay cho pipe?

Process substitution: Bash chạy lệnh và thay `<(...)` bằng một đường dẫn, thường là `/dev/fd/N`, để lệnh khác đọc như tệp. Cần nó khi lệnh muốn nhiều đầu vào, ví dụ `diff <(a) <(b)`, vì pipe chỉ có một. Hạn chế: không phải tệp thật nên không đọc lại từ đầu được, là tính năng của Bash chứ không
có trong `sh`, và exit code của lệnh bên trong không tự báo ra (phải `wait $!` ngay sau đó mới biết).

## Here-doc có nháy và không nháy khác nhau ra sao?

`<< HET` thay biến, `$(lệnh)` và `\`. `<< 'HET'` giữ nguyên mọi ký tự. Khi sinh script hoặc cấu hình có `$`, dùng dạng có nháy; quên nháy thì biến bị thay ngay lúc tạo tệp, thường thành chuỗi rỗng.

## Làm sao vừa hiện vừa lưu log của một lệnh dài mà không mất exit code?

`lệnh 2>&1 | tee log.txt; exit ${PIPESTATUS[0]}`, hoặc bật `pipefail`. Không có hai cách đó thì CI sẽ thấy mã của `tee`, gần như luôn là 0, và build hỏng vẫn báo xanh.

Một chi tiết nữa: khi stdout là pipe, nhiều chương trình gom dữ liệu thành khối lớn rồi mới ghi, nên màn hình cập nhật chậm. `stdbuf -oL lệnh` có thể giúp với chương trình dùng bộ đệm chuẩn của C.

## `/dev/null` là gì? Khi nào dùng `2>/dev/null` là sai?

Là một thiết bị đặc biệt: ghi vào thì biến mất, đọc thì thấy hết tệp ngay. `2>/dev/null` hợp lý khi bạn biết chính xác lỗi nào sẽ xuất hiện và đã quyết định bỏ qua, ví dụ `find / -name x 2>/dev/null` với các thư mục bị cấm. Nó sai khi đặt vào script "cho gọn", vì lỗi đĩa đầy hay mất quyền cũng biến mất
theo. Lọc đúng dòng cần bỏ, hoặc ghi lỗi ra tệp, an toàn hơn.

## Chạy `lệnh > out.log 2> out.log` có vấn đề gì?

Shell mở tệp hai lần, mỗi lần có vị trí ghi riêng bắt đầu từ đầu tệp. Hai đường đè lên dữ liệu của nhau. `> out.log 2>&1` khiến cả hai dùng chung một lần mở, nên chung vị trí ghi. Nếu buộc phải mở riêng thì dùng `>>` cho cả hai, vì ghi ở chế độ nối luôn vào cuối tệp.
