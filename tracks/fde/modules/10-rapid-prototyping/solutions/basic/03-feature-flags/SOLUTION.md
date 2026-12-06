# Lời giải: feature flag theo khách

## Hướng làm

1. **Đọc và kiểm toàn bộ tệp trước.** `load()` trả `None` khi không có tệp; ngược lại parse TOML, kiểm khoá cấp gốc
   (chỉ `customer`, `features`), `customer` là chuỗi không rỗng, mỗi tính năng có tên trong `FEATURES`, chỉ có khoá
   `enabled`/`groups`, `enabled` là bool (`"yes"` không được tính là bật), `groups` là danh sách chuỗi. Mọi lỗi ném
   `ConfigError` có tên tệp và đúng tên khoá; quillo bọc nó trong `ExtensionError` và api không lên.
2. **Tắt = không gắn router.** Route không tồn tại thì FastAPI trả `404` cho mọi người, kể cả admin, và không có đường
   nào vô tình gọi tới mã của tính năng tắt.
3. **Giới hạn nhóm = dependency của router.** `gate(ctx, groups)` phụ thuộc `ctx.require_user` (nên chưa đăng nhập vẫn
   `401` trước), rồi trả `404` nếu người gọi không phải admin và không có nhóm chung với `groups`.
4. **Log một dòng** lúc khởi động: khách nào, tính năng nào bật. Khi khách gọi "sao không thấy nút xuất CSV", dòng này
   trong `docker compose logs api` trả lời trong mười giây.

Mã: `lawext/customer.py` cạnh tệp này (`features.py` giữ nguyên).

## Vì sao `404` mà không `403`, và vì sao lỗi cấu hình làm api không lên

- `403` nói "có thứ này nhưng bạn không được dùng". Với tính năng làm riêng cho Phòng Pháp chế, chính sự tồn tại của nó
  (tên route, màn hình) đã là thông tin; người ngoài nhóm không cần biết. Đổi lại, khi chính người trong nhóm báo `404`,
  câu hỏi đầu tiên là "token của anh có nhóm đó không" (module 07).
- Lỗi gõ `[features.clause]` mà bị bỏ qua thì tính năng lặng lẽ tắt, khách nghĩ bạn giao thiếu. Dừng lúc khởi động
  với thông báo nêu tên khoá biến lỗi đó thành lỗi lúc cài, khi bạn còn đứng cạnh máy. Đây cũng là cách quillo xử lý
  extension lỗi.

## Phương án khác

- Flag trong database (bật/tắt không cần restart) hợp với SaaS có màn hình quản trị. Ở on-prem, tệp cấu hình nằm trong
  thư mục cài, được backup cùng `.env`, IT khách đọc và diff được, nên dễ kiểm toán hơn.
- Khi danh sách khách lớn dần, flag theo khách trong extension là nợ: mỗi khách một tổ hợp cần test. Tính năng nào bật
  ở hầu hết khách là ứng viên đưa vào sản phẩm (advanced 02).
