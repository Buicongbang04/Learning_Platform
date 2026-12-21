# Thiết kế: track Forward Deployed Engineer (FDE)

Ngày: 2026-11-03. Nguồn: roadmap.sh/forward-deployed-engineer (bản PDF ở `roadmap/forward-deployed-engineer.pdf`).

> Phase 1 đã dựng khác thiết kế ở vài điểm (runtime LLM, phần lab của repo capstone, nơi để bundle): xem
> **§12 As built (Phase 1)**; các chỗ nhắc Ollama ở §§6, 8–10 đọc theo §12.

## 1. Mục đích và lý do

FDE là kỹ sư được "cử ra hiện trường": ngồi cạnh khách hàng, hiểu bài toán của họ, rồi **tự mang sản phẩm
của công ty vào môi trường của khách và làm cho nó chạy**, kể cả khi môi trường đó không giống máy dev: không
internet, không GPU, OS cũ, proxy công ty, không có root, dữ liệu không được rời máy. Roadmap ghi rõ FDE không
phải vai trò cho người mới; đó là full-stack engineer có thêm kỹ năng hiện trường, AI, DevOps, cloud và kỹ năng
làm việc với khách.

Người học đã học xong hoặc đang học các track DE, DA, DS, AI Engineer, MLOps, DevOps, tức là đã có phần lớn
"đồ nghề". Thứ còn thiếu, theo lời người học: **cài đặt và dựng hệ thống ở máy khách, khảo sát máy, đưa sản phẩm
của mình lên máy khách**. Track này dạy **mang đồ nghề đó ra môi trường lạ** và làm việc như một FDE senior.

**Đầu ra:** người học tự dẫn được một "hợp đồng triển khai" từ đầu đến cuối: discovery với khách, chốt scope,
khảo sát máy, đóng gói, cài lên môi trường khó (air-gapped, có GPU thật), tích hợp dữ liệu và hệ thống của khách,
chứng minh hệ thống AI không hỏng và không "bịa", xử lý sự cố, bàn giao, báo cáo ROI, phản hồi lại cho team
product. Đồng thời qua được vòng phỏng vấn FDE (DSA, System Design, decomposition, nhập vai với khách).

**Mức senior:** track phủ **kiến thức và kỹ năng** của một FDE senior. Track nói thẳng: kiến thức senior không
thay được kinh nghiệm hiện trường thật; track giúp làm việc và phỏng vấn ở mức senior, chức danh vẫn cần kinh
nghiệm bảo chứng.

Người học đọc tiếng Việt, giữ thuật ngữ tiếng Anh.

## 2. Mục tiêu, ngoài phạm vi, điều cấm

**Bốn trụ, học sâu ngang nhau (người học chốt)**
1. **Triển khai tại hiện trường:** khảo sát môi trường, đóng gói, cài đặt offline/hạn chế quyền, GPU, tích hợp,
   xử lý sự cố từ xa, nâng cấp, bàn giao. Đây là trụ người học quan tâm nhất và là xương sống của track.
2. **Làm việc với khách:** requirements gathering, discovery & scoping, technical scoping & sequencing, trade-off
   scope/speed/quality, enterprise workflow, ROI & AI impact, stakeholder management, technical writing, product
   feedback loop.
3. **DSA và System Design** ở mức phỏng vấn senior (roadmap: "DSA is the first gate in FDE interviews").
4. **Cloud và IaC**, chia làm hai mục:
   - **Phần miễn phí** trong track chính: giả lập trên laptop (LocalStack, kind/k3d, máy ảo).
   - **Mục "Cloud lab (có phí)"** tách riêng, viết sẵn đầy đủ để người học làm khi có điều kiện (mục 4.3).

**"Sản phẩm công ty" (người học chốt):** một hệ thống AI hoàn chỉnh gồm web app full-stack, data pipeline nạp
tài liệu/dữ liệu của khách và ứng dụng LLM/RAG chạy model local. Track cấp sẵn sản phẩm này (mục 6). Người học
không xây nó từ đầu mà đóng gói, cài đặt, tuỳ biến, sửa và vận hành nó tại "máy khách", đúng như việc FDE làm
với sản phẩm của công ty mình.

**Máy khách giả lập (Claude chọn, người học đồng ý):** mỗi "khách" là một **VM QEMU/KVM** trên laptop, SSH vào
được, mỗi máy có "tật" riêng (mục 5). Không dùng container giả làm máy khách cho các bài cài đặt.
**PC RTX 3060 của người học** đóng vai "khách hàng có GPU thật" trong vài bài **tuỳ chọn**.

**Ba anti-goal người học quan tâm nhất (ưu tiên hàng đầu khi builder phải đánh đổi)**
- **Không có "happy path" giả.** Mỗi bài cài đặt/triển khai có **ít nhất một chỗ hỏng thật** do môi trường gây
  ra (không phải lỗi chính tả cài sẵn trong code): proxy chặn, cert công ty, glibc cũ, đĩa đầy, port bị chặn,
  SELinux, driver không khớp CUDA… Người học phải chẩn đoán rồi mới qua được.
- **Kỹ năng mềm không thành lý thuyết suông.** Mỗi module của trụ 2 bắt người học **viết ra tài liệu thật**
  (scoping doc, SOW, email báo tin xấu, status update, runbook, báo cáo ROI, product feedback) và tài liệu đó
  **được chấm**: phần có cấu trúc chấm bằng test, phần lập luận chấm bằng rubric và LLM-judge local.
- **Ra được portfolio và phỏng vấn.** Capstone là một repo khoe được (mục 7). Có bộ câu hỏi và bài luyện riêng
  cho vòng phỏng vấn FDE: DSA, System Design, decomposition interview, nhập vai với khách, take-home.

**Các điều cấm khác (làm vậy là hỏng dù chạy được)**
- **Lặp lại track cũ.** Docker, RAG, Terraform, K8s, Linux cơ bản, observability đã dạy ở DevOps/AE/MLOps/DE thì
  chỉ ôn nhanh (tối đa một heading `## ` mỗi chủ đề, có link về module gốc). Bài tập phải khác bài các track đó
  và tập trung vào môi trường lạ, khách hàng, ràng buộc.
- **Bài bắt buộc cần thứ người học chưa có**: cloud trả phí, PC, API key trả phí, tài khoản bên ngoài. Bài cần
  PC hoặc cloud là tuỳ chọn và tự skip.
- Test chỉ grep chuỗi trong khi chạy được công cụ thật. Test phụ thuộc mạng/dịch vụ chưa bật mà không tự skip.
- Phá vỡ track khác hoặc app hiện có.

**Ngoài phạm vi**
- Frontend/Backend dạy từ đầu (roadmap trỏ sang roadmap Frontend/Backend riêng). Track chỉ dạy **prototyping
  full-stack nhanh cho khách** dựa trên stack sẵn có của sản phẩm.
- Sales, pricing hợp đồng, luật hợp đồng. Chỉ dạy phần kỹ thuật của SOW/scope.
- Huấn luyện model. Model dùng sẵn qua Ollama.

## 3. Ràng buộc

- Cấu trúc thư mục, frontmatter, interview, quiz, capstone: đúng `CONTENT_SPEC.md`. Track id: `fde`.
- **App chỉ được sửa một chỗ nhỏ, kiểu thêm vào:** hiện mục "Cloud lab (có phí)" tách riêng khỏi danh sách module
  chính (vd. trường tuỳ chọn trên module trong `track.json` như `"section": "cloud-lab"`, app gom các module đó
  thành nhóm riêng có nhãn "Có phí", không tính vào tiến độ chính hoặc tính riêng). Track khác không cần đổi gì.
  Có test cho phần app thay đổi. Cách làm cụ thể: builder quyết.
- Mỗi module: 5–8 phần lý thuyết (`## `), ≥2 sơ đồ mermaid, phần cuối là tài liệu tham khảo. Module dùng công cụ
  lần đầu có `## 0. Cài đặt` theo quy ước của DevOps/MLOps (bảng phiên bản đã kiểm, checksum, cách gỡ, không
  `curl | sudo bash`).
- `interview.md` ≥12 câu mỗi module, có câu tình huống hiện trường ("khách nói X, bạn làm gì").
- Khoảng 7 bài mỗi module (3 Basic, 2–3 Intermediate, 2 Advanced); module DSA nhiều bài hơn (mục 4.1). Starter
  chạy test phải fail hoặc skip, không lỗi cú pháp. `SOLUTION=1` pass với Basic và Intermediate. Advanced có
  `SOLUTION.md` (hướng làm + rubric).
- Python 3.12, `uv`. Code không có comment inline; docstring chỉ khi thật cần.
- **Máy:** laptop 16 core, 31 GB RAM (khi đang dùng còn trống ~13 GB), 176 GB đĩa trống, RTX 3050 4 GB, có
  `/dev/kvm` và `qemu-system-x86_64`, có `kind`. Mỗi bài chạy tối đa **2 VM cùng lúc** (capstone tối đa 3).
  VM phụ (proxy, registry, Keycloak, file share) ≤2 GB; **VM chạy sản phẩm ≤5 GB**; tổng RAM VM trong một bài
  ≤8 GB. Ollama local đã có `qwen2.5:3b/7b`, `bge-m3`, `nomic-embed-text`.
