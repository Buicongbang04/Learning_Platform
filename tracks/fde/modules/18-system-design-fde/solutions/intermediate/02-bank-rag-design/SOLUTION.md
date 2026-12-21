# Lời giải: RAG cho ngân hàng có phân quyền

Bài mẫu: `rag-design.md`. Tập chấp nhận: `key.yaml`. Bản đối chứng: `controls/rag-design-vague.md`.

## Tập chấp nhận và lý do

| Trường | Chấp nhận | Lý do từ brief |
| --- | --- | --- |
| `deployment` | `on-prem`, `air-gapped` | Dữ liệu không rời trung tâm dữ liệu (loại SaaS, bản riêng ở nhà cung cấp, BYOC). Air-gapped không vi phạm ràng buộc nào; on-prem hợp hơn vì đã có proxy được duyệt (lập luận chi phí thuộc phần judge) |
| `tenancy` | `shared-multi-tenant`, `hybrid` | Ngân sách một cụm GPU (loại bản riêng mỗi phòng); tách riêng một phòng nhạy cảm (kiểm toán, pháp chế) là `hybrid` |
| `acl_filter` | `pre-filter` | Lọc sau top-k làm rơi recall và có thể lộ trích dẫn (bài basic 03) |
| `update_channel` | `online-pull`, `signed-bundle-offline` | Kéo qua proxy được duyệt; gói chuyển tay cũng hợp lệ. `vendor-push` cần đường vào từ ngoài, trái chính sách mạng |
| `residency.leaves_site` | `false` | Quy định |
| `audit_retention_years` | ≥ 5 | Quy định lưu vết 5 năm |

## Điều phần thân cần nói

Chỗ áp quyền (trong truy vấn), nguồn quyền và độ trễ khi điều chuyển (cache nhóm có hạn), bằng chứng dữ liệu không rời
site (sơ đồ mạng, log proxy), đường cập nhật và người duyệt (Hội đồng thay đổi), cách chia tài nguyên và rủi ro "hàng xóm
ồn ào", nhật ký ai hỏi gì, trích tài liệu nào, ai đọc được nhật ký.

## Rubric (đăng ở README)

Sáu mục, ngưỡng 3. Bài mẫu 6/6 với `qwen2.5:3b` (số đo bên dưới); bản đối chứng dưới 3.


Đo ngày 21/12/2026, Ollama trên GPU, `qwen2.5:3b`, `fdesoft.judge` (cùng prompt và kiểm bằng chứng như `advise`), 3 lần chấm độc lập mỗi bản: bài mẫu **6/6, 6/6, 6/6**; bản đối chứng 2/6, 2/6, 2/6.
## Lỗi hay gặp

- `air-gapped` "cho chắc": được chấp nhận ở phần xác định, nhưng phần lập luận nên cân cái giá chuyển gói tay khi đã có đường
  cập nhật được duyệt.
- Một bản riêng mỗi phòng: 12 cụm GPU, vượt ngân sách.
- Quyền cache cả ngày: người bị điều chuyển vẫn đọc tài liệu phòng cũ tới hết ngày.
