# M03: User, quyền và dịch vụ

## Mục tiêu

Người cũ làm mọi thứ bằng root và để lại tài khoản của mình trên máy. Bạn dọn lại: người mới có chỗ làm việc chung, người cũ hết đường vào, trang bán sách chạy như một dịch vụ đàng hoàng dưới tài khoản riêng.

Milestone này dùng module 09 tới 11: user, nhóm, quyền, sudo, tiến trình, systemd.

## Việc cần làm

Ở thư mục gốc của repo, gõ:

```bash
uv run python -m linuxkit play m03
```

Có năm việc, mỗi việc một máy ảo. Đề đầy đủ hiện trong phòng tập, gõ `task` để xem lại:

1. **Lập chỗ làm việc chung** cho hai người mới.
2. **Khoá tài khoản của người đã nghỉ**, cả những đường vào ít ai nhớ.
3. **Biến chương trình chạy tay thành dịch vụ** có tài khoản riêng.
4. **Cấp đúng một quyền** cho người trực đêm.
5. **Tìm vì sao báo cáo đêm không còn**, có thể vì nhiều lý do cùng lúc.

Bộ chấm thử thật: đăng nhập bằng khoá cũ, tạo tệp dưới tên người này rồi đọc dưới tên người kia, giết dịch vụ xem nó có sống lại không. Đọc kỹ từng dòng yêu cầu, và tự thử như vậy trước khi `check`.

Không có gợi ý. Kẹt thì mở lại bảng tra nhanh của [module 09](../../modules/09-permissions-users/README.md), [module 10](../../modules/10-processes/README.md) và [module 11](../../modules/11-services-packages/README.md).

## Kết quả nộp

Không phải nộp tệp nào. Kết quả được lưu ở `.linux-lab/results.json`; xem lại bằng `uv run python -m linuxkit stats`.

## Tiêu chí đạt

- [ ] Cả năm việc được `check` báo đạt, `linuxkit` in "Đạt cả milestone".
- [ ] (Tự đánh giá) Sau mỗi thay đổi về quyền, bạn thử lại dưới đúng user đó (`sudo -u`) thay vì chỉ nhìn `ls -l`.
- [ ] (Tự đánh giá) Bạn nói được vì sao khoá mật khẩu chưa đủ để chặn một người.
