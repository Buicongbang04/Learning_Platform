# Prototype full-stack nhanh cho khách

Cài được, tích hợp được, chứng minh được không hỏng: khách bắt đầu dùng thật, và yêu cầu đổi hướng. "Cho tôi danh sách
mọi điều khoản chấm dứt", "trả lời bằng tiếng Việt nhưng trích nguyên văn tiếng Anh", "bệnh viện cũng muốn cái bảng đó".
FDE là người biến những câu này thành phần mềm chạy trên máy của khách trong vài ngày, không phải vài quý. Cái khó không
phải viết mã nhanh. Cái khó là viết nhanh **mà không** để lại một bản fork của sản phẩm, một lỗ hổng phân quyền, hay một
thứ chỉ chạy trên laptop của bạn; và biết lúc nào một prototype nên vứt đi, lúc nào nên thành tính năng của sản phẩm.

Sau module này bạn sẽ:

- Chọn đúng tầng để tuỳ biến (cấu hình, extension, điểm mở rộng của sản phẩm, fork) và giải thích được cái giá của mỗi
  tầng.
- Viết extension cho quillo: endpoint, màn hình htmx, prompt và truy hồi theo domain, mà vẫn giữ ACL của sản phẩm.
- Bật tắt tính năng theo khách bằng cấu hình kiểm chặt, lỗi cấu hình lộ ra lúc cài.
- Đưa một prototype lên máy của khách và để người dùng tự vận hành phần của họ.
- Dẫn một buổi demo bằng workflow của chính khách, thu yêu cầu cho vòng sau.
- Quyết định throwaway hay productize bằng chi phí, và gửi thay đổi chung về sản phẩm dưới dạng patch có test và bằng
  chứng.

## 0. Cài đặt

Bài basic dựng quillo thật trong tiến trình test (Postgres/pgvector qua `testkit.DockerLab`, LLM và IdP OIDC giả của bộ
test sản phẩm). Bài hiện trường dùng snapshot dẫn xuất mới `10-rapid-prototyping-lawfirm`: `lawfirm-staging` chạy quillo
1.0.0 bằng compose, đã nạp 6 hợp đồng CUAD. Bài patch cần `git`.

```bash
docker pull pgvector/pgvector:0.8.6-pg16@sha256:ccc6e83d6e35e931dc7c5def2022729d5a6c370318d099181995567ff1fb4d6b
uv run python data/download_dataset.py cuad
nice -n 15 uv run python -m fdekit prepare lawfirm-staging
nice -n 15 uv run python tracks/fde/product/release.py build --version 1.0.0 --out tracks/fde/product/dist
nice -n 15 uv run python -m fdekit derive 10-rapid-prototyping-lawfirm
```

| Thành phần | Bản | Ghi chú |
| --- | --- | --- |
| Snapshot `10-rapid-prototyping-lawfirm` | dựng một lần (vài phút, gồm nạp 6 hợp đồng bằng embed CPU trong VM), ~2,9 GiB trong `data/raw/fde-images/derived/` | Cần binary compose v5.6.1 trong `data/raw/fde-tools/` (mục 0 của module 03) và `CUAD_v1.json`; bundle, script, CUAD hay binary đổi thì test skip kèm lệnh `derive` |
| pgvector | 0.8.6-pg16, ghim digest | Cùng image với `release.IMAGES["db"]` của quillo |
| CUAD v1 | ~169 MB giải nén | CC BY 4.0, The Atticus Project |

Kiểm: `uv run python -m fdekit derive --list` báo `10-rapid-prototyping-lawfirm` là `có`. Gỡ: xoá
`10-rapid-prototyping-lawfirm-*.qcow2` trong `data/raw/fde-images/derived/`.

## 1. Tuỳ biến ở tầng nào

Mỗi yêu cầu của khách có thể đáp ứng ở bốn tầng, rẻ dần về lâu dài nhưng đắt dần lúc đầu:

| Tầng | Ví dụ với quillo | Ai duy trì | Sống qua nâng cấp? | Khi nào dùng |
| --- | --- | --- | --- | --- |
| Cấu hình có sẵn | `QUILLO_ACL`, `top_k`, model | Sản phẩm | Có | Luôn thử trước |
| Extension của khách | `lawext.clauses`, bảng rà soát | FDE / khách | Có, nếu chỉ dùng API extension công khai | Logic riêng của một khách hoặc một ngành |
| Điểm mở rộng / tính năng sản phẩm | `ctx.allowed_prefixes`, "rà soát theo luật" | Sản phẩm (CI của họ) | Có | Cơ chế mà nhiều khách cần |
| Fork mã sản phẩm | Sửa `rag.py` ở máy khách | FDE, mãi mãi | Không: mỗi bản phát hành là một lần merge | Gần như không bao giờ; nếu có, có ngày kết thúc |

