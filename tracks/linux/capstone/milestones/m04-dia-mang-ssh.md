# M04: Đĩa, mạng và SSH

## Mục tiêu

Trang bán sách đã ổn, giờ tới cái máy bên dưới nó: ổ hệ thống sắp đầy, SSH mở toang, chưa có tường lửa, và chưa có bản sao nào ở nơi khác.

Milestone này dùng module 12 và 13: đĩa, `fstab`, SSH, nftables, `rsync`.

## Việc cần làm

Ở thư mục gốc của repo, gõ:

```bash
uv run python -m linuxkit play m04
```

Có năm việc, mỗi việc một máy ảo. Đề đầy đủ hiện trong phòng tập, gõ `task` để xem lại:

1. **Dời dữ liệu sang đĩa mới** trong khi có dịch vụ đang ghi vào đó.
2. **Lấy lại chỗ trống** ở nơi `df` và `du` nói khác nhau.
3. **Khoá lại SSH**, chỉ còn vào bằng khoá.
4. **Đặt tường lửa** cho hai mạng, sống qua khởi động lại.
5. **Giữ một bản sao giống hệt** trên máy khác.

Các máy khác được giả lập, khởi động lại máy ảo là chúng biến mất: đừng `reboot`, bộ chấm tự thử việc đó. Trong phòng tường lửa có các máy `kho`, `quay` (trong nhà) và `khach` (bên ngoài). Thử từ phía chúng: `sudo ip netns exec khach nc -vz -w 2 ĐỊA-CHỈ CỔNG`.

Không có gợi ý. Kẹt thì mở lại bảng tra nhanh của [module 12](../../modules/12-disks-boot/README.md) và [module 13](../../modules/13-networking-remote/README.md).

## Kết quả nộp

Không phải nộp tệp nào. Kết quả được lưu ở `.linux-lab/results.json`; xem lại bằng `uv run python -m linuxkit stats`.

## Tiêu chí đạt

- [ ] Cả năm việc được `check` báo đạt, `linuxkit` in "Đạt cả milestone".
- [ ] (Tự đánh giá) Bạn dừng dịch vụ trước khi chép, và so hai bản trước khi xoá bản cũ.
- [ ] (Tự đánh giá) Với SSH và tường lửa, bạn biết mình sẽ quay lại bằng đường nào nếu tự khoá mình bên ngoài.
