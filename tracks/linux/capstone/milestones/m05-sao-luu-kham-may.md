# M05: Sao lưu và khám máy bằng script

## Mục tiêu

Bản sao ở M04 chép cả những gì bị xoá nhầm. Lần này bạn viết bộ script sao lưu đàng hoàng cho cửa hàng: có bản theo ngày, có dọn bản cũ, có kiểm bản đã lưu, có khám máy, và chạy được lúc nửa đêm mà không cần ai ngồi canh.

Milestone này dùng module 14, cộng với `tar`, `find`, `ps`, `df` từ các module trước.

## Việc cần làm

Ở thư mục gốc của repo, gõ:

```bash
uv run python -m linuxkit play m05
```

Có năm việc. Đề đầy đủ hiện trong phòng tập, gõ `task` để xem lại:

1. **Viết script sao lưu** không bao giờ để lại một bản dở.
2. **Dọn bản cũ**, giữ lại số bản mới nhất, không đụng nhầm bản của thứ khác.
3. **Kiểm mọi bản đã lưu** xem có đọc được không.
4. **Khám máy theo tệp cấu hình**, báo từng điều kiện.
5. **Sửa script đêm của người cũ**: dừng khi hỏng, không chạy chồng, không để lại rác.

Bộ chấm chạy script của bạn với nhiều đầu vào: tên có dấu cách, tệp hỏng, tham số sai, hai bản cùng lúc. Viết xong thì tự thử những trường hợp đó trước khi `check`.

Không có gợi ý. Kẹt thì mở lại bảng tra nhanh của [module 05](../../modules/05-find-archive/README.md) và [module 14](../../modules/14-shell-programming/README.md). `shellcheck` có sẵn trong phòng tập.

## Kết quả nộp

Không phải nộp tệp nào. Kết quả được lưu ở `.linux-lab/results.json`; xem lại bằng `uv run python -m linuxkit stats`. Phòng tập bị xoá khi bạn rời đi, nên muốn giữ script thì chép nội dung ra ngoài trước khi `check` lần cuối.

## Tiêu chí đạt

- [ ] Cả năm việc được `check` báo đạt, `linuxkit` in "Đạt cả milestone".
- [ ] (Tự đánh giá) `shellcheck` không còn báo gì ở script nào của bạn.
- [ ] (Tự đánh giá) Bạn nói được vì sao một bản sao lưu chưa từng thử giải nén thì chưa phải là bản sao lưu.