```mermaid
flowchart TD
  R["Yêu cầu của khách"] --> C{"Cấu hình có sẵn<br/>đáp ứng được?"}
  C -- có --> CFG["Đổi cấu hình,<br/>ghi vào runbook của khách"]
  C -- không --> E{"API extension công khai<br/>đủ để làm?"}
  E -- có --> EXT["Extension của khách"]
  E -- không --> P{"Thiếu một điểm mở rộng<br/>mà khách khác cũng cần?"}
  P -- có --> PATCH["Patch + issue cho sản phẩm;<br/>tạm thời: cách làm vòng trong extension"]
  P -- không --> NO["Thương lượng lại yêu cầu<br/>hoặc fork có ngày kết thúc"]
  EXT --> M{"≥ 2 khách dùng<br/>cùng cơ chế?"}
  M -- có --> PATCH
```

Extension của quillo là mã **tin cậy** chạy trong tiến trình api (mục Extension của
[README sản phẩm](../../product/README.md)): nó thấy toàn bộ `settings`, kết nối database bằng user của quillo, và một
lỗi trong `register` làm api không lên. Vì vậy "nhanh" ở đây không có nghĩa là bỏ review: mỗi extension là mã bạn ký tên
chạy trên máy khách.

Fork rẻ trong tuần đầu và đắt từ bản phát hành thứ hai. Mỗi lần quillo ra bản mới, ai đó phải merge, test lại toàn bộ,
và gánh mọi lỗ hổng chưa vá ở bản cũ. Khách thì không biết họ đang chạy một sản phẩm khác với tài liệu.

## 2. Ôn nhanh: FastAPI, htmx và prompt template

Phần này chỉ nhắc đủ để làm bài; chi tiết ở [MLOps 07: FastAPI phục vụ model](../../../mlops/modules/07-model-serving/README.md)
và [AI Engineer 11: LLM API và prompting](../../../ai-engineer/modules/11-llm-apis-prompting/README.md).

- **Route và kiểm đầu vào.** Kiểu khai báo là hợp đồng: `type: Literal["a", "b"] = Query()` hay một model Pydantic với
  `Field(ge=1, le=8)` để FastAPI tự trả `422`, không chuỗi lạ nào tới SQL hay prompt. `Depends(ctx.require_user)` cho
  `401` thống nhất với cả sản phẩm.
- **htmx.** Trang trả HTML; phần tử có `hx-get="/ext/…/rows" hx-target="#rows" hx-trigger="change"` tự gọi server và thay
  một mảnh HTML. Không build frontend, không npm trên máy khách: đúng thứ một prototype on-prem cần. Template Jinja của
  trang HTML phải autoescape.
- **Prompt template.** Prompt là văn bản thuần, không phải HTML: dựng bằng Jinja không autoescape, giữ nguyên `&`, `<`,
  dấu ngoặc kép của hợp đồng. Template do chuyên gia của khách viết nên nằm trong tệp riêng, có phiên bản, và có test so
  từng ký tự prompt gửi đi.

## 3. Extension không làm hỏng quyền, không chỉ chạy trên laptop

Ba lỗi làm prototype của FDE thành sự cố:

**Quyền.** `db_query` trả mọi dòng; nó không biết người gọi là ai. Endpoint nào liệt kê hay tìm trong tài liệu phải lọc
theo đúng quy tắc mà sản phẩm áp cho `/api/ask` và `/api/documents`, và lọc **trong** truy vấn (trước `ORDER BY …
LIMIT`), không phải sau khi lấy top-k. Test phải dùng ít nhất một người không phải admin: mọi demo "chạy được" bằng token
admin đều che lỗi này.

```mermaid
sequenceDiagram
  participant U as Luật sư (nhóm legal)
  participant X as Extension
  participant DB as Postgres
  U->>X: GET /api/clauses?type=termination
  X->>X: require_user → User(groups={legal})
  X->>X: thư mục được xem = legal/ (cùng quy tắc QUILLO_ACL)
  X->>DB: SELECT … WHERE khớp cụm từ AND filename bắt đầu bằng legal/
  DB-->>X: chỉ đoạn của legal/
  X-->>U: 200, danh sách đoạn
```

