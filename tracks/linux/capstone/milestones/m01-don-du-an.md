# M01: Dọn thư mục dự án

## Mục tiêu

Người cũ để lại thư mục `shop` lộn xộn: tệp nằm lẫn một chỗ, tên ảnh mỗi nơi một kiểu, bản chép tay rải rác, link trỏ tới đường dẫn trên máy khác. Bạn dọn lại cho gọn rồi đóng gói bàn giao, và **không làm mất dữ liệu nào**.

Milestone này dùng mọi thứ từ module 00 tới 05: glob, vòng lặp, pipe, `find`, đổi tên hàng loạt, soft link, `tar`.

## Việc cần làm

Ở thư mục gốc của repo, gõ:

```bash
uv run python -m linuxkit play m01
```

Có sáu việc. Đề đầy đủ hiện trong phòng tập, gõ `task` để xem lại:

1. **Dựng khung.** Xếp tệp vào `web`, `anh`, `du-lieu`, `nhat-ky` theo loại.
2. **Đặt lại tên ảnh** ở mọi tầng theo một quy tắc chung.
3. **Gỡ bản trùng.** Chỉ xoá bản chép giống hệt bản gốc.
4. **Sửa link gãy** sao cho chúng còn đúng khi dự án được chuyển đi nơi khác.
5. **Lưu nhật ký cũ** vào một gói rồi bỏ bản gốc.
6. **Đóng gói bàn giao**, không kèm bí mật và rác, có danh sách tệp.

Không có gợi ý. Kẹt thì mở lại bảng tra nhanh của [module 01](../../modules/01-files-navigation/README.md), [module 04](../../modules/04-redirects-pipes/README.md) và [module 05](../../modules/05-find-archive/README.md), hoặc dùng `man`.

## Kết quả nộp

Không phải nộp tệp nào. Kết quả được lưu ở `.linux-lab/results.json`; xem lại bằng `uv run python -m linuxkit stats`.

## Tiêu chí đạt

- [ ] Cả sáu việc được `check` báo đạt, `linuxkit` in "Đạt cả milestone".
- [ ] (Tự đánh giá) Trước mỗi lệnh xoá hoặc đổi tên hàng loạt, bạn đã xem trước danh sách tệp bị ảnh hưởng.
- [ ] (Tự đánh giá) Bạn giải thích được vì sao link tương đối còn đúng khi `shop` được chuyển đi, còn link tuyệt đối thì không.
