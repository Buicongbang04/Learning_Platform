# Lời giải: Tìm đường trong cây thư mục

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Đường tuyệt đối | `cd /srv/quan/nha-kho` | `cd ../../srv/quan/nha-kho` từ thư mục nhà |
| Chép về đây | `cp ../../khu-b/ke-2/phieu-1.txt .` | `cp ~/kho/khu-b/ke-2/phieu-1.txt .` |
| Tệp ẩn | `ls -A cau-hinh`, rồi `mv` | Gõ `mv cau-hinh/.` rồi bấm Tab |
| Mới nhất | `ls -lt nhat-ky`, rồi `cp` tên ở dòng đầu | `ls -ltr` và nhìn dòng cuối |
| Nặng nhất | `ls -lhS tai-ve`, rồi `mv` | `du -a tai-ve` rồi so bằng mắt |
| Quay lại | `cd -` | `cd` lại bằng đường dẫn đầy đủ |

## Chỗ hay sai

- **Lẫn `ls -lt` với tên có số.** Số trong tên tệp không nói gì về thời gian sửa.
- **Đọc nhầm cỡ.** `990K` nhỏ hơn `2.3M`. Dùng `-S` để khỏi phải so.
- **Chép xong rồi `cd` đi chỗ khác** trước khi gõ `check`. Nhiệm vụ 2 và 6 chấm cả chỗ đang đứng.
