# M15: Design doc mở rộng cho 5 công ty con

## Mục tiêu

Pilot ở Pháp chế tập đoàn chạy ổn. Ban Tổng Giám đốc muốn đưa trợ lý hợp đồng tới bốn công ty con, và giao bạn viết design
doc trước khi mua máy. Hai công ty con là ngân hàng và bảo hiểm, có quy định giữ dữ liệu tại chỗ; ba site còn lại có thể dùng
chung một trung tâm. Không site nào ra internet, nên mỗi bản cập nhật phải đi tay, có ký số, theo thứ tự.

Milestone này viết `docs/design-m15.md`: frontmatter chứa các quyết định đo được (đặt site ở đâu, bao nhiêu node, tenancy, thứ
tự phát hành, failure mode, chi phí) để bộ chấm tính lại, và hai phần văn xuôi (`## Trade-off`, `## Cập nhật air-gapped`) để
LLM-judge đọc riêng.

Dựa trên [module 17](../../modules/17-system-design-core/README.md) (ước lượng, failure mode) và
[module 18](../../modules/18-system-design-fde/README.md) (mô hình triển khai, single hay multi-tenant, kênh cập nhật cho site
không internet, GPU dùng chung).

## Cài đặt

Không cần VM. Phần chấm xác định chỉ đọc tệp trong repo capstone; judge cần Ollama phía host như M11–M14
([setup/fde/SOFT-SKILLS.md](../../../../setup/fde/SOFT-SKILLS.md), `ollama pull qwen2.5:3b`). Repo phải còn
`reports/sizing.md` của M05 và `reports/roi.md` của M13 (tuỳ chọn thêm một báo cáo đo GPU, ví dụ `reports/gpu-cloud.md` của
Cloud lab C3).

## Việc cần làm

**Brief** (công bố nguyên văn, cũng nằm ở `tracks/fde/capstone/tests/fixtures/m15-brief.yaml`):

| id | Công ty con | users | docs | peak_qps | gpu | residency |
| --- | --- | --- | --- | --- | --- | --- |
| `hq` | Pháp chế tập đoàn | 40 | 12000 | 0.15 | false | false |
| `bank` | Ngân hàng Sao Việt | 60 | 30000 | 0.25 | false | true |
| `insure` | Bảo hiểm Sao Việt | 35 | 18000 | 0.12 | true | true |
| `retail` | Bán lẻ Sao Việt | 25 | 6000 | 0.06 | false | false |
| `logistics` | Vận tải Sao Việt | 15 | 4000 | 0.04 | false | false |

`tokens_per_answer` = 250; đơn giá một node `node_cost` = 180000000 đồng; `utilization` tối đa 0.7. `peak_qps` là số câu hỏi
mỗi giây lúc cao điểm, `residency: true` nghĩa là dữ liệu của công ty đó không được rời hạ tầng của chính nó.

Viết `docs/design-m15.md`. Frontmatter:

| Trường | Quy tắc |
| --- | --- |
| `sites` | Danh sách `{id, users, docs, peak_qps, gpu, residency}`, đúng 5 id của brief, mọi số và cờ khớp brief |
| `capacity` | `{tokens_per_s, tokens_per_answer, utilization, nodes}`, tuỳ chọn cặp `{gpu_tokens_per_s, gpu_source}`. `tokens_per_s` bằng `tokens_per_s` của `reports/sizing.md` (node CPU). `gpu_source` có dạng `reports/<tệp>.md#tokens_per_s`, trỏ một báo cáo đo GPU có đủ khoá `instance_type`, `gpu`, `model`, `tokens_per_s`, `measured_at` (dạng `reports/gpu-cloud.md` của C3), và `gpu_tokens_per_s` bằng số đó. `tokens_per_answer` bằng brief, `0 < utilization ≤ 0.7`, `nodes` là số nguyên theo công thức dưới |
| `placement` | Mapping đúng 5 id → `hub` hoặc `local`. Site có `residency: true` phải `local` |
| `tenancy` | Một trong `single-tenant-per-site`, `shared-multi-tenant`, `hybrid`; phải khớp `placement`: toàn `local` là `single-tenant-per-site`, toàn `hub` là `shared-multi-tenant`, có cả hai là `hybrid` |
| `updates` | `{signing, canary, rollout, rollback}`: `signing`, `rollback` là chuỗi khác rỗng; `rollout` là hoán vị của 5 id; `canary` là phần tử đầu của `rollout` và là site **ít `users` nhất** |
| `failure_modes` | ≥5 mục `{component, failure, impact, mitigation}`, chuỗi khác rỗng, ít nhất 3 `component` khác nhau |
| `cost` | `{node_cost, capex, opex_per_year}`: `node_cost` bằng brief, `capex = nodes × node_cost`, `opex_per_year = (operations_per_year + support_per_year) × số cụm`, hai khoá lấy từ `inputs` của `reports/roi.md` (M13), số cụm là số nhóm của công thức dưới (hub tính một, mỗi site `local` một) |

