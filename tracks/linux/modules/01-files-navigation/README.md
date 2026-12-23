# Tệp và thư mục

Phần lớn thời gian trong terminal là đi tới một chỗ, nhìn xem có gì, rồi tạo, chép, đổi tên hoặc xoá. Nắm chắc nhóm lệnh này
thì các module sau chỉ còn là ghép thêm lệnh mới.

Mở phòng tự do bằng `uv run python -m linuxkit play` (không kèm tên bài) và gõ theo các ví dụ. Trong phòng có sẵn thư mục
`webshop`. Ví dụ của mỗi phần bắt đầu ở thư mục nhà, nên hãy gõ `cd` trước khi sang phần mới. Dòng bắt đầu bằng `$` là lệnh, các dòng dưới là kết quả; đừng gõ dấu `$`.

Sau module này bạn làm được:

- Tới bất kỳ thư mục nào bằng đường dẫn tuyệt đối hoặc tương đối.
- Tạo, chép, đổi tên, xoá một hay hàng trăm tệp bằng một dòng lệnh.
- Dùng glob và brace mà không trúng nhầm tệp.
- Giải thích soft link khác hard link thế nào, và biết link nào sẽ gãy.

## 1. Cây thư mục và đường dẫn

Linux chỉ có một cây thư mục, bắt đầu từ gốc `/`. Không có ổ C hay ổ D: ổ đĩa thứ hai, USB hay thư mục mạng đều được gắn vào
một nhánh nào đó của cây này.

```mermaid
flowchart TD
    R["/"] --> H["/home<br/>thư mục nhà của từng người"]
    R --> E["/etc<br/>cấu hình của cả máy"]
    R --> V["/var<br/>dữ liệu thay đổi: log, hàng đợi"]
    R --> U["/usr<br/>chương trình và tài liệu"]
    R --> T["/tmp<br/>tệp tạm, ai cũng ghi được"]
    H --> HH["/home/hoc<br/>viết tắt là ~"]
    HH --> W["webshop"]
```

| Thư mục | Chứa gì | Khi nào bạn vào đó |
| --- | --- | --- |
| `/home/<tên>` | Tệp của từng người | Hằng ngày |
| `/etc` | Cấu hình dạng văn bản | Sửa cấu hình một dịch vụ |
| `/var/log` | Log | Tìm hiểu vì sao có lỗi |
| `/usr/bin` | Chương trình cài qua gói | Xem một lệnh nằm ở đâu |
| `/tmp` | Tệp tạm, thường mất khi khởi động lại | Để nháp |
| `/opt`, `/srv` | Phần mềm cài riêng, dữ liệu dịch vụ | Tuỳ máy |
| `/proc`, `/sys` | Thông tin về tiến trình và phần cứng, không nằm trên đĩa | Module 10 |

Có hai cách chỉ đường:

- **Tuyệt đối**: bắt đầu bằng `/`, tính từ gốc. Đứng đâu gõ cũng đúng.
- **Tương đối**: tính từ chỗ đang đứng.

Bốn ký hiệu dùng liên tục: `.` là chỗ đang đứng, `..` là thư mục cha, `~` là thư mục nhà, `-` (chỉ với `cd`) là chỗ vừa rời đi.

```console
$ pwd
/home/hoc
$ cd webshop/docs
$ pwd
/home/hoc/webshop/docs
$ cd ../anh
$ pwd
/home/hoc/webshop/anh
$ cd /etc
$ cd -
/home/hoc/webshop/anh
```

Dòng cuối in ra vì `cd -` cho biết nó đưa bạn về đâu.

## 2. Đi lại và nhìn quanh

`ls` không có tham số thì liệt kê chỗ đang đứng. Ba tuỳ chọn đáng nhớ nhất là `-l` (chi tiết), `-a` (cả tệp ẩn) và `-h` (cỡ dễ đọc).

```console
$ cd webshop
$ ls
README.txt  anh  docs  nhat-ky  sach.csv
$ ls -lh
total 8.0K
-rw-r--r-- 1 hoc hoc  94 Dec 23 05:27 README.txt
drwxr-xr-x 2 hoc hoc 100 Dec 23 05:27 anh
drwxr-xr-x 2 hoc hoc  80 Dec 23 05:27 docs
drwxr-xr-x 2 hoc hoc  60 Dec 23 05:27 nhat-ky
-rw-r--r-- 1 hoc hoc 167 Dec 23 05:27 sach.csv
```

