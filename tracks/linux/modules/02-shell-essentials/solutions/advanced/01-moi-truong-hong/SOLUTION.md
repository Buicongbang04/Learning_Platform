# Lời giải: Môi trường shell bị hỏng

Quy trình chung: thấy triệu chứng trong shell mới, hỏi `type` hoặc `printenv` xem giá trị thật là gì, dùng `grep -n` tìm dòng đặt ra nó, sửa dòng đó, rồi mở shell mới để kiểm.

| Nhiệm vụ | Nguyên nhân có thể gặp | Cách chữa |
| --- | --- | --- |
| Lệnh bị thay | Alias hoặc function trùng tên trong `~/.cau-hinh.d/20-tam.sh` | Xoá đúng dòng đó, giữ `tien-ich` |
| PATH cụt | Gán `PATH` thiếu `$PATH`, hoặc gõ sai tên biến | `export PATH="$HOME/cong-cu:$PATH"` |
| Thoát ngay | `exit` hoặc `exec` trong `.bashrc` | Xoá hoặc biến dòng đó thành chú thích |
| Biến lạ | Quên `export`, sai chữ hoa, thừa dấu cách, bị `unset` | `export KIEU_TIEN=VND` ở cuối tệp |
| Dọn PATH | Nhiều dòng cũ cộng dồn | Chỉ giữ một dòng thêm `~/cong-cu` |

Cách khác cũng đạt: thêm `unalias` vào cuối `.bashrc` thay cho xoá dòng gốc. Cách này chạy được nhưng để lại rác cho người sau.

## Chỗ hay sai

- **Sửa trong shell hiện tại rồi tưởng xong.** `unalias` hay `export` tay mất khi đóng cửa sổ.
- **Chép đè `.bashrc` bằng bản mẫu.** Hết lỗi nhưng cũng mất mọi cấu hình đang dùng.
- **Đăng xuất để thử.** Trên máy chủ thật, nếu vẫn còn hỏng thì bạn không vào lại được. Luôn thử bằng một shell thứ hai.
- **Không thấy dấu cách thừa.** `printenv KIEU_TIEN | cat -A` in dấu `$` ở cuối dòng, nên khoảng trắng thừa lộ ra.
