# Câu hỏi phỏng vấn: Xử lý văn bản

## `tail -n 5` khác `tail -n +5` thế nào?

`-n 5` in 5 dòng cuối. `-n +5` in từ dòng thứ 5 tới hết, tức bỏ 4 dòng đầu. Dạng có dấu `+` hay dùng để bỏ dòng tiêu đề: `tail -n +2`. Tương tự, `head -n -1` in tất cả trừ dòng cuối.

## Vì sao phải `sort` trước khi `uniq`?

`uniq` chỉ so mỗi dòng với dòng ngay trên nó, nhờ vậy nó chạy được trên dữ liệu dài vô hạn mà gần như không tốn bộ nhớ. Dòng giống nhau nằm xa nhau thì không bị gộp. Nếu chỉ cần bỏ trùng, `sort -u` làm cả hai việc. Muốn bỏ trùng mà giữ thứ tự xuất hiện thì dùng `awk '!da_gap[$0]++'`.

## `sort -k2` và `sort -k2,2` khác nhau ở đâu?

`-k2` là khoá bắt đầu ở cột 2 và kéo tới cuối dòng. `-k2,2` chỉ gồm cột 2. Khi so chữ hoặc khi có khoá thứ hai, kết quả sẽ sai mà không báo lỗi. Với `-n` cũng không an toàn trên CSV: ở locale như `en_US.UTF-8`, dấu phẩy được hiểu là dấu ngăn hàng nghìn, nên `9,5000` bị đọc thành 95000.

Một chi tiết nữa: khi mọi khoá bằng nhau, `sort` so thêm cả dòng. Muốn giữ thứ tự ban đầu thì thêm `-s`.

## Một tệp 50 GB, máy có 8 GB RAM. `sort` có chạy được không?

Được. GNU `sort` xếp từng phần vừa bộ nhớ, ghi ra tệp tạm rồi trộn lại. Cần để ý chỗ chứa tệp tạm: mặc định là `/tmp`, có thể nhỏ hoặc nằm trong RAM; chỉ sang ổ khác bằng `-T /du/lieu/tam`. `-S 4G` tăng bộ đệm, `--parallel=8` dùng nhiều nhân, và `LC_ALL=C` thường nhanh hơn hẳn vì chỉ so byte.

## Cùng một tệp, `sort` cho thứ tự khác nhau trên hai máy. Vì sao?

Do locale. Với `en_US.UTF-8`, `sort` theo quy tắc từ điển: gần như bỏ qua hoa thường và dấu câu. Với `C`, nó so từng byte nên chữ hoa đứng trước chữ thường. Trong script, đặt `LC_ALL=C` để kết quả ổn định. `comm` và `join` báo "not in sorted order" cũng thường vì hai tệp được xếp dưới hai locale.

## Khi nào `cut` không đủ và bạn chuyển sang `awk`?

Khi cột ngăn cách bằng số dấu cách không đều, khi cần đảo thứ tự cột, lấy cột cuối, lọc theo giá trị hoặc tính toán. `cut` chỉ có một ký tự ngăn cách và luôn in cột theo thứ tự trong tệp. Với việc đơn giản, `cut` gọn và nhanh hơn.

## Vì sao không nên tách CSV bằng `cut -d,`?

CSV cho phép dấu phẩy và cả dấu xuống dòng nằm trong trường có nháy kép. `cut` không biết điều đó nên đếm lệch cột, và không báo lỗi. Dùng được khi bạn biết chắc dữ liệu không có nháy. Nếu không thì dùng công cụ hiểu CSV: Miller (`mlr`), `csvkit`, DuckDB, hoặc module `csv` của Python.

## Script chép từ Windows sang báo `/bin/bash^M: bad interpreter`, hoặc `cannot execute: required file not found`. Chuyện gì xảy ra?

Tệp có dấu xuống dòng `\r\n` của Windows. Kernel đọc dòng đầu và tìm chương trình tên `/bin/bash\r`. Xem bằng `cat -A` hoặc `file`, sửa bằng `sed -i 's/\r$//' script.sh` hay `dos2unix`. Để không lặp lại, đặt `* text=auto eol=lf` hoặc `*.sh text eol=lf` trong `.gitattributes`.

## Hai tệp trông giống hệt nhau nhưng `diff` báo khác. Bạn kiểm gì?

Ký tự không nhìn thấy: `\r` cuối dòng, Tab thay cho dấu cách, dấu cách cuối dòng, thiếu dấu xuống dòng ở cuối tệp, dấu cách không ngắt (`U+00A0`), BOM ở đầu tệp. `cat -A` và `diff <(xxd a) <(xxd b)` cho thấy chúng. Với tiếng Việt còn có hai cách mã hoá cùng một chữ (dựng sẵn và tổ hợp): nhìn giống nhau nhưng khác byte.

## Làm sao nối hai CSV theo mã khách trên dòng lệnh?

`join -t, <(sort -t, -k1,1 a.csv) <(sort -t, -k1,1 b.csv)`. Cả hai phải được xếp theo khoá, cùng locale. `-1` và `-2` chọn cột khoá, `-a 1` giữ dòng không khớp, `-v 1` chỉ lấy dòng không khớp, `-o` và `-e` chọn cột và điền chỗ trống. Nếu cần nhiều bảng hay nhiều điều kiện thì tôi chuyển sang DuckDB hoặc SQLite, vì đọc dễ
hơn.

## Gửi một tệp 10 GB qua kênh giới hạn 1 GB mỗi lần, bạn làm sao cho chắc?

Tính mã băm trước: `sha256sum t > t.sha256`. Chia bằng `split -b 900M -d -a 3 t t.phan-`. Bên nhận ráp bằng `cat t.phan-* > t`, rồi `sha256sum -c t.sha256`. Glob xếp theo tên nên thứ tự đúng, miễn số chữ số của đuôi bằng nhau. Nếu nối được trực tiếp giữa hai máy thì `rsync --partial` tiện hơn, vì nó
gửi tiếp từ chỗ dở.

## `tr -d '"'` và `sed 's/"//g'` cùng bỏ dấu nháy. Chọn cái nào?

Với một ký tự thì cả hai đều đúng, `tr` ngắn và nhanh hơn. `tr` chỉ làm việc với từng ký tự và không nhận tên tệp. Khi cần thay một cụm, thay có điều kiện, hay sửa tại chỗ (`-i`) thì phải là `sed`. Với chữ có dấu cũng chọn `sed`, vì `tr` của GNU làm theo byte.

## `cat t | wc -l` cho 99 dòng nhưng trình soạn thảo hiện 100. Ai đúng?

Cả hai. `wc -l` đếm ký tự xuống dòng. Dòng cuối không kết thúc bằng xuống dòng thì không được đếm. Theo quy ước POSIX, mỗi dòng văn bản kết thúc bằng một dấu xuống dòng, nên dòng cuối kiểu đó bị coi là chưa trọn. Chiều ngược lại cũng hay gặp: tệp kết thúc bằng dấu xuống dòng, và trình soạn thảo hiện thêm một dòng trống ở cuối mà `wc` không đếm. Điều này quan trọng với `while read`: vòng lặp bỏ qua dòng cuối thiếu dấu xuống dòng, trừ khi viết
`while read -r x || [ -n "$x" ]`.