Đọc một dòng của `ls -l` từ trái sang: loại và quyền, số tên (hard link), chủ, nhóm, cỡ, giờ sửa, tên. Ký tự đầu tiên là loại:
`-` là tệp, `d` là thư mục, `l` là soft link. Quyền sẽ học kỹ ở module 09.

Tệp có tên bắt đầu bằng dấu chấm bị `ls` ẩn đi. Chúng thường là cấu hình cá nhân. `-a` hiện cả `.` và `..`; `-A` bỏ hai mục đó.

```console
$ ls -A ~
.bash_logout  .bashrc  .profile  webshop
```

Sắp xếp giúp trả lời câu hỏi thật nhanh hơn đọc hết danh sách:

| Câu hỏi | Lệnh |
| --- | --- |
| Tệp nào vừa sửa? | `ls -lt` |
| Tệp nào nặng nhất? | `ls -lhS` |
| Đảo thứ tự, để mục cần xem nằm sát dấu nhắc | thêm `-r`, ví dụ `ls -ltr` |
| Thông tin của chính thư mục, không phải ruột của nó | `ls -ld docs` |

Nhìn cả cây thì dùng `tree`. `file` đoán loại tệp bằng nội dung, không tin vào đuôi:

```console
$ tree ~/webshop
/home/hoc/webshop
├── README.txt
├── anh
│   ├── bia-1.jpg
│   ├── bia-2.jpg
│   └── bia-3.jpg
├── docs
│   ├── doi-tra.md
│   └── giao hang.md
├── nhat-ky
│   └── app.log
└── sach.csv

4 directories, 8 files
$ file ~/webshop/anh/bia-1.jpg
/home/hoc/webshop/anh/bia-1.jpg: ASCII text
```

Tệp tên `.jpg` này thật ra là văn bản. Trên Linux, đuôi tệp chỉ là một phần của tên.

**Phím Tab điền nốt tên cho bạn.** Gõ `cd ~/web` rồi bấm Tab. Nếu có nhiều khả năng, bấm Tab hai lần để xem danh sách. Tab vừa
nhanh vừa chống gõ sai: bấm hai lần mà vẫn không hiện gì tức là không có đường dẫn nào bắt đầu như bạn gõ.

## 3. Tạo, chép, đổi tên, xoá

| Việc | Lệnh | Nhớ |
| --- | --- | --- |
| Tạo thư mục | `mkdir ten` | `-p` tạo cả thư mục cha còn thiếu |
| Tạo tệp trống | `touch ten` | Tệp đã có thì chỉ đổi giờ sửa |
| Chép tệp | `cp nguon dich` | Đích là thư mục thì chép vào trong |
| Chép thư mục | `cp -r nguon dich` | `-a` giữ thêm quyền, giờ sửa và link |
| Đổi tên, chuyển chỗ | `mv cu moi` | Cùng một lệnh |
| Xoá tệp | `rm ten` | Không có thùng rác |
| Xoá thư mục | `rm -r ten` | `rmdir` chỉ xoá thư mục rỗng |

```console
$ mkdir nhap/thang-1
mkdir: cannot create directory ‘nhap/thang-1’: No such file or directory
$ mkdir -p nhap/thang-1
$ cp webshop/README.txt nhap
$ mv nhap/README.txt nhap/gioi-thieu.txt
$ ls nhap
gioi-thieu.txt  thang-1
$ rmdir nhap
rmdir: failed to remove 'nhap': Directory not empty
$ rm -r nhap
```

### Hai chỗ `cp` và `mv` làm người ta bất ngờ

**Đích đã tồn tại hay chưa sẽ đổi nghĩa của lệnh.** `cp -r docs luu` tạo `luu` là bản sao của `docs` nếu `luu` chưa có. Nếu `luu` đã
có, `docs` rơi **vào bên trong**:

```console
$ cp -r webshop/docs luu
$ ls luu
 doi-tra.md  'giao hang.md'
$ cp -r webshop/docs luu
$ ls luu
 docs   doi-tra.md  'giao hang.md'
```

Muốn chép ruột của thư mục vào một thư mục có sẵn thì viết `cp -r webshop/docs/. luu`.

**Cả hai lệnh đều đè tệp trùng tên mà không hỏi.** Thêm `-i` để được hỏi, hoặc `-n` để không bao giờ đè.

### Xoá cho an toàn

`rm` xoá là mất. Ba thói quen giúp bạn không phải khôi phục từ bản sao lưu:

1. Đổi `rm` thành `ls` với đúng tham số đó, nhìn danh sách, rồi mới xoá.
2. Xoá nhiều thì thêm `-I`: hỏi một lần nếu có hơn ba tệp.
3. Đừng gõ `-f` theo quán tính. Nó tắt hết cảnh báo.

