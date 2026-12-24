# Track Linux Phase 1: việc còn lại

## Chấp nhận, không sửa

- `04/basic/01#loi-vao-ong`: `kiem-kho 2>&1 > /dev/null | tee loi.txt` vẫn in lỗi ra màn hình mà đạt. `tee` dạy sau đó hai bộ, nên người mới khó gặp.
- `04/basic/01` nhiệm vụ `bo-loi`: không phát hiện được khi người học để thông báo lỗi của `cat` hiện ra màn hình, vì `cat` không ghi lại được điều đó.
- `02/intermediate/02` nhiệm vụ `lam-nguoi-khac`: không phân biệt được tệp tạo bằng `sudo -u` với tệp được `chown` sau đó.
- `00/intermediate/01` nhiệm vụ `khong-co-tep`: đề nói chép, nhưng chuyển bằng `mv` cũng được tính đạt.
- Không đếm phím người học bấm. Số phím của lời giải nằm trong `SOLUTION.md` của module 03.
- Xem lời giải rồi thoát và chơi lại thì vẫn đạt được. Nhiệm vụ đó vẫn bị hẹn ôn vào ngày mai.

## Để sang phase sau

- Phase 3: kho `apt` nhỏ trong image cho module 11, và thử đường console của máy ảo trước khi viết module 12.
- Nhận xét của người học sau khi chơi thử: cách ra đề, câu báo, độ khó. Chỉnh trước khi viết Phase 2.

## Chưa kiểm

- macOS, WSL và máy ARM. Image ghim digest của bản nhiều kiến trúc nên có thể dựng được, nhưng chưa ai thử.
- Ổ đĩa của Docker đầy thật trong lúc dựng image.
