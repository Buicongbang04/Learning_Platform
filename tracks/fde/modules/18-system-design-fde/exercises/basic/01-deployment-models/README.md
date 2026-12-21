---
title: "Chọn mô hình triển khai cho sáu hồ sơ khách"
level: basic
services: []
files:
  - path: starter/deployment.md
    note: Bạn điền frontmatter và viết một đoạn cho mỗi khách
  - path: tests/fixtures/customers.yaml
    note: Sáu hồ sơ khách (hư cấu)
  - path: rubric.yaml
    note: Rubric judge dùng (đăng nguyên văn bên dưới)
  - path: tests/test_deployment_models.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/18-system-design-fde/exercises/basic/01-deployment-models -q
---

## Mục tiêu

Câu đầu tiên của mọi dự án FDE: sản phẩm chạy ở đâu? Cùng một sản phẩm có thể là SaaS cho khách này và gói air-gapped cho
khách kia. Bài này luyện đọc hồ sơ khách và tìm **ràng buộc quyết định**, thứ loại bỏ các mô hình khác, thay vì chọn theo
sở thích.

## Đề bài

Đọc `tests/fixtures/customers.yaml` (sáu khách hư cấu). Với mỗi khách chọn đúng một mô hình:

| Mô hình | Nghĩa trong bài |
| --- | --- |
| `saas` | Chạy trên hạ tầng của nhà cung cấp, dùng chung với khách khác (cô lập ở tầng ứng dụng) |
| `single-tenant-hosted` | Nhà cung cấp vận hành một bản **riêng** cho khách trên hạ tầng của nhà cung cấp, ở vùng khách chọn |
| `byoc` | Chạy trong **tài khoản cloud của khách**; nhà cung cấp vận hành từ xa bằng quyền khách cấp |
| `on-prem` | Chạy trên hạ tầng của khách; có đường mạng (dù hạn chế, qua proxy) để kéo bản cập nhật |
| `air-gapped` | Chạy trên hạ tầng của khách, **không** có đường mạng ra ngoài; cập nhật bằng bundle offline đã ký |

Viết `starter/deployment.md`:

- Frontmatter `choices`: đúng 6 id khách → một mô hình trong bảng.
- Phần thân: mỗi khách một đoạn (theo thứ tự trong `customers.yaml`), mở đầu bằng **tên đầy đủ** của khách, nêu ràng buộc
  quyết định và vì sao nó loại các mô hình còn lại. ≥ 600 và ≤ 3.000 ký tự sau chuẩn hoá.

Mỗi khách có một **tập chấp nhận** (mọi mô hình không vi phạm ràng buộc nào trong hồ sơ). Một số khách có hai lựa chọn bảo
vệ được; lý do nằm ở phần thân. Tập chấp nhận nằm trong `solutions/` (đọc sau khi làm, dựa trên tự giác).

## Tiêu chí đạt

`tests/test_deployment_models.py`:

- `test_every_customer_has_one_model`: đủ 6 khách, mô hình trong bảng.
- `test_model_defensible[<khách>]`: mô hình thuộc tập chấp nhận của khách đó.
- `test_body_names_every_customer`: phần thân có tên đầy đủ của cả 6 khách.
- `test_deployment_judge`: LLM-judge local theo rubric 6 mục (mỗi khách một mục), ngưỡng 3, **chỉ để tham khảo**; với
  `SOLUTION=1` bài mẫu phải đạt ngưỡng + 2 và một bản đối chứng chỉ có câu chung chung phải trượt.

Rubric, nguyên văn:

| Mục | Tiêu chí |
| --- | --- |
| `anh-duong` | Với Văn phòng luật Ánh Dương, nêu một điều kiện trong hồ sơ và một mô hình bị loại vì điều kiện đó. |
| `phuong-nam` | Với Ngân hàng Phương Nam, nêu một điều kiện trong hồ sơ và một mô hình bị loại vì điều kiện đó. |
| `vien-nghien-cuu` | Với Viện nghiên cứu kỹ thuật đặc biệt, nêu một điều kiện trong hồ sơ và một mô hình bị loại vì điều kiện đó. |
| `sao-viet` | Với Chuỗi bán lẻ Sao Việt, nêu một điều kiện trong hồ sơ và một mô hình bị loại vì điều kiện đó. |
| `an-phuoc` | Với Tập đoàn y tế An Phước, nêu một điều kiện trong hồ sơ và một mô hình bị loại vì điều kiện đó. |
| `thep-bac-bo` | Với Nhà máy Thép Bắc Bộ, nêu một điều kiện trong hồ sơ và một mô hình bị loại vì điều kiện đó. |

Cách judge chấm như module 13 (chi tiết ở `setup/fde/SOFT-SKILLS.md`). Tự chấm:

```bash
uv run python -m fdesoft judge tracks/fde/modules/18-system-design-fde/exercises/basic/01-deployment-models/starter/deployment.md tracks/fde/modules/18-system-design-fde/exercises/basic/01-deployment-models/rubric.yaml
```

## Gợi ý

### Gợi ý 1

Với mỗi khách, tìm câu trong hồ sơ bắt đầu bằng "phải", "không được", "cấm", "không có". Đó là ràng buộc; phần còn lại là
sở thích.

### Gợi ý 2

Năng lực vận hành của khách là ràng buộc thật: mô hình tốt nhất về bảo mật mà khách không ai chạy nổi là mô hình sai.