## 4. Chọn nhiều tệp: glob và brace

**Glob** là mẫu tên tệp. Shell thay mẫu bằng các tên khớp **trước khi** chạy lệnh, nên `rm`, `cp`, `ls` hay lệnh nào khác cũng
dùng được và không lệnh nào biết bạn đã gõ mẫu.

```mermaid
flowchart LR
    A["Bạn gõ<br/>ls anh/*.jpg"] --> B["Bash tìm tên khớp"]
    B --> C["Bash chạy<br/>ls anh/bia-1.jpg anh/bia-2.jpg anh/bia-3.jpg"]
    B -->|không tên nào khớp| D["Bash giữ nguyên mẫu<br/>ls báo No such file"]
```

| Mẫu | Khớp |
| --- | --- |
| `*` | Đoạn tên bất kỳ, kể cả rỗng, trong một tầng thư mục |
| `?` | Đúng một ký tự |
| `[abc]`, `[0-9]` | Một ký tự trong danh sách hoặc khoảng |
| `[!0-9]` | Một ký tự **không** thuộc danh sách |
| `**` | Mọi tầng, sau khi bật `shopt -s globstar` |

`echo` cho thấy shell thay mẫu thành gì, nên đây là cách thử an toàn:

```console
$ cd webshop
$ echo anh/*
anh/bia-1.jpg anh/bia-2.jpg anh/bia-3.jpg
$ echo anh/bia-[12].jpg
anh/bia-1.jpg anh/bia-2.jpg
$ echo */*.md
docs/doi-tra.md docs/giao hang.md
$ echo *.pdf
*.pdf
```

Dòng cuối không khớp gì nên mẫu được giữ nguyên. Hai điều nữa hay gây lỗi: `*` không khớp tệp ẩn (muốn khớp thì bật `shopt -s dotglob`), và mẫu phải khớp **cả tên**, nên
`*.jpg` không trúng `bia.jpg.bak`.

**Brace** thì khác: nó viết chuỗi ra thành nhiều chuỗi, không quan tâm tệp có tồn tại hay không. Vì vậy brace dùng để tạo, glob dùng để chọn.

```console
$ echo trang-{1..5}.html
trang-1.html trang-2.html trang-3.html trang-4.html trang-5.html
$ echo {01..12}
01 02 03 04 05 06 07 08 09 10 11 12
$ echo {sang,chieu}-{t2,t3}
sang-t2 sang-t3 chieu-t2 chieu-t3
$ echo cau-hinh.yaml{,.bak}
cau-hinh.yaml cau-hinh.yaml.bak
```

Dạng cuối cho lệnh sao lưu nhanh: `cp cau-hinh.yaml{,.bak}`.

## 5. Inode, hard link và soft link

Tên tệp và tệp là hai thứ khác nhau. Nội dung, quyền, chủ, giờ sửa nằm ở **inode**. Thư mục chỉ là bảng ghi "tên này ứng với inode kia".

```mermaid
flowchart LR
    N1["so-sach/thu-chi.csv"] --> I(("inode 1200<br/>nội dung"))
    N2["du-phong/thu-chi.csv<br/>hard link"] --> I
    S["loi-tat.csv<br/>soft link, chứa chữ<br/>so-sach/thu-chi.csv"] -.-> N1
```

- **Hard link** (`ln goc moi`) thêm một tên cho cùng inode. Hai tên ngang hàng nhau. Dữ liệu chỉ mất khi tên cuối cùng bị xoá.
- **Soft link** (`ln -s dich ten`) là một tệp nhỏ chứa đường dẫn. Đích bị xoá hay đổi tên thì link gãy.

```console
$ echo "100" > so.txt
$ ln so.txt so-cung.txt
$ ln -s so.txt so-mem.txt
$ ls -l so*
-rw-r--r-- 2 hoc hoc 4 Dec 23 05:27 so-cung.txt
lrwxrwxrwx 1 hoc hoc 6 Dec 23 05:27 so-mem.txt -> so.txt
-rw-r--r-- 2 hoc hoc 4 Dec 23 05:27 so.txt
$ rm so.txt
$ cat so-cung.txt
100
$ cat so-mem.txt
cat: so-mem.txt: No such file or directory
```

(`echo "100" > so.txt` ghi chữ 100 vào tệp; dấu `>` học ở module 04.) Cột thứ hai của `ls -l` là số tên của inode, ở đây là 2. Sau khi xoá
`so.txt`, hard link vẫn đọc được, còn soft link thì gãy.

