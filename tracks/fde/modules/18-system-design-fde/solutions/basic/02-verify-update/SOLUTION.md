# Lời giải: kiểm bundle cập nhật air-gapped

## Hướng làm

1. Đọc `manifest.json` dạng byte, `signatures.json` dạng JSON.
2. Với mỗi mục chữ ký: bỏ qua nếu không phải object, khoá không tin cậy, base64 hỏng hay chữ ký sai; gom `key_id` hợp lệ
   vào một **tập** (một khoá ký hai lần tính một). Ít hơn ngưỡng thì `signature`.
3. Chỉ sau đó mới `json.loads` manifest; kiểm sản phẩm, hạn dùng (có múi giờ), phiên bản đơn điệu.
4. Từng tệp: tên an toàn, tồn tại, không phải symlink, đúng kích thước và sha256; rồi không có tệp thừa.

Lời giải: `verify_update.py`.

## Mỗi kiểm chặn tấn công nào

| Kiểm | Tấn công |
| --- | --- |
| Chữ ký ngưỡng k/n | Lộ một khoá ký (máy build bị chiếm): kẻ tấn công vẫn thiếu khoá thứ hai |
| Chữ ký trên đúng byte manifest | Sửa manifest sau khi ký; ghép chữ ký của bản khác (mix-and-match) |
| Phiên bản tăng hẳn | Rollback về bản cũ có lỗ hổng đã biết, dù bản cũ có chữ ký thật |
| Hạn dùng | Cài một gói cũ đã quá hạn. Freeze (không ai đưa gói mới vào) installer không thấy; cần hệ thống đang chạy báo động khi manifest đã cài quá hạn |
| sha256 và size từng tệp | Thay image hay model trong bundle |
| Tệp thừa, tên lạ | Lén thêm tệp mà installer có thể nạp (plugin, script), thoát khỏi thư mục bundle |

TUF đầy đủ còn tách vai trò (root, targets, snapshot, timestamp) với khoá và ngưỡng riêng, và cho phép xoay khoá root.
Bài này gộp vào một manifest để vừa một bài; module README nêu phần còn thiếu.

## Lỗi hay gặp

- Kiểm hạn dùng hay phiên bản trước chữ ký (tin dữ liệu chưa xác thực).
- Đếm số chữ ký thay vì số khoá khác nhau.
- `json.loads` rồi `json.dumps` lại để kiểm chữ ký: byte khác byte đã ký.
- So phiên bản bằng chuỗi: `"1.10.0" < "1.9.9"`.
