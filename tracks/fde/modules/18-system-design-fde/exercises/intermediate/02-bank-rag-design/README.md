---
title: "Design doc: RAG cho ngân hàng có phân quyền theo phòng ban"
level: intermediate
services: []
files:
  - path: starter/rag-design.md
    note: Bạn điền frontmatter và viết phần thân
  - path: tests/fixtures/brief.yaml
    note: Yêu cầu và ràng buộc của ngân hàng (hư cấu)
  - path: rubric.yaml
    note: Rubric judge dùng (đăng nguyên văn bên dưới)
  - path: tests/test_bank_rag_design.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/18-system-design-fde/exercises/intermediate/02-bank-rag-design -q
---

## Mục tiêu

Ngân hàng (hư cấu) muốn một trợ lý hỏi đáp trên tài liệu nội bộ của 12 phòng ban, mỗi người chỉ thấy tài liệu phòng mình.
Bài này ghép các quyết định của module: mô hình triển khai, chia tenant, chỗ áp quyền, kênh cập nhật, nơi đặt dữ liệu,
nhật ký. Mỗi quyết định có **tập chấp nhận** suy từ ràng buộc trong brief; phần lập luận chấm bằng judge để tham khảo.

## Đề bài

Đọc `tests/fixtures/brief.yaml`. Viết `starter/rag-design.md`.

**Frontmatter:**

| Trường | Giá trị được phép |
| --- | --- |
| `deployment` | `saas`, `single-tenant-hosted`, `byoc`, `on-prem`, `air-gapped` (nghĩa như bài basic 01) |
| `tenancy` | `single-tenant` (một bản riêng mỗi phòng), `shared-multi-tenant` (một bản chung, cô lập bằng quyền), `hybrid` (chung, trừ phòng cần tách) |
| `acl_filter` | `pre-filter` (lọc quyền trong truy vấn), `post-filter` (lọc sau khi lấy top-k) |
| `update_channel` | `vendor-push` (nhà cung cấp đẩy vào), `online-pull` (hệ thống tự kéo qua mạng được phép), `signed-bundle-offline` (gói đã ký chuyển tay) |
| `residency` | `{data_center: <một trung tâm trong brief>, leaves_site: <true/false>}` |
| `audit_retention_years` | số nguyên năm giữ nhật ký truy cập |

Bộ chấm so mỗi trường với tập chấp nhận suy từ brief (nằm trong `solutions/`, đọc sau khi làm). `residency.leaves_site` và
`audit_retention_years` so thẳng với quy định trong brief.

**Phần thân** (≥ 600, ≤ 3.000 ký tự sau chuẩn hoá): sáu đoạn theo thứ tự rubric, mỗi đoạn mở đầu bằng một nhãn; nêu tên
trung tâm dữ liệu đã chọn và thời gian lưu nhật ký dạng `<n> năm`.

## Tiêu chí đạt

`tests/test_bank_rag_design.py`:

- `test_choice_defensible[deployment|tenancy|acl_filter|update_channel]`, `test_residency`, `test_audit_retention`.
- `test_body_mentions_data_center_and_retention`.
- `test_rag_design_judge`: LLM-judge local theo rubric 6 mục, ngưỡng 3, **chỉ để tham khảo**; với `SOLUTION=1`, bài mẫu
  phải đạt ngưỡng + 2 và một bản đối chứng mơ hồ phải trượt.

Rubric, nguyên văn:

| Mục | Tiêu chí |
| --- | --- |
| `acl` | Nêu tên thành phần hay câu truy vấn nơi áp quyền truy cập và hậu quả nếu chỉ lọc sau khi đã lấy kết quả. |
| `sync` | Nêu tên hệ thống nguồn của quyền người dùng và con số thời gian tối đa để một người bị điều chuyển mất quyền cũ. |
| `residency` | Nêu tên trung tâm dữ liệu đặt dữ liệu, chỉ mục và mô hình, kèm tài liệu cụ thể giao cho khách để họ tự kiểm rằng dữ liệu không ra ngoài. |
| `update` | Nêu đường bản cập nhật đi vào hệ thống và tên người hoặc hội đồng duyệt trước khi cài, kèm lịch duyệt. |
| `tenancy` | Nêu cách chia tài nguyên giữa các phòng ban và một rủi ro của cách chia đó. |
| `audit` | Nêu các trường được ghi cho mỗi câu hỏi, con số thời gian lưu và tên đơn vị được xem bản ghi đó. |

Tự chấm:

```bash
uv run python -m fdesoft judge tracks/fde/modules/18-system-design-fde/exercises/intermediate/02-bank-rag-design/starter/rag-design.md tracks/fde/modules/18-system-design-fde/exercises/intermediate/02-bank-rag-design/rubric.yaml
```

## Gợi ý

### Gợi ý 1

Ngân sách chỉ đủ một cụm GPU dùng chung: điều đó loại phương án nào cho `tenancy`?

### Gợi ý 2

Proxy có danh sách trắng là một đường mạng, nhưng Hội đồng thay đổi vẫn phải duyệt. Kênh cập nhật và quy trình duyệt là hai
câu hỏi khác nhau.
