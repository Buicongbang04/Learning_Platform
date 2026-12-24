# M02: Điều tra log và sửa cấu hình

## Mục tiêu

Trang sách chậm hẳn vào vài khung giờ, và một số khách không đặt được hàng. Bạn nghi có máy tự động đi dò giá từng cuốn sách. Bằng chứng nằm trong log truy cập; cách xử lý nằm trong tệp giới hạn truy cập mà người cũ để lại ở trạng thái tắt.

Milestone này dùng mọi thứ từ module 06 tới 08: `cut`, `sort`, `uniq`, `grep`, `sed`, `awk` và Vim.

## Việc cần làm

Ở thư mục gốc của repo, gõ:

```bash
uv run python -m linuxkit play m02
```

Có sáu việc. Đề đầy đủ hiện trong phòng tập, gõ `task` để xem lại:

1. **Tìm kẻ cào giá** trong một khung giờ.
2. **Liệt kê những cuốn sách** mà nó đã xem.
3. **Đếm đơn hàng bị từ chối** vì quá tải, theo từng giờ.
4. **Tách log** thành mỗi ngày một tệp.
5. **Bật và đặt giới hạn** cho trang sách trong tệp cấu hình.
6. **Lập danh sách chặn** theo số lần gọi trong một phút, trừ các địa chỉ được phép.

Mỗi dòng log có dạng:

```text
2027-05-03T14:22:31 203.0.113.9 GET /sach/123 200 0.042 "shop-app/3.2"
```

Không có gợi ý. Phòng này không có Nano: tệp cấu hình sửa bằng Vim, hoặc bằng `sed` nếu bạn thích. Kẹt thì mở lại bảng tra nhanh của [module 06](../../modules/06-text-processing/README.md), [module 07](../../modules/07-grep-sed-awk/README.md) và [module 08](../../modules/08-editors/README.md).

## Kết quả nộp

Không phải nộp tệp nào. Kết quả được lưu ở `.linux-lab/results.json`; xem lại bằng `uv run python -m linuxkit stats`.

## Tiêu chí đạt

- [ ] Cả sáu việc được `check` báo đạt, `linuxkit` in "Đạt cả milestone".
- [ ] (Tự đánh giá) Bạn dựng mỗi pipe từng khúc và nhìn kết quả ở giữa, thay vì viết một lần rồi đoán.
- [ ] (Tự đánh giá) Bạn nói được vì sao ở việc 6 phải đếm theo phút thay vì theo cả ngày.