**Môi trường đích.** Extension chạy trong container của sản phẩm trên máy khách, không trong môi trường của bạn. Trước khi
mang đi, liệt kê điều nó giả định: bản Python, thư viện import được, uid và quyền tệp, thư mục mount chỉ đọc, biến môi
trường, mạng ra ngoài, giờ hệ thống. Một extension chạy trên laptop chỉ chứng minh nó chạy trên laptop.

**Vận hành bởi người khác.** Sau khi bạn về, IT khách sẽ tạo lại container bằng lệnh quen tay của họ, luật sư sẽ sửa tệp
cấu hình. Cấu hình phải bền (nằm ở chỗ lệnh mặc định đọc), dữ liệu của người dùng không bị lần triển khai sau ghi đè,
script triển khai chạy lại ra cùng trạng thái và tự lùi khi api không lên (module 02, 09).

## 4. Prompt và truy hồi theo domain

Khách chuyên môn (luật, y tế, tài chính) muốn câu trả lời theo quy ước nghề của họ: ngôn ngữ, cách trích dẫn, câu từ
chối cố định để lọc được, điều cấm nói. Ba nguyên tắc:

- **Không sửa prompt của sản phẩm.** Thêm endpoint riêng trong extension (`/api/legal/ask`), giữ `/api/ask` nguyên vẹn
  cho mọi người dùng khác và cho lần nâng cấp sau.
- **Giữ truy hồi và ACL của sản phẩm**, chỉ đổi phần sinh câu trả lời. Nếu phải chép lại truy hồi để đổi prompt, đó là
  dấu hiệu sản phẩm thiếu một điểm mở rộng (vd. `ctx.retrieve`), và là ứng viên cho một patch.
- **Đo trước khi đổi.** Mỗi lần luật sư sửa template, chạy lại bộ eval nhỏ trên tài liệu của họ (module 09). Một câu đổi
  trong prompt có thể làm tỉ lệ từ chối đúng giảm một nửa. Ghi phiên bản template cùng kết quả eval.

Truy hồi theo domain cũng có những nút rẻ trước khi nghĩ tới fine-tune: tiền tố truy vấn đúng với model embedding, kích
thước đoạn theo cấu trúc tài liệu (điều khoản thay vì 1000 ký tự), lọc theo metadata (loại hợp đồng, năm), từ điển đồng
nghĩa của ngành.

## 5. Feature flag theo khách

Một mã nguồn, nhiều khách, mỗi khách một tổ hợp tính năng. Flag theo khách ở on-prem khác flag của SaaS:

| | SaaS | On-prem |
| --- | --- | --- |
| Nơi lưu | Dịch vụ flag, database | Tệp cấu hình trong thư mục cài, backup cùng `.env` |
| Đổi lúc nào | Bất kỳ lúc nào, không deploy | Khi IT khách khởi động lại, trong cửa sổ thay đổi |
| Ai đổi | Đội sản phẩm | IT khách, đôi khi qua bạn |
| Lỗi cấu hình | Dashboard cảnh báo | Không ai thấy cho tới khi người dùng gọi điện |

Do đó: kiểm cấu hình **chặt** lúc khởi động (khoá lạ, tên tính năng gõ sai, kiểu sai ⇒ dừng, thông báo nêu đúng khoá);
tính năng tắt thì không gắn route (`404` cho mọi người); tính năng giới hạn nhóm thì người ngoài nhóm cũng nhận `404`,
không `403`; log một dòng lúc khởi động nói khách nào bật gì. Flag là nợ: mỗi tổ hợp là một cấu hình cần test, nên mỗi
flag cần một ngày gỡ (khi tính năng thành mặc định hoặc bị bỏ).

## 6. Demo-driven development

Prototype cho khách được viết **ngược từ buổi demo**: kịch bản trước, mã sau. Kịch bản nêu quyết định cần có, workflow
của khách sẽ được chạy, dữ liệu dùng, và những gì chưa làm. Mã chỉ làm đủ cho kịch bản đó chạy thật trên máy khách.

