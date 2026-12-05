# Lời giải: patch `ExtensionContext.allowed_prefixes` cho quillo

## Hướng làm

1. **Tìm chỗ quillo đã tính quyền.** `create_app` có hàm `allowed(user)`: `None` với admin, ngược lại
   `acl.prefixes(rules, set(user.groups))` (sắp xếp, bỏ trùng, tạo danh sách mới mỗi lần). `/api/ask`, `/api/documents`
   và upload đều dùng nó. Patch chỉ đưa đúng hàm đó vào `ExtensionContext`: một trường mới trong dataclass, một tham số
   khi dựng context. Không có bộ đọc `QUILLO_ACL` thứ hai, nên không thể lệch quy tắc.
2. **Test trước.** `test_allowed_prefixes_matches_acl` trong `tests/test_extensions.py`: một extension thử lọc
   `db_query` bằng `ctx.allowed_prefixes(user)`, với ACL có một nhóm hai thư mục, người thuộc hai nhóm, người không thuộc
   nhóm nào; kết quả phải bằng `/api/documents` của cùng người. Trên `base` test hỏng với `AttributeError` (đúng lý do),
   sau patch đạt.
3. **README.** Thêm `allowed_prefixes(user)` vào câu mô tả `ExtensionContext` ở mục Extension, kèm lời khuyên dùng nó
   thay vì tự đọc `QUILLO_ACL`. Docstring của `ExtensionContext` thêm một gạch đầu dòng tương ứng.
4. **Commit message** viết cho người không biết khách: vấn đề (`db_query` không áp ACL), bằng chứng (ba extension, ba
   bộ đọc, một bộ quên lọc) mà không nêu tên khách, giải pháp, vì sao an toàn (chỉ thêm trường, không đổi endpoint),
   test chứng minh gì.

Patch: `patches/0001-extensions-expose-allowed_prefixes-user-on-Extension.patch` cạnh tệp này (4 tệp, +41/−4 dòng).

## Rubric tự kiểm (ngoài test)

| Câu hỏi | Bản tốt |
| --- | --- |
| Patch có nhỏ nhất có thể không? | Một trường, một dòng nối, một test, hai đoạn tài liệu. Không đổi tên, không dọn dẹp tiện tay |
| Có tương thích ngược không? | Extension cũ không dùng trường mới vẫn chạy; không đổi hành vi endpoint nào |
| Có giải quyết gốc rễ không? | Có: extension dùng chính quy tắc của sản phẩm. Đưa thêm `db_query_visible(sql)` tự chèn điều kiện thì mạnh hơn nhưng phải phân tích SQL của extension, rủi ro hơn nhiều cho một patch từ hiện trường; ghi vào phần "hướng tiếp" của issue thay vì làm luôn |
| Có gì của khách lọt vào không? | Không tên khách, tên thư mục, tên extension, email công ty khách; tác giả là bạn |

## Sau khi gửi

- Mở issue/ticket cho đội sản phẩm kèm patch: mô tả vấn đề, bằng chứng, patch, và **điều bạn làm tạm ở khách** trong lúc
  chờ (giữ bộ đọc ACL trong extension, có test so với `/api/documents`).
- Khi bản quillo có `allowed_prefixes` được phát hành, sửa ba extension dùng nó và xoá bộ đọc tự viết: mã extension
  ngắn đi và hết một loại lỗi.
- Nếu cây quillo của repo đổi và patch không còn áp được (`git am` báo xung đột), dựng lại `base`, `git am --3way`,
  sửa xung đột, chạy lại test và xuất patch mới. Đội sản phẩm cũng sẽ yêu cầu đúng việc đó.