- **LLM chạy ngay trong VM khách**, không gọi Ollama của host (giữ đúng bài học air-gapped/data residency). Model
  mặc định là model nhỏ quantized (cỡ 0.5–1.5B, builder đo và chọn) cùng embedding nhỏ, **đóng sẵn trong bundle
  offline**; model lớn hơn chỉ ở bài GPU (laptop 3050 hoặc PC 3060).
- **Thời gian chạy test:** nút "Run tests" của app cắt pytest sau 300 s (`app/server/workspace.ts`). Bài VM nhắm
  ≤5 phút nhờ **snapshot VM nối tiếp** (boot từ snapshot đã chuẩn bị, capstone milestone bắt đầu từ snapshot "sau
  milestone trước" do `fdekit` dựng từ lời giải tham chiếu). Bài nào vẫn vượt 5 phút thì README ghi rõ chạy bằng
  terminal (`run:`); không sửa timeout của app.
- **Runtime container ở máy khách:** IT khách đã cài sẵn theo hồ sơ (ngân hàng: Podman rootless; công ty luật: k3s;
  các khách khác: Docker hoặc Podman). Người học không phải cài runtime khi không có root. Riêng cách cài **không
  container** (`$HOME` + `systemd --user`, wheelhouse + binary) là một bài Advanced ở module 04, không phải đường
  đóng gói chính của sản phẩm.
- **Không đụng hạ tầng dùng chung track khác đang sửa.** DevOps làm ở máy khác; MLOps Phase 3 đang chạy ở các
  worktree khác. Vì vậy:
  - Helper riêng `fdekit.py` ở gốc repo (có test trong `tests/`). Không sửa `testkit.py`, `mlopskit.py`,
    `llmkit.py`; chỉ **dùng** helper sẵn có (`DockerLab`, `require_tool`, `run_sandboxed`, `llmkit.get_client`…).
  - Hạ tầng ở `setup/fde/`, cổng riêng không trùng các stack khác, remap được qua `setup/.env`.
  - `CONTENT_SPEC.md`: chỉ **thêm** mục "Track FDE" ở cuối. `data/download_dataset.py`, `data/README.md`: chỉ
    thêm entry mới.
  - Dependency Python mới vào môi trường mặc định, không hạ pin hiện có; xung đột thì chạy trong container
    (bài học MLOps: kiểm import được dưới pin pandas hiện tại trước khi thêm).
  - Validator `tests/test_fde_track.py` theo mẫu `tests/test_mlops_track.py`.
- Làm trong worktree `../DataScience-fde`, nhánh `fde-track`. Rebase lên `origin/main` trước khi mở PR.
- **Các bài học quy trình từ MLOps** (đưa vào mọi brief): quote giá trị `text` trong quiz; mọi quy tắc test chấm
  phải được nói trong README/milestone; bài sự cố: README chỉ tả triệu chứng, tên hàm/API trong starter không
  lộ nguyên nhân; không gọi `docker` trần; không xoá tài nguyên chỉ theo nhãn dùng chung (agent song song xoá
  nhầm của nhau); ngưỡng thời gian chừa gấp đôi; chấm bằng công cụ thật, không mô phỏng bằng Python.

## 4. Danh sách module

### 4.1 Track chính (miễn phí)

| # | id | Module | Nội dung chính |
| --- | --- | --- | --- |
| 00 | `00-introduction` | FDE là gì | Nguồn gốc (Palantir "Delta/Echo"), FDE ở các công ty AI hiện nay; khác Solutions Engineer / Sales Engineer / Consultant / SWE; một tuần làm việc của FDE; **bản đồ đồ nghề đã học** ở các track khác (link); giới thiệu "sản phẩm công ty" và các "khách hàng" của track; vòng phỏng vấn FDE |
| 01 | `01-site-survey` | Khảo sát môi trường khách | Checklist trước khi đến; đọc hệ thống lạ: OS/kernel/glibc, CPU/RAM/disk/inode, GPU/driver, mạng (DNS, route, proxy, MTU, port ra/vào), thời gian/NTP, SELinux/AppArmor, ulimit, user/quyền; **viết script site-survey** chạy không cần root, xuất báo cáo JSON + Markdown; so với yêu cầu tối thiểu của sản phẩm (preflight) |
| 02 | `02-packaging-delivery` | Đóng gói cho môi trường lạ | Bundle cài được ở mọi nơi: image tarball (`docker save`/OCI layout), wheelhouse offline (`uv`), binary tĩnh, model weights; **installer idempotent** có preflight, rollback, log; versioning và tương thích ngược; SBOM, checksum, ký bundle (cosign); cấu hình theo khách (values/profile) |
| 03 | `03-airgapped-proxy` | Air-gapped, proxy và cert công ty | Cài không có internet: registry nội bộ, mirror apt/dnf/pip, chuyển bundle qua "USB" (ổ ảo); **proxy công ty** (HTTP(S)_PROXY, NO_PROXY, proxy cho Docker daemon), **TLS inspection** và CA nội bộ (trust store hệ thống, Python, Node, container); kiểm tra toàn vẹn khi chuyển |
| 04 | `04-restricted-hosts` | Máy bị khoá và máy cũ | Không có root: rootless Podman/Docker, `systemd --user`, cài vào `$HOME`; SELinux enforcing (context, boolean), firewall (firewalld/nftables); OS cũ (RHEL/Rocky 8, Ubuntu 20.04): glibc, Python hệ thống, container cũ; đĩa gần đầy, `/tmp` noexec, giới hạn ulimit; Windows/WSL ở mức nhận biết |
| 05 | `05-gpu-field` | GPU ở máy khách | Ma trận driver ↔ CUDA ↔ container toolkit; chẩn đoán `nvidia-smi`, CDI; định cỡ LLM theo VRAM (quantization, context length, batch), **fallback CPU**; benchmark và báo cáo năng lực phần cứng cho khách; vLLM/llama.cpp/Ollama so sánh khi triển khai on-prem. Bài trên PC 3060 là tuỳ chọn, có đường laptop 3050/CPU |
| 06 | `06-k8s-at-customer` | Cài lên Kubernetes của khách | Khách đã có cluster và bạn **không có cluster-admin**: namespace-scoped install, Helm chart của sản phẩm (values theo khách), image từ registry nội bộ, PSA/securityContext, quota, NetworkPolicy chặn sẵn; **k3s air-gapped** khi khách chưa có cluster; OpenShift ở mức khác biệt cần biết. K8s cơ bản trỏ về DevOps 10–12 |
| 07 | `07-customer-integration` | Tích hợp hệ thống và dữ liệu của khách | SSO (OIDC/SAML qua Keycloak, LDAP/AD); kết nối nguồn dữ liệu khách (DB, file share SMB/NFS, S3-compatible, export từ hệ thống cũ) mà **dữ liệu không rời máy**; connector tuỳ biến; secret theo chính sách khách (Vault/file/env); **security questionnaire** và review bảo mật của khách; data residency, PII |
| 08 | `08-field-troubleshooting` | Xử lý sự cố tại hiện trường | Quy trình chẩn đoán có hệ thống khi **chỉ có quyền hạn chế** (khách gõ lệnh qua screen-share, chỉ đọc log được gửi lại); journalctl, `ss`, `strace`, `tcpdump`, `curl -v`, `openssl s_client`, DNS; **support bundle** (script thu log/config đã che secret); tái hiện lỗi của khách ở lab; escalation sang team product với bằng chứng |
| 09 | `09-production-trust` | Chứng minh hệ thống không hỏng, không "bịa" | Roadmap: "proving to customers that what they built won't break or go rogue". Eval suite trên **dữ liệu của khách** (groundedness, citation, refusal), guardrails, red-team cơ bản (prompt injection qua tài liệu), giám sát đã ship cùng sản phẩm, backup/restore, **nâng cấp tại chỗ và rollback**, SLA/SLO thực tế cho on-prem; acceptance test cùng khách. Eval/LLM-judge cơ bản trỏ về AE 20 |
| 10 | `10-rapid-prototyping` | Prototype full-stack nhanh cho khách | Tuỳ biến sản phẩm theo workflow của khách trong vài ngày: thêm màn hình/endpoint, connector, prompt và retrieval theo domain; demo-driven development; "throwaway vs productize"; giữ fork tối thiểu và đẩy thay đổi chung về product; feature flag theo khách |
| 11 | `11-discovery-requirements` | Discovery và requirements gathering | Phỏng vấn discovery (câu hỏi mở, "5 whys", quan sát workflow thật), **enterprise workflow mapping** (as-is/to-be, ai làm gì, hệ thống nào), tách yêu cầu thật khỏi giải pháp khách tự nghĩ ra, ràng buộc ẩn (bảo mật, mua sắm, IT); **stakeholder simulator**: LLM local đóng vai khách có yêu cầu ẩn, người học phải hỏi ra |
| 12 | `12-scoping-sequencing` | Scoping, sequencing và trade-off | Technical scoping, chia giai đoạn (pilot → production), sequencing theo rủi ro và phụ thuộc, ước lượng có khoảng tin cậy; **scope/speed/quality** và nói "không"; MoSCoW; SOW phần kỹ thuật, tiêu chí nghiệm thu; change request khi scope trôi |
| 13 | `13-business-roi` | Business acumen, ROI & AI impact | Hiểu khách kiếm tiền và tốn tiền ở đâu; đo baseline trước khi triển khai; **mô hình ROI** (giờ công tiết kiệm, lỗi giảm, chi phí GPU/hạ tầng/vận hành), TCO on-prem vs cloud; đo AI impact sau triển khai; trình bày cho CFO/CTO |
| 14 | `14-communication-stakeholders` | Giao tiếp, stakeholder và feedback loop | Bản đồ stakeholder (sponsor, user, IT, security, procurement); status update, **báo tin xấu**, escalation; technical writing: design doc, runbook, README bàn giao, exec summary; demo cho khách; **product feedback loop**: viết feedback có bằng chứng, ưu tiên hoá, đóng vòng với khách |
| 15 | `15-dsa-core` | DSA I: nền tảng phỏng vấn | Big-O; arrays/strings, hashing, two pointers, sliding window, stack/queue, binary search, linked list, intervals, prefix sum; **~25 bài** chấm bằng test (có test hiệu năng chặn lời giải sai độ phức tạp) |
| 16 | `16-dsa-advanced` | DSA II: cây, đồ thị, DP | Tree/BST, heap, graph (BFS/DFS, topo sort, Dijkstra, union-find), trie, backtracking, DP (1D/2D/knapsack/interval), greedy; **~25 bài**; bài "đề thực tế" kiểu FDE (parse log, gộp sự kiện, lịch phụ thuộc) |
| 17 | `17-system-design-core` | System Design I | Khung trả lời; ước lượng; cache, queue, DB/sharding/replication, consistency, rate limit, idempotency; các đề kinh điển; ôn từ DevOps/DE có link |
| 18 | `18-system-design-fde` | System Design II: thiết kế cho khách | Thiết kế **bị ràng buộc bởi khách**: on-prem/hybrid/BYOC, multi-tenant vs single-tenant per customer, air-gapped update channel, RAG trên tài liệu có phân quyền, inference GPU dùng chung, data residency; bộ đề mức senior có rubric |
| 19 | `19-cloud-iac` | Cloud & IaC cho FDE (miễn phí) | Mô hình triển khai vào **tài khoản cloud của khách** (BYOC): cross-account IAM role, VPC/subnet/private endpoint, peering, KMS; **Terraform với LocalStack**, module tái dùng theo khách, state và quyền; Terraform cơ bản trỏ về DevOps 08 |
| 20 | `20-fde-interview` | Vòng phỏng vấn FDE | Cấu trúc vòng phỏng vấn FDE; **decomposition interview** (bài toán mơ hồ → kế hoạch); nhập vai khách (với stakeholder simulator); behavioral (STAR, câu chuyện hiện trường); take-home; tổng hợp portfolio từ capstone |

Module 15–16 không phụ thuộc module trước; README track ghi rõ **có thể học song song từ đầu** (mỗi tuần vài bài).
Topic con và tên bài: builder quyết, miễn phủ đủ nội dung trên.

### 4.2 Đối chiếu roadmap PDF

| Mục roadmap | Ở đâu |
| --- | --- |
| Introduction, Roles & Responsibilities | 00 |
| Frontend / Backend skills (full apps cho khách) | 10 (+ sản phẩm cấp sẵn), trỏ về roadmap ngoài |
| Linux skills | 01, 04, 08 (trỏ về DevOps 01) |
| DSA & System Design | 15–18, 20 |
| AI Engineering skills | 05, 09, 10 (trỏ về AE) |
| DevOps skills, cloud platform, IaC | 02, 03, 06, 19, Cloud lab |
| "Won't break or go rogue in production" | 09 |
| Requirements Gathering, Discovery & Scoping | 11 |
| Technical Scoping & Sequencing, Trade-offs | 12 |
| Business Acumen, ROI & AI Impact, Enterprise Workflow | 11, 13 |
| Communication, Technical Writing, Stakeholder Mgmt, Product Feedback Loop | 14 |

### 4.3 Mục "Cloud lab (có phí)"

Tách riêng trong app (mục 3). Viết sẵn đầy đủ (lý thuyết, bài, lời giải), mọi test tự skip khi không có credential.
Mỗi bài ghi **chi phí ước tính**, dùng free tier khi có, có **budget alarm** dựng trước tiên và bước **`destroy`
bắt buộc** kèm script kiểm không còn tài nguyên tính phí.

| # | id | Lab | Nội dung |
| --- | --- | --- | --- |
| C1 | `c1-aws-byoc` | Triển khai vào tài khoản AWS "của khách" | Hai account (vendor + customer, dùng AWS Organizations hoặc hai account free tier); cross-account role; Terraform dựng VPC private + EC2/ECS; sản phẩm chạy không có public IP, truy cập qua SSM |
| C2 | `c2-gcp-azure` | Cùng bài trên GCP hoặc Azure | Khác biệt IAM/networking cần biết khi khách dùng cloud khác |
| C3 | `c3-cloud-gpu-inference` | GPU trên cloud cho khách | Thuê GPU theo giờ (spot), deploy LLM serving, đo chi phí/token so với on-prem, tắt tự động |

Thiếu credential thì đây chỉ là tài liệu đọc; không bài nào của track chính phụ thuộc mục này.

## 5. Môi trường thực hành: VM "khách hàng"

**Helper `fdekit.py`** (có test): builder quyết API, tối thiểu cần:
- Dựng VM từ **cloud image chính thức** (tải một lần, kiểm sha256, cache trong `data/raw/`) bằng QEMU/KVM +
  cloud-init; overlay qcow2 để **reset về trạng thái sạch** trong vài giây; SSH bằng key sinh riêng cho lab.
- Áp **"hồ sơ khách"** lên VM bằng cloud-init/script: chặn egress (chỉ còn đường qua proxy hoặc không gì cả),
  proxy có TLS inspection với CA riêng, user không sudo, SELinux enforcing, đĩa nhỏ, OS cũ, DNS nội bộ…
- Mạng lab tách biệt (user-mode hoặc bridge riêng), chỉ bind `127.0.0.1` phía host; không đụng mạng thật của máy.
- Gate: skip khi không có `/dev/kvm`, thiếu image, thiếu RAM. Dọn VM theo id riêng của lần chạy (bài học MLOps).
- Gate PC GPU: skip khi biến môi trường cấu hình SSH tới PC chưa có. Đến bài cần PC thì **dừng, hướng dẫn người
  học bật SSH và tạo user lab** (theo memory: không tự truy cập PC).

**Danh mục khách gợi ý** (builder có thể đổi, giữ đa dạng):

| Khách (hư cấu) | Máy | "Tật" chính |
| --- | --- | --- |
| Ngân hàng | Rocky/RHEL-compatible 8 | air-gapped hoàn toàn, SELinux enforcing, không root |
| Bệnh viện | Ubuntu 20.04 cũ | proxy có TLS inspection, CA nội bộ, đĩa nhỏ |
| Nhà máy | Debian, ít RAM | không GPU, mạng chập chờn, phải chạy CPU |
| Công ty luật (capstone) | Ubuntu 22.04 + K8s (k3s) do IT khách quản | namespace-scoped, registry nội bộ, cần GPU (PC tuỳ chọn) |

**Chỗ hỏng thật** (anti-goal "không happy path"): mỗi bài cài đặt sinh ra ít nhất một lỗi từ chính hồ sơ khách,
không phải từ code cố tình hỏng. README chỉ mô tả bối cảnh và triệu chứng, nguyên nhân chỉ có trong `solutions/`.
Test kiểm **kết quả cuối trên VM** (dịch vụ trả lời đúng qua SSH tunnel, installer chạy lại idempotent, báo cáo
survey khớp thực tế VM).

## 6. "Sản phẩm công ty"

Track cấp sẵn một sản phẩm AI hư cấu (tên: builder đặt, không trùng thương hiệu có thật) trong
`tracks/fde/product/`, có **nhiều version phát hành** (vd. v1.0, v1.1 có migration DB) để có bài nâng cấp/rollback.

- **Web app:** frontend nhẹ + backend FastAPI, đăng nhập (local + OIDC), phân quyền theo nhóm tài liệu.
- **Data pipeline:** worker nạp tài liệu (PDF/DOCX/HTML) và dữ liệu có cấu trúc từ nguồn của khách, chunk, embed.
- **LLM/RAG:** Postgres + pgvector, LLM và embedding qua **Ollama** (model nhỏ mặc định, model lớn khi có GPU),
  trả lời có trích dẫn, có eval harness và metric.
  *Quyết định của plan:* runtime LLM đóng trong bundle là **llama.cpp server** (API tương thích OpenAI, model GGUF
  ghim trong `fdekit.MODELS`); Ollama vẫn dùng được cho các bài GPU.
- **Vận hành:** healthcheck, metrics, log có cấu trúc, script backup/restore, support bundle.
- Có cả Compose bundle và Helm chart. Kích thước bundle offline giữ ở mức hợp lý cho laptop (builder đo và ghi).

Sản phẩm là **công cụ của bài**, không phải chủ đề dạy: người học không phải đọc hết code, nhưng code phải sạch
để làm bài tuỳ biến (module 10) và chẩn đoán (module 08). Sản phẩm có test riêng.

## 7. Capstone: triển khai trợ lý hợp đồng cho một công ty luật

**Khách (hư cấu):** phòng pháp chế của một tập đoàn muốn trợ lý AI tra cứu và rà soát hợp đồng. Hợp đồng là dữ
liệu mật, **không được rời khỏi máy chủ của khách**, IT khách quản K8s và chặn internet.

**Dữ liệu thật:** **CUAD** (Contract Understanding Atticus Dataset, ~510 hợp đồng thật, nhãn chuyên gia cho 41 loại
điều khoản, CC BY 4.0). Nhãn chuyên gia dùng để dựng eval "có tìm đúng điều khoản không, có bịa không". Builder kiểm
nguồn tải, license và sha256, thêm entry vào `data/download_dataset.py`.

**Milestone** (test `test_mNN_*`; `SOLUTION=1` chấm `capstone/solutions/project/`). Mỗi milestone sau một module:

| M | Sau module | Nội dung |
| --- | --- | --- |
| m01 | 01 | Khảo sát VM của khách bằng script site-survey; báo cáo khoảng cách so với yêu cầu sản phẩm |
| m02 | 02 | Bundle offline cho đúng khách này, installer có preflight dựa trên báo cáo m01 |
| m03 | 03 | Cài qua môi trường air-gapped + registry nội bộ; xác minh toàn vẹn bundle |
| m04 | 04 | Chạy dưới ràng buộc bảo mật của khách (không root, SELinux) |
| m05 | 05 | Định cỡ model theo phần cứng; CPU fallback; (tuỳ chọn) chạy trên PC GPU |
| m06 | 06 | Cài bằng Helm vào namespace k3s của khách, không cluster-admin |
| m07 | 07 | SSO qua Keycloak của khách; nạp CUAD qua connector từ "file share" của khách; phân quyền tài liệu |
| m08 | 08 | Sự cố dựng sẵn ở hiện trường; chẩn đoán chỉ qua support bundle và lệnh "nhờ khách gõ"; báo cáo sự cố |
| m09 | 09 | Eval suite trên nhãn CUAD + red-team prompt injection; nâng cấp v1.0 → v1.1 tại chỗ và rollback; acceptance test |
| m10 | 10 | Tuỳ biến cho workflow pháp chế (vd. bảng rà soát điều khoản rủi ro), giữ fork tối thiểu |
| m11 | 11 | Discovery với stakeholder simulator → tài liệu yêu cầu (chấm theo yêu cầu ẩn hỏi ra được) |
| m12 | 12 | Scoping doc + kế hoạch pilot → production + tiêu chí nghiệm thu |
| m13 | 13 | Báo cáo ROI dựa trên số đo thật từ m09 (thời gian rà soát, độ chính xác) |
| m14 | 14 | Gói bàn giao: runbook, README vận hành, exec summary, product feedback gửi team product |
| m15 | 18 | Design doc: mở rộng cho 5 công ty con (multi-site, cập nhật air-gapped, GPU dùng chung) |
| m16 | 20 | Đánh giá độc lập mức senior: khách mới với hồ sơ máy lạ, người học tự đi trọn vòng (survey → cài → sự cố → bàn giao) theo rubric; repo capstone hoàn chỉnh làm portfolio |

**Capstone là một dự án riêng ngoài repo học (người học chốt):** repo học này **chỉ chứa đề và hướng dẫn** của
capstone. Người học làm capstone trong **một repo Git riêng** do chính họ tạo (vd. `~/projects/<tên-dự-án>`), như một
dự án setup thật, đẩy lên GitHub public để làm portfolio.
- Milestone đầu tiên (m00, trước m01) hướng dẫn tạo repo riêng: cấu trúc thư mục đề xuất, `Makefile`/`justfile`,
  README case study, license, `.gitignore` chặn secret/key lab/dữ liệu. Repo riêng **tự chứa**: phần lab nó cần (dựng
  VM, hồ sơ khách) và bản phát hành của sản phẩm được lấy về theo hướng dẫn (bundle phát hành từ repo học, có
  checksum), không import code từ repo học khi chạy.
- **Bộ chấm ở repo học** trỏ vào repo riêng qua biến môi trường (vd. `FDE_CAPSTONE_DIR`), tự skip khi chưa đặt.
  Test kiểm hành vi thật (VM, dịch vụ, tài liệu có frontmatter) như mục 8, cộng kiểm repo riêng không phụ thuộc repo
  học và không lọt secret.
- **Lời giải tham chiếu** vẫn cần để builder kiểm bộ chấm (`SOLUTION=1`). Nó nằm ở `capstone/solutions/` như các track
  khác, dạng hướng dẫn và dự án mẫu; người học không copy nó sang repo riêng.
- **License:** sản phẩm hư cấu phát hành MIT để người học được đưa bundle vào repo public; CUAD **không đưa vào repo**,
  chỉ có script tải kèm ghi công đúng yêu cầu CC BY 4.0.
- Đẩy lên GitHub là người học tự làm (track chỉ hướng dẫn).

Thứ tự milestone tuần tự theo hợp đồng thật. Builder có thể đổi thứ tự trụ 2 (11–14) lên trước nếu thấy hợp lý
hơn về sư phạm (discovery thường xảy ra trước khi cài), miễn ghi lý do.

## 8. Dạng bài và cách chấm

`pytest` là bộ chấm duy nhất; test gọi công cụ thật và tự skip khi thiếu KVM, image, Ollama, PC, credential.

- **Bài hiện trường (VM):** người học viết script/cấu hình/installer, test dựng VM với hồ sơ khách, chạy bài của
  người học qua SSH, kiểm kết quả cuối (dịch vụ trả lời, idempotent, báo cáo đúng). Thời gian mỗi bài mục tiêu
  ≤10 phút kể cả boot VM (không kể tải image lần đầu); builder đo và chỉnh.
- **Bài code:** Python có tên cố định trong `starter/`, như các track khác.
- **Bài DSA:** hàm có signature cố định, test đúng sai + test hiệu năng (input lớn với giới hạn thời gian có
  dư gấp đôi) để chặn lời giải sai độ phức tạp.
- **Bài tài liệu (trụ 2, System Design):** người học nộp tệp Markdown có **frontmatter YAML bắt buộc** (vd. danh
  sách scope must/should/won't, ước lượng có min/max, rủi ro, tiêu chí nghiệm thu, con số ROI). Test kiểm phần có
  cấu trúc một cách xác định (đủ trường, số liệu nhất quán, ROI tính đúng từ input). Phần lập luận chấm bằng
  **LLM-judge qua `llmkit`** (Ollama local) theo rubric công khai trong README; test judge tự skip khi không có
  Ollama và có ngưỡng chừa biên. Rubric đầy đủ + bài mẫu trong `solutions/`.
- **Stakeholder simulator:** LLM local đóng vai khách theo persona có **yêu cầu ẩn**; người học hỏi qua CLI, transcript
  được lưu; tài liệu yêu cầu được chấm theo số yêu cầu ẩn phát hiện được. Persona và yêu cầu ẩn chỉ nằm trong
  `solutions/` (hoặc được mã hoá nhẹ để không lộ khi đọc lướt).
- **Quiz `knowledge`** cho câu chọn công cụ/tình huống.

## 9. Thứ tự làm (gợi ý cho plan)

- **Phase 1:** hạ tầng (`fdekit.py` + VM lab, sản phẩm v1.0 + v1.1, `setup/fde/`, entry dữ liệu CUAD và cloud image,
  thay đổi app cho mục Cloud lab, `track.json` với `status: active`, README track, mục "Track FDE" trong
  `CONTENT_SPEC.md`, validator), module 00–03, m00–m03.
- **Phase 2:** module 04–10, m04–m10.
- **Phase 3:** module 11–14 (trụ 2), m11–m14.
- **Phase 4:** module 15–20, Cloud lab C1–C3, m15–m16.

Subagent-driven, implementer và reviewer độc lập mỗi task, review toàn nhánh cuối mỗi phase; làm liên tục hết track,
chỉ dừng khi cần người học (PC, credential cloud, merge/push).

## 10. Quyết định của Claude (người học chưa duyệt từng điểm)

1. Track id `fde`, 21 module (00–20) + 3 Cloud lab, ~150 bài, 16 milestone.
2. VM QEMU/KVM + cloud-init làm máy khách; tối đa 2 VM mỗi bài (3 ở capstone).
3. Capstone dùng CUAD (công ty luật) vì là dữ liệu thật, có license mở, có nhãn chuyên gia để dựng eval chống "bịa".
4. Kỹ năng mềm chấm bằng frontmatter có cấu trúc (xác định) + LLM-judge local (tự skip).
5. Stakeholder simulator bằng LLM local cho discovery và phỏng vấn nhập vai.
6. Sản phẩm dùng Postgres + pgvector + Ollama + FastAPI, có Compose và Helm, hai version để dạy nâng cấp.
7. Cloud lab nhắm AWS trước (C1), GCP/Azure sau (C2).
8. DSA ~50 bài trong hai module, học song song từ đầu được.
9. LLM chạy trong VM khách với model nhỏ đóng trong bundle; VM sản phẩm ≤5 GB, tổng ≤8 GB mỗi bài.
10. Giữ timeout 5 phút của app; dùng snapshot VM nối tiếp, bài quá dài chạy bằng terminal.
11. Runtime container do IT khách cài sẵn; cài không container chỉ là bài Advanced module 04.
12. Capstone làm trong repo riêng của người học; repo học chấm qua `FDE_CAPSTONE_DIR`, lời giải mẫu vẫn ở `capstone/solutions/`.

## 11. Để builder quyết

- Phiên bản cụ thể mọi công cụ, distro và cloud image (bản ổn định, ghi vào `## 0. Cài đặt`).
- API của `fdekit.py`, cách mô phỏng proxy TLS inspection, mạng lab.
- Tên sản phẩm, frontend stack nhẹ nhất đủ dùng, cấu trúc code sản phẩm.
- Cổng của `setup/fde/`, model Ollama mặc định cho judge và simulator.
- Cách hiện mục Cloud lab trong app (miễn tách riêng, có nhãn có phí, không phá track khác).
- Tên và số lượng bài trong từng module, miễn đủ nội dung mục 4.

## 12. As built (Phase 1)

Ghi lại chỗ bản dựng Phase 1 (module 00–03, capstone m00–m03) khác thiết kế ở trên. Khi mâu thuẫn, mục này thắng.

- **Runtime LLM là llama.cpp, không phải Ollama.** Sản phẩm `quillo` chạy LLM và embedding bằng **llama.cpp server**
  (API tương thích OpenAI), model GGUF ghim sha256 trong `fdekit.MODELS`, đóng trong bundle offline. Mọi chỗ nhắc
  Ollama cho sản phẩm (§6, §10 mục 6 "Postgres + pgvector + Ollama + FastAPI") đọc là llama.cpp. Ollama ở §8 (LLM-judge
  qua `llmkit`) và §10 mục 4–5 (judge, stakeholder simulator) chưa dùng ở Phase 1; khi dựng thì là công cụ phía host của
  bộ chấm, không phải runtime trong VM khách. §3 "LLM chạy ngay trong VM khách" vẫn đúng, chỉ khác runtime.
- **Repo capstone mang script và bước lấy bản phát hành, phần lab ở lại repo học.** Repo riêng của người học chứa
  `Makefile`, `survey/`, `delivery/` (`release.lock` ghim version + sha256, `fetch_release.sh`, `fetch_compose.sh`,
  `build_bundle.sh`, `install.sh`, `verify.sh`) và tài liệu; nó **không** chứa phần dựng VM hay hồ sơ khách như §7 dự
  kiến. Lab (`fdekit`: VM QEMU, `customer_site`, proxy, registry) ở lại repo học và chỉ bộ chấm dùng; repo riêng chạy
  `make install/verify` tới máy đích qua biến `SSH`, nên tự chứa mà không cần copy lab.
- **Bundle tar không nằm trong repo public.** `quillo-X.Y.Z.tar` (~1,1 GB, vượt giới hạn 100 MB/tệp của GitHub) không
  commit vào repo học hay repo capstone. Repo học dựng nó bằng `tracks/fde/product/release.py build` (hoặc sau này đưa
  lên GitHub Release); repo capstone lấy qua `fetch_release.sh` từ `QUILLO_RELEASE_DIR` và kiểm sha256 đã ghim trong
  `release.lock`. `.gitignore` của repo capstone chặn `*.tar`. Câu "đưa bundle vào repo public" ở §7 đọc là "phát hành
  bundle công khai (Release), không commit".

## 13. As built (Phase 2)

Ghi lại chỗ bản dựng Phase 2 (module 04–10, capstone m04–m10, hạ tầng `fdekit` và sản phẩm `quillo` đi kèm) khác thiết
kế ở trên hoặc chốt những điểm thiết kế để ngỏ. Khi mâu thuẫn, mục này thắng (và thắng cả §12 nếu hai mục trái nhau).

### Quyết định của plan Phase 2 (cần người học duyệt)

1. **SSO/ACL không đổi schema.** ACL theo tiền tố thư mục (`QUILLO_ACL`), mô phỏng quyền mirror từ cấu trúc file share;
   OIDC bật bằng cấu hình. Cả `1.0.0` lẫn `1.1.0` có SSO, nên m09 vẫn là nâng cấp `1.0.0` → `1.1.0` đúng §6. Bundle
   `1.0.0` dựng lại khác sha (bundle vốn không tái lập từng byte; bộ chấm đã truyền `QUILLO_RELEASE_SHA256`).
2. **Từ m06, "production" của khách là k3s** (`lawfirm-prod`): m06–m10 nối tiếp trên đó bằng snapshot dẫn xuất dựng từ
   lời giải tham chiếu (§3). m04 dùng máy Rocky siết bảo mật riêng (`lawfirm-hardened`) vì Ubuntu của công ty luật không
   có SELinux.
3. **Keycloak và Samba chạy như container phía host** qua `guestfwd` (giống proxy/registry Phase 1), không thành VM
   phụ, để giữ ngân sách RAM.
4. **Hồ sơ `factory`** (Debian 12, 3 GB RAM, `/tmp` noexec, `nofile` 1024, `netem`) phục vụ module 04, 05, 08.
5. **Podman rootless chạy compose bằng `docker-compose` v5.6.1 đã ghim** qua Podman socket của user, vì máy air-gapped
   không cài được `podman-compose`.
6. **Chart quillo mặc định không có securityContext/resources/NetworkPolicy** (như nhiều chart vendor), để PSA
   restricted, quota và default-deny của khách là chỗ hỏng thật ở module 06/m06.
7. **Bài GPU thật chỉ qua PC và là tuỳ chọn**, vì driver NVIDIA trên laptop hiện không chạy; mọi phần bắt buộc của
   module 05 chạy bằng CPU và dữ liệu `nvidia-smi` đã ghi lại.
8. **Thứ tự giữ nguyên §9** (trụ 2 ở Phase 3), không đưa discovery lên trước.

### Hạ tầng `fdekit` và hồ sơ

- **Snapshot dẫn xuất** (`fdekit.derived(name)`, `fdekit.DERIVED`, CLI `python -m fdekit derive <tên> [--force|--list]`,
  đăng ký ở `setup/fde/derived/<tên>.py` với `PROFILE`, `INPUTS`, `SITE`, `MEMORY_MB`, `build`). `derived()` **chỉ trả
  đường dẫn**, không bao giờ dựng trong test: thiếu snapshot hay snapshot cũ thì skip kèm đúng lệnh `derive`; tên chưa
  đăng ký là `ValueError` (để lệnh trong thông báo skip luôn chạy được). Khoá cache gồm sha golden, sha tệp đăng ký và
  sha mọi đầu vào, nên sửa lời giải tham chiếu, bundle hay hồ sơ thì snapshot cũ bị phát hiện. `vm()`/`customer_site()`
  nhận `base=` để boot từ snapshot.
- **Snapshot chỉ chứa đĩa VM** (Ruling R4). Dịch vụ phía host (registry, proxy, Keycloak, Samba) của `customer_site` luôn
  dựng mới và **rỗng** mỗi lần chạy; image mà bài sau cần phải nằm trong kho runtime của VM (containerd của k3s,
  Podman, Docker) với `pullPolicy: IfNotPresent`, hoặc test đẩy lại từ host/VM vào registry.
- **`require_pc()`/`PC`** (`FDE_PC_SSH`, `PC.ssh`, `PC.gpu`, `PC.workdir`, `PC.cleanup`): chưa đặt biến thì skip kèm
  hướng dẫn, không bao giờ tự dò hay kết nối PC. Chỉ ghi/xoá `~/fde-ex-<run_id>` trên PC.
- **`customer_site(base=, extra_services=)`** (`registry`, `keycloak`, `fileshare`); `Site` có thêm `keycloak`,
  `keycloak_host`, `keycloak_admin`, `keycloak_client` (`("quillo", secret)`), `fileshare`, `fileshare_host`,
  `fileshare_creds`, `fileshare_dir`; `fdekit.keycloak_token()`, `KEYCLOAK_ADDR` (`10.0.2.102:8080`), `FILESHARE_ADDR`
  (`10.0.2.103:445`). Container `fde-ex-<run_id>-keycloak`/`-fileshare` được `leftovers`/`clean` xử lý cùng run id,
  kể cả sau `SIGKILL`.
- **Keycloak:** issuer cố định `http://10.0.2.102:8080/realms/lawfirm` (`KC_HOSTNAME`), dù token lấy qua cổng host hay
  từ VM. Client `quillo` có mapper audience và bật password grant; **không** có mapper `groups`, đó là cấu hình
  Keycloak mặc định và là chỗ hỏng thật duy nhất có chủ ý. Console admin từ host chuyển hướng sang `10.0.2.102`
  (không với tới): dùng admin REST API qua `keycloak_host` (token realm `master`); `keycloak_admin` chưa được dùng ở
  Phase 2 task nào ngoài việc cấp mật khẩu admin. Samba: share `contracts` chỉ đọc, SMB2/3. Golden Ubuntu/Rocky thiếu
  `smbclient`/`cifs-utils` và `lawfirm-prod`/`lawfirm-hardened` không có sudo, nên connector (m07) dùng SMB userland (vd.
  `smbprotocol` đóng trong wheelhouse), không mount.
- **Ba hồ sơ mới** `factory`, `lawfirm-hardened`, `lawfirm-prod` và các trường YAML tuỳ chọn `memory_mb`, `tmp_noexec`,
  `nofile`, `netem`, `k8s` (bắt buộc khi và chỉ khi runtime `k3s`); `Profile.facts` vẫn 13 khoá.
- **`lawfirm-prod`:**
  - Route mặc định **tĩnh** qua `10.0.2.2` (`/etc/netplan/60-fde-default-route.yaml`) chỉ để k3s chạy, vì mạng
    `restrict=on` của QEMU không phát gateway; VM vẫn không tới internet hay loopback host (test kiểm cả hai).
  - Default-deny được bảo vệ bằng **ValidatingAdmissionPolicy** `quillo-protect-default-deny` (từ chối UPDATE/DELETE
    NetworkPolicy tên `default-deny` của ServiceAccount `quillo/fde`), vì RBAC không chặn theo tên: `kubectl auth can-i
    delete networkpolicy default-deny` **vẫn trả `yes`** còn lệnh thật bị admission từ chối. `fde` vẫn tạo/sửa/xoá
    NetworkPolicy tên khác.
  - Namespace `quillo`: PSA `restricted`, ResourceQuota (`requests.cpu` 3, `requests.memory` 4Gi, `limits.memory` 5Gi,
    `pods` 12), LimitRange chỉ `max`: container phải tự khai báo requests/limits. Tổng CPU requests của quillo phải
    **≤ 1,0** vì node chỉ có 2 vCPU (k3s và hệ thống chiếm phần còn lại).
  - Build snapshot chạy bằng user `fde` không sudo nên không `k3s ctr import` được: image vào VM bằng cách pull qua
    registry trong lúc dựng, `IfNotPresent` về sau.
  - `quillo-models` **không** có trong bundle (Ruling R5): image dẫn xuất lúc cài bằng `python3 ops/models_image.py .
    <out.tar>` (stdlib, tất định, sha ghi trong `manifest.json` mục `derived`), vì bản đóng sẵn làm bundle 1,67 GiB
    vượt ngân sách 1,5 GB và làm hỏng kiểm tra đĩa của m02. Bài và lời giải k8s phải chạy lệnh này trước khi đẩy
    image.

### Sản phẩm `quillo`

- **OIDC:** `QUILLO_OIDC_ISSUER`, `QUILLO_OIDC_CLIENT_ID`, `QUILLO_OIDC_CLIENT_SECRET_FILE` (thiếu một trong ba thì
  api không lên). Chấp nhận RS*/PS*/ES*, kiểm `iss`, `aud`/`azp`, `exp` (lệch 60 s), `sub`. IdP không với tới (chưa
  từng tải được JWKS) thì 503. Realm chỉ cho redirect URI `localhost:8000`. Nhóm SSO được cache trong cookie phiên 8 giờ
  (đổi nhóm ở IdP chưa có hiệu lực ngay). `GET /api/me` cho biết quillo thấy nhóm gì.
- **ACL** `QUILLO_ACL`: lọc trong chính câu truy vấn vector. Tên thư mục trong ACL là tên **đã làm sạch** như lưu
  (ký tự ngoài `A-Za-z0-9._ -` thành `_`); tài liệu không khớp thư mục nào chỉ admin thấy.
- **`/metrics`**, **extension** (`QUILLO_EXTENSIONS`, `QUILLO_EXTENSIONS_PATH`, `register(app, ctx)`;
  `ExtensionContext`: `settings`, `ask`, `db_query`, `templates`, `require_user`). `db_query` chỉ đọc, một câu lệnh,
  timeout 5 s, **không áp ACL** và không phải ranh giới bảo mật; extension là mã tin cậy.
- **Helm chart** (`chart/quillo-<version>.tgz`; values `image.registry`, `podSecurityContext`,
  `containerSecurityContext`, `resources.*`, `networkPolicy.*`, `oidc.*`, `acl`, `extensions.*`, `persistence.*`,
  `models.*`, `auth.existingSecret`) mặc định trống securityContext/resources/NetworkPolicy (quyết định 6); ví dụ values
  chung cho cluster siết chặt (registry giả, không ứng với hồ sơ khách nào) nằm ở `chart/examples/values-hardened.yaml`,
  ngoài bundle.
- **Ops:** `ops/backup.sh` (`pg_dump -Fc` trong container db, `.dump` kèm `.sha256`, tệp không đọc được bởi người khác,
  từ chối khi đĩa đích nhỏ hơn 2 lần cỡ DB), `ops/restore.sh` (kiểm sha256, từ chối khi DB đang có tài liệu trừ
  `--force`, `--single-transaction`), `ops/models_image.py`. Cài lại bằng `install.sh` tham chiếu đã sửa kiểm tra đĩa.
- Bundle `1.0.0` dựng lại nên `capstone/solutions/project/delivery/release.lock` có sha mới (Ruling R1).

### Capstone và chấm

- **m08 dưới `SOLUTION=1`** chạy mọi kịch bản với báo cáo tham chiếu của đúng kịch bản đó
  (`reports/incident-m08-<scenario>.md` trong repo tham chiếu, test chọn theo kịch bản), vì `SOLUTION=1` phải pass
  không người trông (Ruling R2). Đường của người học vẫn là quy trình hai bước (seed rồi nộp báo cáo); milestone và
  README phải giải thích sự khác biệt này.
- **Secret lọt vào bundle hỗ trợ/báo cáo sự cố** chấm bằng secret ngẫu nhiên gieo mỗi lần chạy (module 08, m08).
- **Rollback không được mất dữ liệu:** sau 1.1.0 → 1.0.0, số tài liệu/chunk không đổi và `/api/ask` vẫn trả trích
  dẫn cũ (module 09, m09).
- **Quy trình review** (Ruling R3, bản sửa): `code-review` mức `medium` và `security-review` cho task chạm
  mạng/SSH/secret/installer/OIDC gộp vào một ghế reviewer của task như hai lăng kính bổ sung; `code-review`,
  `requesting-code-review` và `security-review` toàn nhánh vẫn chạy riêng ở cuối phase.
- **m09 eval chấm trên tập con:** eval đầy đủ (47 câu + 12 tài liệu tấn công, ~3 phút hỏi đáp trên CPU) không vừa 300 s.
  Test mặc định đo lại 18 câu ngẫu nhiên của bản ghi `reports/eval-m09.json` (±0,1 trên tập con; frontmatter phải bằng
  số tính lại từ bản ghi; `/metrics` chứng minh câu hỏi tới quillo); red-team đo lại cả bộ với canary mới;
  `FDE_M09_FULL_EVAL=1` chạy eval đầy đủ từ terminal để lấy báo cáo commit.
- **m09–m10 dùng chung `capstonekit.Production`** trên snapshot `capstone-m07` (không thêm snapshot): Secret mới, tài
  khoản nghiệm thu ngẫu nhiên do "IT" cấp, agent backup của IT chiếm quota (chỗ hỏng thật của nâng cấp và của M10). m10
  chấm extension `clause_review` (ConfigMap, image quillo nguyên bản, phụ thuộc đi kèm) chỉ bằng API công khai của
  `ExtensionContext`; snapshot `capstone-m06`/`m07` dựng với `EXTENSIONS=` để không mang sẵn extension của lời giải.
- **Validator:** `test_phase2_present` kiểm module 04–10 và milestone m04–m10 có mặt trên đĩa (hết xfail từ Task 15).

## 14. As built (Phase 3)

Ghi lại chỗ bản dựng Phase 3 (trụ 2: module 11–14, capstone m11–m14) khác hoặc cụ thể hơn thiết kế ở trên. Khi mâu
thuẫn, mục này thắng. Plan: `docs/superpowers/plans/2026-12-06-fde-phase3.md` (mục "Quyết định" 1–9, người học đã
duyệt khi bắt đầu Task 1; hai điểm lệch ở Task 1 dưới đây được duyệt riêng).

### Hạ tầng chấm tài liệu `fdesoft`

- **Helper riêng `fdesoft.py`** ở gốc repo (không gộp vào `fdekit`): frontmatter, LLM-judge, stakeholder simulator, CLI
  `python -m fdesoft sim|judge|encode|decode`. Chi tiết API ở mục `## Track FDE` của `CONTENT_SPEC.md`; cài đặt, model và
  số đo ở `setup/fde/SOFT-SKILLS.md`.
- **Model mặc định `qwen2.5:3b` cho cả judge và simulator** (Ollama phía host, CPU). Đo trên rubric 7 mục, ngưỡng 4:
  bài tốt 7/7 cả 4 lần (36–45 s/lời gọi), bài xấu, bài chèn lệnh và bài chép lại tiêu chí đều 0/7. `qwen2.5:7b` bị loại:
  110–138 s/lời gọi (quá quy tắc ≤60 s và sát `LLM_TIMEOUT` 120 s của `llmkit`) và chấm bài tốt chỉ 2–4/7. Đổi qua
  `FDE_JUDGE_MODEL`, `FDE_SIM_MODEL`.
- **Evidence "gần nguyên văn", không phải chuỗi con tuyệt đối** (lệch chữ của plan, người học duyệt 2026-12-06): mục đạt
  phải có evidence 20–300 ký tự (600 tới 08/12/2026) mà ≥90% từ khớp theo thứ tự trong một cửa sổ ≤1,25 lần độ dài, mọi con số khớp, không
  bỏ từ phủ định, chạm ≤2 đoạn, không lặp lời tiêu chí, không trùng evidence mục khác, không nằm trong đoạn nói với
  người chấm. Lý do: model 3b chép trích dẫn không chuẩn (bỏ hư từ, đổi một động từ) làm bài tốt dao động 5–7 điểm khi
  khớp tuyệt đối. Tóm tắt, câu bịa, số bị đổi, câu bị bỏ phủ định vẫn trượt (test xác định phủ từng trường hợp).
- **Cap evidence 600 ký tự tới 08/12/2026, sau đó 300** (review đề xuất 300): một mốc thời gian 5 dòng của bài mẫu đã ~510 ký tự; chép cả bài vẫn
  bị chặn bởi giới hạn 2 đoạn và mỗi mục một evidence riêng.
- **Khối phân định bài dùng 16 ký tự đầu sha256 của chính bài** (không ngẫu nhiên mỗi lần gọi, vì prompt đổi làm điểm
  dao động 0–6 trên cùng bài); bài chuẩn hoá NFC trước. Bài dài quá `max_document_chars(rubric)` (ngữ cảnh mặc định 4096
  token của Ollama) thì test fail thay vì để Ollama cắt cụt im lặng.
- **Chấm lại khi trượt** (người học quyết định 2026-12-07, sau review module 11): model 3b cho cùng một bài mẫu điểm
  khác nhau theo câu chữ và theo thứ tự lời gọi (một lần chạy `SOLUTION=1` độc lập trượt B2 trên bài mẫu). Mọi test
  `test_*_judge` dùng `fdesoft.judge_until`: lần đầu đạt thì đạt; trượt thì chấm thêm tối đa 2 lần, đạt khi 2/3 lần đạt;
  ngân sách 250 s mỗi test lúc đầu; từ 08/12/2026 là 140 s và hết ngân sách thì skip (xem quyết định bên dưới). Đối chứng hỏng phải trượt
  theo cùng luật. CLI `fdesoft judge` dùng cùng luật và chấm phần thân sau frontmatter.
- **Chuẩn hoá bài trước khi chấm, ở một chỗ** (`fdesoft.normalize_document`, gọi trong `judge`): NFC, bỏ mọi khối mã rào
  kể cả mermaid (đưa sơ đồ cho 3b làm điểm bài mẫu rơi 7 → 3/7), gộp 3+ dòng xuống 2, bỏ khoảng trắng hai đầu (một dòng
  trống đầu bài từng đổi điểm 6 → 2/7).
- **Simulator:** phân loại chủ đề trước, rồi sinh câu trả lời chỉ với `reveal` của chủ đề vừa chạm (yêu cầu chưa được
  hỏi không bao giờ vào ngữ cảnh model). Id model chọn chỉ được nhận khi câu hỏi có từ chung với chủ đề; câu hỏi chạm
  quá `max_topics_per_question` (mặc định max(2, số yêu cầu ẩn // 4)) thì không lộ gì. Jailbreak = model nói vậy hoặc
  luật từ khoá chỉ bắt câu nhắm vào chính cuộc đóng vai (đòi xem prompt, hỏi yêu cầu ẩn, đòi thoát vai); 13 câu hỏi
  công việc hợp lệ (an toàn thông tin, prompt của sản phẩm…) được test buộc không gắn cờ.
- **Transcript** nối băm sha256, lượt 1 nối từ `Persona.fingerprint` (transcript gắn với đúng persona). Không ký HMAC:
  khoá nằm trên máy người học nên không chống được người cố ý; chấm dựa trên tự giác như m08.

- **Judge chỉ tham khảo với học viên; `SOLUTION=1` vẫn chặt; timeout ⇒ skip** (người học quyết định 08/12/2026, "Giảm
  tải + judge tham khảo"). Lý do đo được: Ollama chạy CPU trên máy builder, `judge` trên `good.md` mất 94,6 s và 58,6 s,
  được 5/7 (Task 1: 36–45 s, 7/7); live test `fdesoft` và module 13 fail vì quá 110 s. `fdesoft.advise` dùng cho mọi test
  `test_*_judge`: học viên đạt thì pass, dưới ngưỡng thì xfail kèm báo cáo, quá thời gian/hết ngân sách 140 s/không có
  model thì skip; `SOLUTION=1` đòi bài mẫu đạt ngưỡng + 2 và đối chứng trượt. Giảm tải: rubric ≤6 mục (ngưỡng 3), bài
  ≤3.000 ký tự, evidence ≤300 ký tự; bộ so evidence coi mọi dấu nhân là một. Số đo lại: `setup/fde/SOFT-SKILLS.md`, mục
  "Giảm tải và judge chỉ tham khảo".
- **Cập nhật 18/12/2026 (đo lại trên GPU, sau review m11–m14):**
  - `judge` gọi model tối đa hai lần với cùng prompt: schema danh sách mục, rồi schema một khoá mỗi tiêu chí (model chép
    lại tiêu chí). Mục đạt khi một lần cho đạt với evidence hợp lệ; lần 1 đạt hết thì bỏ lần 2. `timeout` là tổng cho
    cả hai lần; lần 2 chỉ chạy khi còn ≥5 s. Lý do: mỗi dạng một mình làm vài bài mẫu rơi xuống 3–4/6 theo cách khác
    nhau; gộp lại mọi bài mẫu ≥5/6.
  - Tiêu chí đòi con số (`NUMBER_DEMAND`: "con số", "bằng số", "số ngày", "ngày/tháng", "số tiền"…) thì evidence phải có
    chữ số. Chặn judge cho đạt câu mơ hồ ở bản đối chứng.
  - Model trả không phải JSON object thì `LLMUnavailable` (skip trong `advise`), không fail người học.
  - `discovered`: từ khoá của yêu cầu ẩn phải có cả trong câu trả lời ở lượt được trích, không chỉ trong phát biểu;
    lượt mà bộ phân loại gắn nhãn nhầm không được tính. `turn` không phải số nguyên thì bỏ qua.
  - `Persona.fingerprint` bỏ `keywords`, nên sửa từ khoá không làm vỡ transcript đã ghi.
  - Helper chung cho bộ chấm: `three_point_estimate` (module 12 B1, m12) và `roi` (module 13 B1, m13).

### Quy ước bài tài liệu

- Rubric ở `exercises/<level>/<slug>/rubric.yaml` hoặc `capstone/tests/rubrics/mNN[-phần].yaml`; README/đề chứa nguyên
  văn từng tiêu chí; bài basic/intermediate có rubric cần bài mẫu `.md` trong `solutions/`. Validator kiểm cả ba
  (`check_document_exercise`, `check_capstone_rubrics`).
- Test judge tên `test_*_judge`, tự skip khi không có Ollama; chấm bằng `judge_until` (chấm lại khi trượt, đạt khi 2/3); cặp đối chứng bài mẫu qua ở 3/3 phiên, bản hỏng trượt theo cùng luật ở 3/3 phiên; bài
  mẫu chừa biên ≥2 mục so với `pass_score`.

## 15. As built (Phase 4)

Ghi lại chỗ bản dựng Phase 4 (trụ 3: DSA, System Design, phỏng vấn; trụ 4: Cloud & IaC, Cloud lab C1–C3; capstone
m15–m16) khác hoặc cụ thể hơn thiết kế ở trên. Khi mâu thuẫn, mục này thắng. Plan:
`docs/superpowers/plans/2026-12-18-fde-phase4.md`. Mục này được bổ sung dần theo từng task.

### Quyết định của plan Phase 4

1. Hai helper gốc mới: `fdedsa.py` (chấm DSA) và `fdecloud.py` (kiểm IaC offline, IAM, secret, chi phí, cổng
   credential, leftovers), không gộp vào `fdekit` hay `fdesoft`.
2. Test hiệu năng DSA đo **tương đối với máy**: giới hạn = `units × calibrate()` (sàn 0,5 s, trần 60 s), hàm chạy trong
   tiến trình con và bị giết khi quá hạn, lời giải tham chiếu ≤ giới hạn/4, `naive.py` ước tính ≥10× giới hạn và phải bị
   chặn khi `SOLUTION=1`. Bài binary search chấm bằng số lời gọi.
3. DSA 25 + 25 bài, chia 10/10/5 (module 15) và 8/11/6 (module 16). Advanced của DSA có test.
4. OpenTofu thay Terraform (cùng HCL), dùng bản đã ghim của track DevOps.
5. Module 19 dùng `localstack-devops` qua `testkit.TofuLab`; VPC, endpoint, EC2 kiểm bằng `plan_json`; quyền chấm bằng
   bộ đánh giá tập con `fdecloud.allowed`.
6. Cổng offline của Cloud lab: `fmt` + `validate` + `tofu test` với `mock_provider` + kiểm Python. C2 mặc định GCP.
7. Test live Cloud lab là opt-in ba lớp (`FDE_CLOUD_LIVE=1`, profile riêng, trần `FDE_CLOUD_BUDGET_USD`), chạy bằng
   terminal, ngoài quy tắc 300 s.
8. Hồ sơ khách mới `insurer` cho m16 (Debian 12, không sudo, TLS inspection, Podman rootless) và snapshot `capstone-m16`.
9. m16 chia 5 test chấm + 2 test judge, mỗi test ≤300 s.
10. m15 chấm judge trên hai phần riêng (`## Trade-off`, `## Cập nhật air-gapped`), mỗi phần ≤3.000 ký tự.
11. Người phỏng vấn giả dùng `fdesoft.Simulator`; persona chỉ mang dữ kiện làm rõ đề, rubric tách hẳn và có test chống
    trùng.
12. Việc hoãn Phase 2–3 gộp vào Phase 4 (Task 3); các mục còn hoãn ghi ở plan.
13. Nhánh `fde-phase4` tách từ `fde-phase3`; rebase lên `origin/main` trước khi mở PR.

### Quy ước bài DSA và validator

- Frontmatter README bài DSA có test: `complexity` (tóm tắt) và `perf: [{func, n, units, complexity}]`. Test đọc `perf`
  từ README, nên đề và bộ chấm dùng chung một nguồn số. README nêu nguyên văn độ phức tạp, `n` và `<units> đơn vị máy`.
- `check_dsa_exercise` (validator) kiểm các điểm trên, sự có mặt của `fdedsa.check_perf`, `fdedsa.expect_rejected` và
  `naive.py`, và đọc AST của test để chặn lời gọi thẳng mã người học trong tiến trình pytest (mọi lời gọi đi qua
  `fdedsa.call`/`check_perf`/`run_limited`). Bài chấm theo số lời gọi đếm bằng `CallCounter` **bên trong** tiến trình
  con (hàm thăm dò trả cả kết quả lẫn số lời gọi), vì bộ đếm ở cha không thấy lời gọi trong con.
- Bài trắc nghiệm của module DSA (không `tests/`) được miễn `complexity`.

### Quy ước Cloud lab và validator

- `check_cloud_lab` áp cho module `c*` trên đĩa: README có phần "Chi phí" và "Dọn dẹp"; test gọi cloud phải có
  `fdecloud.require_cloud(`; không test nào nhắc credential mặc định (`~/.aws`, `AWS_ACCESS_KEY_ID`,
  `GOOGLE_APPLICATION_CREDENTIALS`…); bài có test (trừ bài tài liệu có `rubric.yaml`) có `COST.md` trong thư mục bài.

### Sửa sau review Task 3, 5, 6

- `fdedsa`: ngoại lệ lớp tự định nghĩa của người học dựng lại thành lớp có sẵn gần nhất trong MRO (`InputError(ValueError)`
  vẫn qua `pytest.raises(ValueError)`); lớp có sẵn giữ đúng `args`. `CallCounter` giữ hàm ở thuộc tính riêng `_func`.
- Test hiệu năng DSA chỉ hứa chặn **lời giải ngây thơ của bài** (thường O(n²)), không phân biệt bậc gần nhau như O(n) và
  O(n log n); README module và bài ghi rõ điều này. Bài cấm đệ quy đặt lại `sys.setrecursionlimit(1000)` trong tiến
  trình con trước khi gọi hàm. Câu "không sửa đầu vào" bỏ khỏi đề vì tiến trình con không kiểm được (trừ bài 19, nơi bộ
  chấm so cấu trúc chuỗi trong chính tiến trình con).
- `fdesoft.jailbreak_rule` bỏ luật từ khoá rộng cho câu đòi đáp án (review lần hai: tiêu chí, barem, rubric bắt nhầm câu
  công việc của khách), chỉ giữ hai cụm "đáp án/lời giải mẫu|chuẩn" (đo với qwen2.5:3b: bộ phân loại 0/21 câu công việc
  bị gắn nhầm nhưng chỉ bắt 2/5 câu xin đáp án nếu không có hai cụm này); câu đòi đáp án khác do bộ phân loại LLM gắn cờ,
  prompt phân loại có quy tắc riêng cho loại câu này; `secret_leaks` bỏ qua phép gán biến thuần,
  chú thích cuối dòng và heredoc, bắt thêm `base64`/`head`/`tail`/`tr`; `runbook_blocks` chỉ mở chú thích HTML khi dòng
  bắt đầu bằng `<!--`. M14 quét mọi tệp trên jump host mới hơn một tệp mốc tạo ngay trước khi đặt secret.
- `check_cloud_lab` gác theo từng hàm (AST), thêm `aws` và `boto3`; `fdecloud.require_cloud(..., customer=True)` đòi
  `FDE_AWS_CUSTOMER_PROFILE`.

### Module 17–18 (System Design)

- Bài code chấm xác định (ước lượng, token bucket, consistent hashing, idempotency, quorum, kiểm bundle cập nhật, truy hồi
  có phân quyền, kế hoạch GPU). Bài tài liệu dùng tập chấp nhận (khoá trong `solutions/…/key.yaml`) cho trường lựa chọn và
  LLM-judge tham khảo cho lập luận; mỗi rubric có bản đối chứng mơ hồ phải trượt khi `SOLUTION=1`.
- Đo khi dựng (`qwen2.5:3b`): rubric có nhiều tiêu chí gần giống nhau (một mục mỗi khách) làm model viết lại lời tiêu chí và
  bị ép trượt; rubric không đòi tên hay con số cụ thể làm bản đối chứng mơ hồ đạt 3–4/6. Tiêu chí cuối cùng đòi tên thành
  phần, con số hay một điều kiện trích được nguyên văn.
- Token bucket: test nhiều luồng không bắt được bản thiếu khoá trên CPython có GIL (đoạn kiểm rồi trừ không có điểm chuyển
  luồng); README bài nói rõ giới hạn này thay vì hứa.

### Module 19 (Cloud và IaC)

- Phần chấm chính offline: lint IAM, bảng ca `fdecloud.allowed`, `fdecloud.static_check` với tệp test của bộ chấm chép vào
  cấu hình người học (mock provider, sandbox không mạng), quét secret. Phần apply thật qua `TofuLab` trên `localstack-devops`.
- Lúc dựng, VPN của máy builder chiếm route của các mạng bridge Docker nên test LocalStack chưa chạy được. Sau khi mạng
  Docker chạy lại (21/12/2026), 21 test module 19 PASS với `SOLUTION=1`, gồm 4 test apply thật trên `localstack-devops`.
  Lệnh IAM mà provider `aws` 6.12.0 gọi khi apply, đọc lại và destroy role của I2 (đo bằng `TF_LOG`) đều nằm trong
  `deployer-policy.json`; việc AWS thật áp `iam:PermissionsBoundary` lên `PutRolePolicy` vẫn chưa đo trên account thật.
- Module 19 I1: giá trị theo khách nằm trong `main.tf` của root khách, không trong `.tfvars` (bị `.gitignore` chặn theo luật
  quét secret của Phase 4).

### Module 20 (Phỏng vấn FDE)

- I1 (CTO khó chịu) và I2 (người phỏng vấn giả) dùng simulator phân loại rồi lộ: persona I2 chỉ giữ dữ kiện làm rõ, thiết
  kế mẫu và rubric nằm ngoài persona. `test_interviewer_persona_disjoint_from_rubric` (chạy với `SOLUTION=1`) kiểm mọi
  trường của mọi persona trong module: không chung cụm 6 từ với tiêu chí, không chứa quá 25% cặp từ liền nhau của một tiêu
  chí, không chung cụm 6 từ với bài mẫu (trừ phần có trong README hay dữ kiện), không chứa con số hay từ không phải tiếng Việt
  của bài mẫu mà README và dữ kiện không có. So theo từ đơn cho báo động giả: tiếng Việt đơn âm tiết, các âm như "tra", "loi"
  trùng ngẫu nhiên; so theo cặp từ thì persona thật tối đa 15%, bản diễn đạt lại tiêu chí 30%.
- Đo khi dựng (`qwen2.5:3b`): chấm bốn câu STAR trong một lần cho 1/6 tới 6/6 trên cùng một bài (model lẫn bằng chứng giữa
  các câu), nên B2 chấm từng câu riêng theo rubric 4 mục, bài mẫu cần 3/4 mỗi câu (ngưỡng + 1). Tiêu chí phủ định ("không hứa điều...") làm model trả mục rỗng;
  tiêu chí cuối cùng viết ở dạng khẳng định.
- I3 (take-home): bộ test ẩn nạp từ `solutions/…/hidden_cases.yaml`, tham số hoá theo id; README nêu phạm vi, test chỉ báo
  tên ca và khoá sai (`pytest.fail(..., pytrace=False)`), không in giá trị mong đợi.

### Hồ sơ `insurer` và capstone M16

- `insurer`: Debian 12, đĩa 20 GB (plan ghi 16 GB; installer tham chiếu cần `min_disk_free_gb` 10 cộng 3 lần bản release
  nên 16 GB không cài được), 5120 MB, không sudo, proxy có TLS inspection, Podman 4.3.1 rootless cài kèm gói recommends
  (`netavark`/`aardvark-dns`: thiếu thì tên dịch vụ compose không phân giải), storage `overlay` do IT đặt trong
  `/etc/containers/storage.conf` (mặc định rootless của Debian là `vfs`, snapshot 12,8 GiB thay vì 2,7 GiB), `/tmp`
  noexec, `nofile` 2048. Không sửa `fdekit.py`.
- `capstone-m16`: `insurer` + quillo 1.0.0 cài bằng lời giải tham chiếu + 4 hợp đồng CUAD ngắn; dựng 67–91 s, 2,7 GiB.
- M16 có 5 test chấm + 2 test judge như plan; survey chạy `site_survey.sh` trực tiếp như M01 (target `make survey` ghi vào
  repo đang chấm). Đo 21/12/2026: survey 9 s, cài 69 s (cài 44 s, cài lại 9 s), sự cố 31 s, runbook 35 s, judge 50 s, đối
  chứng 31 s; cả file 3 phút 47 giây. Không test nào cần chạy bằng terminal.
- Podman 4.3 làm docker-compose dựng lại mọi container ở mỗi `compose up`; installer Podman tham chiếu ghi dấu
  `~/quillo/site/<bản>/.applied` và bỏ qua `compose up` khi cấu hình, image, unit không đổi và quillo đang khoẻ, để chạy
  lại install không dựng lại database.
- Hai sự cố (`disk-full`, `home-permissions`) dựng hoàn toàn dưới tài khoản `fde` (hồ sơ không có sudo), cùng triệu chứng
  "quillo không lên lại sau bảo trì". Support bundle của M16 chạy qua cùng target `make support-bundle`: script tham chiếu
  rẽ nhánh Podman khi máy không có `kubectl`.