| | Hard link | Soft link |
| --- | --- | --- |
| Trỏ tới | Inode | Một đường dẫn |
| Xoá tên gốc | Vẫn dùng được | Gãy |
| Link tới thư mục | Không | Được |
| Qua filesystem khác | Không | Được |
| Nhận ra bằng | `ls -li`: cùng số inode | `ls -l`: có mũi tên `->` |

Hai quy tắc tránh gần hết lỗi về soft link:

1. **Đích tính từ chỗ của link, không phải từ chỗ bạn đứng.** `ln -s ban-2 ung-dung/hien-tai` đúng khi `ban-2` nằm trong `ung-dung`.
2. **Đổi đích của link trỏ tới thư mục thì dùng `ln -sfn`.** Thiếu `-n`, link mới rơi vào bên trong thư mục cũ.

Cách phát hành phần mềm phổ biến dựa trên điều này: mỗi bản một thư mục, soft link `hien-tai` trỏ tới bản đang chạy. Quay về bản cũ chỉ là
đổi link.

## 6. Tên tệp khó chịu

Tên tệp trên Linux chứa được mọi ký tự trừ `/`. Tên có dấu cách hay dấu gạch đầu là chuyện thường ngày.

**Dấu cách** tách tham số. Bọc tên trong nháy, hoặc thêm `\` trước dấu cách. Tab tự làm việc này.

```console
$ cd webshop/docs
$ cat giao hang.md
cat: giao: No such file or directory
cat: hang.md: No such file or directory
$ cat 'giao hang.md'
Giao hàng 2 đến 4 ngày.
$ cat giao\ hang.md
Giao hàng 2 đến 4 ngày.
```

**Dấu `-` ở đầu** khiến lệnh tưởng là tuỳ chọn. Thêm `./` phía trước, hoặc dùng `--` để báo hết tuỳ chọn:

```console
$ cd /tmp
$ touch ./-nhap
$ rm -nhap
rm: invalid option -- 'n'
Try 'rm ./-nhap' to remove the file '-nhap'.
Try 'rm --help' for more information.
$ rm -- -nhap
```

**Ký tự đặc biệt** như `*`, `?`, `$` thành ký tự thường khi nằm trong nháy đơn: `rm '*'` chỉ xoá tệp tên `*`.

Khi tự đặt tên, dùng chữ thường không dấu, số, `-`, `_` và `.`. Người gõ sau bạn sẽ đỡ vất vả.

## 7. Bảng tra nhanh

| Muốn | Gõ |
| --- | --- |
| Đang ở đâu | `pwd` |
| Về nhà, về chỗ vừa rời | `cd`, `cd -` |
| Lên hai tầng | `cd ../..` |
| Xem tất cả, chi tiết, mới nhất ở cuối | `ls -lAtr` |
| Tệp nặng nhất ở đầu | `ls -lhS` |
| Tạo cây thư mục | `mkdir -p a/{b,c}/d` |
| Chép thư mục, giữ nguyên mọi thứ | `cp -a nguon dich` |
| Chép ruột vào thư mục có sẵn | `cp -a nguon/. dich` |
| Sao lưu một tệp tại chỗ | `cp ten{,.bak}` |
| Xem mẫu khớp gì trước khi xoá | `ls mau`, rồi `rm mau` |
| Tạo soft link | `ln -s dich ten` |
| Đổi đích soft link tới thư mục | `ln -sfn dich ten` |
| Link trỏ đi đâu, đích thật là gì | `readlink ten`, `readlink -f ten` |
| Hai tên có phải một tệp | `ls -li a b` |
| Tệp tên bắt đầu bằng `-` | `rm -- -ten` hoặc `rm ./-ten` |

## 8. Tài liệu tham khảo

- [GNU Coreutils Manual](https://www.gnu.org/software/coreutils/manual/coreutils.html): `ls`, `cp`, `mv`, `rm`, `ln`, `mkdir`.
- [Bash Reference Manual: Filename Expansion](https://www.gnu.org/software/bash/manual/html_node/Filename-Expansion.html) và
  [Brace Expansion](https://www.gnu.org/software/bash/manual/html_node/Brace-Expansion.html).
- [Filesystem Hierarchy Standard 3.0](https://refspecs.linuxfoundation.org/FHS_3.0/fhs/index.html).
- [roadmap.sh/linux](https://roadmap.sh/linux).
- Trong phòng tập: `man hier`, `man 7 glob`, `man 7 inode`, `man ln`.