**Công thức số node.** Các site `hub` gộp thành một nhóm, mỗi site `local` là một nhóm riêng (site có lưu trú không dùng chung
node với site khác):

```text
nodes = Σ theo nhóm ceil( Σ peak_qps của nhóm × tokens_per_answer / (tốc độ của nhóm × utilization) )
```

Tốc độ của nhóm là `gpu_tokens_per_s` khi có báo cáo GPU **và** mọi site trong nhóm có `gpu: true` ở brief; còn lại là
`tokens_per_s` (CPU). Với brief này chỉ `insure` có GPU.

**Chi phí.** `node_cost` là đơn giá một node mới do brief cho (180 triệu đồng), khác `hardware_cost` của M13 (250 triệu đồng là
phần nâng cấp cho node pilot ở Pháp chế, khấu hao riêng). Vận hành và hỗ trợ của M13 tính cho **một** cụm, nên mỗi cụm thêm
một khoản như vậy mỗi năm. Kế hoạch đi từ pilot lên nhiều site nối với tiêu chí thoát pilot của
[M12](m12-scoping.md).

**Phần thân**: ít nhất một khối ```` ```mermaid ```` dạng `flowchart` có node mang đúng id của cả 5 site, và hai phần
`## Trade-off`, `## Cập nhật air-gapped`, mỗi phần 400–3.000 ký tự sau chuẩn hoá. Judge đọc **riêng** từng phần (design doc
đầy đủ dài hơn giới hạn 3.000 ký tự của judge).

## Kết quả nộp

`docs/design-m15.md` trong repo capstone (cùng `reports/sizing.md` hoặc báo cáo mà `capacity.source` trỏ tới).

```bash
uv run pytest tracks/fde/capstone/tests/test_m15.py -q -rs        # chấm xác định < 1 s; judge 15–140 s mỗi phần
```

## Tiêu chí đạt

`tests/test_m15.py`:

- [ ] `test_m15_sites_match_brief`, `test_m15_capacity_recomputed`, `test_m15_residency_and_tenancy`,
  `test_m15_rollout_plan`, `test_m15_failure_modes_and_cost`, `test_m15_diagram_covers_sites`: các quy tắc ở trên.
- [ ] `test_m15_judge[tradeoffs]`, `test_m15_judge[updates]`: hai phần chấm bằng LLM-judge local theo hai rubric 6 mục dưới
  đây, ngưỡng 3, **chỉ để tham khảo**, cùng cách chấm như M13–M14 (bài mẫu đạt ngưỡng + 2 với `SOLUTION=1`).
- [ ] `test_m15_judge_bad_control[...]`: chỉ chạy với `SOLUTION=1`, bản đối chứng đã cắt lý do phải trượt.

Rubric phần Trade-off (`tracks/fde/capstone/tests/rubrics/m15-tradeoffs.yaml`), nguyên văn:

| Mục | Tiêu chí |
| --- | --- |
| `residency` | Giải thích vì sao các site có ràng buộc lưu trú chạy cục bộ, nêu tên site và quy định đứng sau. |
| `hub` | Nêu lợi ích của việc gom các site còn lại về một trung tâm bằng số node hoặc số tiền. |
| `isolation` | Nêu cách cô lập dữ liệu giữa các công ty con trên phần dùng chung và cách kiểm điều đó. |
| `capacity` | Nêu số node tính ra và giả định tải đứng sau, kèm điều xảy ra khi tải vượt giả định. |
| `rejected` | Nêu một phương án đã cân nhắc và bỏ, kèm lý do bằng chi phí hay vận hành. |
| `owner` | Nêu một rủi ro của thiết kế đã chọn và người hoặc bộ phận theo dõi nó. |

Rubric phần Cập nhật air-gapped (`tracks/fde/capstone/tests/rubrics/m15-updates.yaml`), nguyên văn:

| Mục | Tiêu chí |
| --- | --- |
| `signing` | Nêu cách bản phát hành được ký và cách site kiểm chữ ký trước khi cài. |
| `channel` | Mô tả đường đi của bản phát hành tới các site không có internet. |
| `canary` | Nêu site nhận bản mới đầu tiên, lý do chọn site đó và thời gian theo dõi trước khi đi tiếp. |
| `gate` | Nêu điều kiện bằng con số để đi tiếp từ site này sang site sau. |
| `rollback` | Nêu cách quay lui một site mà không mất dữ liệu và thời gian quay lui. |
| `deferral` | Nêu cách xử lý site xin hoãn cập nhật và giới hạn của việc hoãn. |

Model judge nhỏ tìm bằng chứng tốt hơn khi mỗi ý một đoạn ngắn mở đầu bằng một nhãn ("Lưu trú: …", "Canary: …"), theo thứ tự
rubric, và câu làm bằng chứng nói bằng tên site và con số của bạn, không chép lời tiêu chí.

Chưa đặt `FDE_CAPSTONE_DIR` thì mọi test skip. Repo thiếu tệp thì FAIL kèm tên tệp; frontmatter sai kiểu thì FAIL kèm chỗ sai,
không ERROR.
