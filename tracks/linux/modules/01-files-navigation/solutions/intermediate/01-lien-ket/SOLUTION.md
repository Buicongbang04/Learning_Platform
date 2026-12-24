# Lời giải: Soft link và hard link

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Bản đang dùng | `ln -s ban-1.2 ung-dung/hien-tai` | `ln -s ~/ung-dung/ban-1.2 ung-dung/hien-tai` |
| Đổi bản | `ln -sfn ban-1.7 ung-dung/hien-tai` | `rm ung-dung/hien-tai` rồi `ln -s` lại |
| Hai tên một tệp | `ln so-sach/a.csv du-phong/a.csv` | `cp -l so-sach/a.csv du-phong` |
| Link gãy | `ls -l loi-tat`, rồi `rm` từng link gãy | `find loi-tat -xtype l -delete` |
| Link đi theo | `ln -s ../kho/logo.png web/trang/logo.png` | `ln -sr web/kho/logo.png web/trang/` |
| Tên thứ hai | `ls -i goc.txt kho`, rồi `rm` tệp cùng số | `find kho -samefile goc.txt -delete` |

## Chỗ hay sai

- **`ln -s ung-dung/ban-1.2 ung-dung/hien-tai`.** Link chứa `ung-dung/ban-1.2`, tính từ trong `ung-dung`, tức là
  `ung-dung/ung-dung/ban-1.2`. Link gãy.
- **`ln -sf` thiếu `-n`.** `hien-tai` trỏ tới thư mục nên `ln` đi vào trong và tạo `ban-1.2/ban-1.7`. `hien-tai` không đổi.
- **`rm hien-tai/`.** Dấu `/` cuối bắt `rm` nhìn vào thư mục đích và báo `Is a directory`. Bỏ dấu `/` đi.
- **So nội dung để tìm hard link.** Các bản chép giống hệt nhau về nội dung. Chỉ số inode mới phân biệt được.
