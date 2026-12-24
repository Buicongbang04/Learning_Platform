# Câu hỏi phỏng vấn: Lập trình shell

## `"$@"` và `"$*"` khác nhau thế nào?

`"$@"` cho ra mỗi tham số một phần riêng, giữ nguyên dấu cách bên trong. `"$*"` ghép tất cả thành một chuỗi, ngăn bằng ký tự đầu của `IFS`. Chuyển tham số cho lệnh khác thì luôn dùng `"$@"`. Bỏ dấu nháy thì cả hai như nhau và đều sai: tham số bị tách ở dấu cách, dấu `*` bị mở thành tên tệp.

## `set -euo pipefail` làm gì? Nó có đủ để script an toàn không?

`-e` dừng ở lệnh lỗi, `-u` coi biến chưa đặt là lỗi, `pipefail` cho pipe hỏng khi một khúc hỏng. Nó bắt được nhiều lỗi nhưng có lỗ: `-e` không xét lệnh trong `if` hay trước `&&`, `local x=$(cmd)` che lỗi của `cmd`, `cd ""` không phải lỗi, và `grep` không thấy gì cũng làm script dừng. Tôi bật nó, và vẫn kiểm rõ ràng ở những bước nguy hiểm.

## Vì sao không nên viết `for f in $(ls)`?

Kết quả của `ls` bị tách ở dấu cách và xuống dòng, rồi bị mở glob: `ban hang.txt` thành hai lượt lặp. `for f in *` để shell tự liệt kê, mỗi tên đúng một lượt. Cần đi sâu nhiều tầng thì `find … -print0` với `while IFS= read -r -d ''`, hoặc `find … -exec`.

## Biến gán trong `while` mà ra khỏi vòng lặp thì mất. Chuyện gì xảy ra?

Vòng lặp đứng sau một pipe nên chạy trong shell con, biến mất theo nó. Đưa dữ liệu vào bằng chuyển hướng: `while …; done < tệp` hoặc `done < <(lệnh)`. Bash còn có `shopt -s lastpipe` để khúc cuối của pipe chạy ngay trong shell hiện tại, chỉ có tác dụng khi không bật job control.

## Script cần một thư mục tạm. Bạn viết thế nào?

`tam=$(mktemp -d)` để tên không đoán được và quyền là 700, rồi ngay dòng sau `trap 'rm -rf "$tam"' EXIT`. Nháy đơn để biến được đọc lúc chạy. Không dùng tên cố định như `/tmp/xuat`: hai bản chạy cùng lúc đè lên nhau, và người khác trên máy có thể đặt sẵn một symlink ở đó.

## Làm sao để một script không bao giờ chạy hai bản cùng lúc?

`flock`: `exec 9> /run/lock/x; flock -n 9 || exit 75`. Kernel giữ khoá theo tệp đang mở, nên khi script và các lệnh con của nó kết thúc, kiểu gì khoá cũng nhả. Tệp PID tự tạo có hai lỗi: khoảng trống giữa kiểm và tạo, và tệp nằm lại sau khi máy mất điện. Nếu chạy bằng systemd timer thì không cần: một dịch vụ `oneshot` đang chạy sẽ không bị bật bản thứ hai.

## Script sửa một tệp cấu hình mà dịch vụ khác đang đọc. Bạn làm sao cho an toàn?

Ghi bản mới ra tệp tạm trong cùng thư mục, kiểm nó (cú pháp, có rỗng không), đặt quyền và chủ như bản cũ, rồi `mv`. Đổi tên trong cùng ổ đĩa là trọn vẹn: người đọc thấy bản cũ hoặc bản mới, không bao giờ thấy nửa tệp. Rồi mới `reload` dịch vụ. Giữ một bản cũ để quay lại.

## Một script chạy tay thì được, chạy từ cron thì hỏng. Bạn xem gì?

`PATH` của cron rất ngắn, thư mục hiện tại là thư mục nhà, không có biến từ `.bashrc`, không có terminal. Kết quả thường bị gửi vào thư hoặc mất hẳn, nên bước đầu là ghi lại: `>> /var/log/x.log 2>&1`. Thử lại đúng môi trường đó bằng `env -i HOME=$HOME /bin/bash script.sh`. Trong crontab, dấu `%` còn có nghĩa riêng, phải viết `\%`.

## `[ ]` và `[[ ]]`, bạn chọn cái nào?

Trong script Bash, `[[ ]]`: không tách biến, có mẫu và regex, viết `&&` ngay bên trong. Trong script `sh` thì `[ ]`: chuẩn POSIX không có `[[`, và `dash`, tức `/bin/sh` của Debian, Ubuntu, không hiểu nó. So số thì dùng `-gt` ở cả hai, vì `>` trong `[[ ]]` so theo chữ, còn trong `[ ]` nó là chuyển hướng.

## Vì sao `rm -rf "$DIR/"*` đáng sợ, và bạn phòng thế nào?

`DIR` trống thì lệnh thành `rm -rf /*`. Viết `"${DIR:?}"/*` để script dừng khi biến trống. Bật `set -u`. Kiểm `DIR` là thư mục đúng loại trước khi xoá, dùng `--` trước tên. Với việc dọn lớn thì in danh sách ra xem trước, hoặc `mv` vào một chỗ chờ rồi mới xoá sau vài ngày.

## Script chạy một nghìn việc, mỗi việc hai giây. Bạn làm nhanh lên thế nào?

`xargs -P 8 -n 1` hoặc GNU `parallel`. Phải nghĩ tiếp: phía nhận chịu được bao nhiêu cùng lúc, việc hỏng thì ghi lại để chạy bù chứ không dừng cả lô, và mỗi việc phải chạy lại được an toàn. Kết quả của các việc xen vào nhau nên mỗi việc ghi ra một tệp riêng.

## Khi nào bạn bỏ shell để viết Python?

Khi cần cấu trúc dữ liệu lồng nhau, số thực, đọc ghi JSON nhiều bước, xử lý lỗi theo từng loại, hoặc cần test đơn vị. Dấu hiệu quen thuộc: script có mảng giả bằng chuỗi, hoặc nửa số dòng là để chống dấu cách. Shell vẫn tốt nhất cho việc gọi vài lệnh nối nhau và cho những máy chưa cài gì.
