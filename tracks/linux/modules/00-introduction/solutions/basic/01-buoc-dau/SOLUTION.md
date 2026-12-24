# Lời giải: Những bước đầu trong terminal

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Đọc và ghi | `cat thu.txt`, rồi `echo 4821 > tra-loi.txt` | Đọc bằng `less` |
| Đếm tệp | `ls hop`, đếm, rồi `echo 8 > tra-loi.txt` | `ls hop \| wc -l > tra-loi.txt` |
| Đi tới | `cd bep` | `cd /home/hoc/bep` |
| Tham số | `lam-the --mau xanh Lan` | |
| Tìm trong tệp dài | `less dai.txt`, gõ `/KHO-BAU`, `q`, rồi `echo` số đó | `grep KHO-BAU dai.txt` |
| Lưu danh sách | `ls hop > danh-sach.txt` | `cd hop` rồi `ls > ~/danh-sach.txt` |

## Chỗ hay sai

- **`cat thu.txt > tra-loi.txt`** chép cả lá thư. Đề chỉ cần mã.
- **Đặt tuỳ chọn sau tham số.** Nhiều lệnh GNU chấp nhận, nhưng `lam-the` thì không, vì dòng Cách dùng đặt tuỳ chọn trước tên. Khi nghi ngờ, theo đúng
  thứ tự trong `--help`.
- **Ghi `danh-sach.txt` ngay trong `hop`.** Shell tạo tệp trước khi `ls` chạy, nên `cd hop; ls > danh-sach.txt` liệt kê cả chính nó, và tệp nằm sai chỗ.