```mermaid
flowchart LR
  S["Kịch bản demo<br/>(quyết định cần có)"] --> B["Prototype đủ cho kịch bản"]
  B --> T["Triển khai lên staging của khách,<br/>người dùng thử vài ngày"]
  T --> D["Demo: khách thao tác<br/>workflow của chính họ"]
  D --> F["Thu yêu cầu, quyết định:<br/>giữ / sửa / bỏ / productize"]
  F --> S
```

Vài quy tắc rút từ hiện trường: demo trên máy và dữ liệu của khách (được phép), không trên laptop với dữ liệu đẹp; để
người dùng đã thử kể và cầm chuột; nói giới hạn trước khi bị hỏi; có bản quay dự phòng cho mọi bước; kết thúc bằng một
quyết định có người và ngày, không bằng "anh chị thấy thế nào".

## 7. Throwaway hay productize, và đưa thay đổi về sản phẩm

Mỗi prototype kết thúc ở một trong ba chỗ: **bỏ** (đã trả lời xong câu hỏi, hoặc không ai dùng), **giữ ở khách** (đúng
nhưng chỉ của khách đó, như luật rủi ro của nghề luật), hoặc **đưa vào sản phẩm** (cơ chế nhiều khách cần). Quyết định
bằng dữ liệu: mức sử dụng thật (đếm theo route trong log, khách đồng ý), số khách cần cùng cơ chế, chi phí duy trì lặp
lại (kiểm lại sau mỗi bản phát hành, vá thư viện, đồng bộ bản chép) so với chi phí một lần làm cho sản phẩm.

Khi thay đổi thuộc về sản phẩm, FDE không đợi đội sản phẩm tự phát hiện. FDE gửi:

- **Issue có bằng chứng**: vấn đề nhìn từ hiện trường, số khách và mức ảnh hưởng, cách làm tạm hiện tại, đề xuất, và điều
  đội sản phẩm cần quyết định. Không có tên khách hay dữ liệu khách nếu chưa được phép.
- **Patch** khi thay đổi đủ nhỏ: `git format-patch` trên cây mã sản phẩm, áp sạch bằng `git am`, thay đổi nhỏ nhất làm
  lộ ra thứ sản phẩm đã có, kèm test hỏng trước và đạt sau, cập nhật tài liệu, commit message giải thích **vì sao**. Không
  dọn dẹp tiện tay trong cùng patch.
- **Đường chuyển đổi**: khi tính năng sản phẩm phát hành, extension ở từng khách chuyển sang và bị gỡ. Một tính năng sản
  phẩm mà khách vẫn chạy extension cũ là tốn hai lần.

Những đội FDE nổi tiếng coi vòng phản hồi này là nửa giá trị của vai trò: FDE thấy trước đội sản phẩm thứ khách cần,
và mỗi tuỳ biến lặp lại ở khách thứ hai là một tính năng sản phẩm đang chờ được viết.

## 8. Tài liệu tham khảo

- Roadmap: [roadmap.sh: Forward Deployed Engineer](https://roadmap.sh/forward-deployed-engineer).
- Extension và web: [FastAPI: Dependencies](https://fastapi.tiangolo.com/tutorial/dependencies/),
  [FastAPI: Bigger Applications (APIRouter)](https://fastapi.tiangolo.com/tutorial/bigger-applications/),
  [htmx: documentation](https://htmx.org/docs/), [Jinja: Autoescaping](https://jinja.palletsprojects.com/en/stable/api/#autoescaping),
  [Python `tomllib`](https://docs.python.org/3/library/tomllib.html).
- Phân quyền trong truy vấn vector: [pgvector: Filtering và iterative index scans](https://github.com/pgvector/pgvector#filtering).
- Feature flag: [Martin Fowler / Pete Hodgson: Feature Toggles](https://martinfowler.com/articles/feature-toggles.html).
- Đưa thay đổi về upstream: [`git format-patch`](https://git-scm.com/docs/git-format-patch),
  [`git am`](https://git-scm.com/docs/git-am),
  [Linux kernel: Submitting patches](https://www.kernel.org/doc/html/latest/process/submitting-patches.html) (cách viết
  commit message giải thích vì sao), [Chris Beams: How to Write a Git Commit Message](https://cbea.ms/git-commit/).
- Demo và vai trò: [Palantir: A Day in the Life of a Forward Deployed Software Engineer](https://blog.palantir.com/a-day-in-the-life-of-a-palantir-forward-deployed-software-engineer-45ef2de257b1).
