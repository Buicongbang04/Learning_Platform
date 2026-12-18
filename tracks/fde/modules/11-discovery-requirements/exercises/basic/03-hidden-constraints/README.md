---
title: "Ràng buộc ẩn theo 5 nhóm từ hồ sơ khách và email của IT"
level: basic
services: []
files:
  - path: starter/constraints.md
    note: Bạn điền frontmatter (và tóm tắt ở phần thân)
  - path: tests/fixtures/ho-so-khach.md
    note: Hồ sơ khách do đội kinh doanh soạn (hư cấu)
  - path: tests/fixtures/email-it.md
    note: Email của Khối Công nghệ khách (hư cấu)
  - path: tests/test_hidden_constraints.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/11-discovery-requirements/exercises/basic/03-hidden-constraints -q
---

## Mục tiêu

Dự án AI ở doanh nghiệp lớn hiếm khi chết vì model kém. Nó chết vì một điều không ai nói trong buổi họp: tập đoàn mẹ
phải duyệt nhà cung cấp, hạ tầng đang đóng băng, hợp đồng với khách không cho dùng dữ liệu theo cách bạn định. Những
điều đó thường nằm sẵn trong giấy tờ trước buổi khảo sát: hồ sơ khách của đội kinh doanh, email của IT. Bài này tập đọc
giấy tờ đó như FDE, tìm ràng buộc, gắn nó vào nguồn và nói nó đổi kế hoạch thế nào.

## Đề bài

Hai tệp nguồn, tình huống và số liệu đều **hư cấu**:

- `tests/fixtures/ho-so-khach.md`: hồ sơ Tổng công ty Bảo hiểm Hướng Dương, mỗi dòng có mã `P01`…`P12`;
- `tests/fixtures/email-it.md`: email của anh Phát, Khối Công nghệ, mỗi dòng có mã `E01`…`E12`.

Điền frontmatter của `starter/constraints.md`:

| Trường | Kiểu | Quy tắc |
| --- | --- | --- |
| `constraints` | danh sách ≥8 mục | Mỗi mục `{group, statement, line, quote, impact}` |
| `group` | chuỗi | Một trong 5 nhóm dưới đây |
| `statement` | chuỗi | Ràng buộc bằng lời của bạn |
| `line` | chuỗi | Mã dòng nguồn: `P..` trong hồ sơ hoặc `E..` trong email |
| `quote` | chuỗi | ≥15 ký tự, chép **nguyên văn** từ dòng `line` (so sau khi gộp khoảng trắng) |
| `impact` | chuỗi ≥20 ký tự | Ràng buộc này đổi thiết kế, lịch hay chi phí của dự án thế nào |

Năm nhóm ràng buộc (`group`):

| Giá trị | Nhóm | Gồm |
| --- | --- | --- |
| `bao_mat` | Bảo mật | Ai được truy cập, xác thực, nhật ký, giám sát an ninh, truy cập của nhà cung cấp, mạng ra vào |
| `mua_sam` | Mua sắm | Ngân sách, quy trình duyệt chi, chào giá, đánh giá và duyệt nhà cung cấp, danh mục được phép mua hay cài |
| `it` | IT và vận hành | Hạ tầng được cấp, hệ điều hành, mạng, lịch đóng băng, người vận hành, công suất |
| `phap_ly` | Pháp lý và tuân thủ | Luật, thanh tra, kiểm toán, điều khoản hợp đồng với khách cuối, NDA |
| `du_lieu` | Dữ liệu | Dữ liệu ở đâu, chất lượng, định dạng, khối lượng, thời hạn giữ, dữ liệu thử, quyền dùng dữ liệu |

Một dòng có thể chứa ràng buộc thuộc nhiều nhóm. Ví dụ, một quy định về dữ liệu cá nhân vừa là pháp lý, vừa là dữ liệu.
Bộ chấm chấp nhận mọi nhóm bảo vệ được cho mỗi dòng. Tập chấp nhận nằm ở
`solutions/basic/03-hidden-constraints/key.yaml`; chấm dựa trên tự giác, đừng mở trước khi làm xong. Dòng không chứa
ràng buộc nào ảnh hưởng tới dự án (lời chào, mô tả chung) thì không dùng được.

## Tiêu chí đạt

`test_hidden_constraints.py` (không cần Ollama):

- `test_frontmatter_shape`: ≥8 mục, `group` thuộc 5 giá trị trên, `statement` không rỗng, `impact` ≥20 ký tự.
- `test_quotes_anchored`: mọi `line` là mã dòng có thật; mọi `quote` là chuỗi con nguyên văn của dòng đó.
- `test_groups_accepted`: dòng `line` có chứa ràng buộc, và `group` nằm trong tập nhóm chấp nhận của dòng đó.
- `test_every_group_covered`: mỗi nhóm trong 5 nhóm có ít nhất một ràng buộc hợp lệ, và các ràng buộc hợp lệ đến từ ít
  nhất 8 dòng nguồn khác nhau.

## Gợi ý

### Gợi ý 1

Với mỗi dòng, hỏi: "nếu tôi không biết điều này, dự án sẽ vấp ở tuần nào?". Dòng không trả lời được câu đó thường không
phải ràng buộc.

### Gợi ý 2

Ràng buộc ẩn hay đến gián tiếp: một câu về cổ đông, về lịch nâng cấp của hệ thống khác hay về hợp đồng mẫu với khách
cuối có thể là thứ chặn dự án lâu nhất.
