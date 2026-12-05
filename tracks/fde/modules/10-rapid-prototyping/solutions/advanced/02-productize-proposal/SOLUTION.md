# Lời giải: đề xuất productize

## Hướng làm

1. Liệt kê từng mảnh tuỳ biến và tách **cơ chế** (đọc luật, quét đoạn, lọc quyền, gọi model) khỏi **nội dung** (luật
   rủi ro của nghề luật, prompt pháp chế). Cơ chế lặp lại ở nhiều khách là ứng viên sản phẩm; nội dung luôn ở khách.
2. Tính chi phí hiện trạng bằng giả định đếm được (nhịp phát hành, số khách, số lần vá), tách chi phí một lần và lặp lại.
3. Quyết định từng mảnh theo tiêu chí viết ra trước, rồi kiểm xem có mảnh nào "bỏ" không. Đề xuất không bỏ gì thường là
   đề xuất chưa nhìn kỹ dữ liệu sử dụng.
4. Viết phạm vi sản phẩm đủ cụ thể để đội sản phẩm ước lượng được, kèm phần **không** làm.

Bài mẫu dưới đây (~800 từ chưa tính bảng) đạt 20/20 theo rubric.

---

# Đề xuất: tuỳ biến nào đưa vào quillo, tuỳ biến nào giữ ở khách

Gửi: trưởng nhóm sản phẩm quillo. Từ: FDE phụ trách công ty luật và bệnh viện. Mục đích: chọn trong buổi họp sản phẩm
tới một trong ba hướng ở mục 3 cho từng thành phần, và xếp lịch cho phần đưa vào sản phẩm.

## 1. Kho hiện trạng

Mức sử dụng lấy từ log truy cập của api ở hai khách (đếm request theo route trong 90 ngày, khách đồng ý gửi số đếm, không
gửi nội dung).

| Thành phần | Khách dùng | Mức sử dụng (90 ngày) | Phần chung | Phần riêng của khách |
| --- | --- | --- | --- | --- |
| Bảng rà soát `riskreview` (htmx, đọc `rules.yaml`, PyYAML vendor) | Công ty luật | ~1.900 lượt mở bảng, 23 luật (luật sư tự thêm 16) | Quét đoạn theo cụm từ, bảng lọc theo luật, mức rủi ro, tệp luật khách tự sửa | Nội dung 23 luật |
| `hospext` (bản chép của `lawext` + bảng) | Bệnh viện | ~600 lượt mở bảng | Như trên, lệch 14 chỗ so với bản gốc | 11 luật vật tư |
| `lawext.clauses` (`/api/clauses`) | Công ty luật | 41 request, đều trong 2 tuần đầu | Như bảng rà soát nhưng cụm từ cứng trong mã | 5 loại điều khoản |
| `lawext.customer` (feature flag) và `export.csv` | Công ty luật | `export.csv`: 3 request | Bật/tắt theo nhóm | Cấu hình của khách |
| `legal_ask` (prompt pháp chế, chép truy hồi của quillo) | Công ty luật | ~2.400 câu hỏi (gấp đôi `/api/ask`) | Truy hồi có ACL, gọi model với prompt khác | Hai template của luật sư |
| Bộ đọc `QUILLO_ACL` tự viết trong 3 extension | Cả hai | (mã, không phải tính năng) | Toàn bộ | Không có |

## 2. Chi phí duy trì 12 tháng

Giả định: quillo phát hành 8 bản/năm; mỗi bản tôi kiểm extension ở cả hai khách; PyYAML có trung bình 2 bản vá/năm; mỗi
tháng có khoảng một sửa lỗi ở `lawext` phải chép sang `hospext`; mỗi quý một sự cố gốc ở extension.

| Việc | Lặp lại / một lần | Ngày công | Cách tính |
| --- | --- | --- | --- |
| Kiểm extension sau mỗi bản quillo | Lặp lại | 16 | 8 bản × 2 ngày (1 ngày mỗi khách) |
| Cập nhật PyYAML vendor, kiểm hash, triển khai lại | Lặp lại | 2 | 2 lần × 1 ngày |
| Chép sửa lỗi `lawext` sang `hospext` | Lặp lại | 6 | 12 lần × 0,5 ngày |
| Sự cố gốc ở extension | Lặp lại | 4 | 4 lần × 1 ngày |
| **Tổng hiện trạng, 2 khách** | | **28** | |
| Khách thứ ba chép thêm một bản | Lặp lại | +12 | 8 × 1 ngày kiểm + 4 ngày đồng bộ |

Bản chép tốn hơn extension vì chi phí của nó tăng theo **số bản × số thay đổi**: mỗi sửa lỗi phải làm lại ở từng bản,
và độ lệch (14 chỗ hôm nay) làm mỗi lần chép chậm hơn lần trước. Extension dùng chung một mã chỉ trả chi phí theo số lần
nâng cấp quillo. Thứ rẻ nhất là thứ đội sản phẩm đã test trong CI của họ ở mỗi bản phát hành.

## 3. Đề xuất cho từng thành phần

Tiêu chí: (a) ≥ 2 khách cần cùng cơ chế ⇒ cơ chế vào sản phẩm; (b) nội dung của một nghề ⇒ ở khách; (c) liên quan quyền
truy cập ⇒ vào sản phẩm dù chỉ một khách cần, vì lỗi ở đó là sự cố bảo mật; (d) dùng ít hơn 1 lần/tuần sau tháng đầu và
có cách thay ⇒ bỏ; (e) bản chép của một thành phần khác ⇒ bỏ khi bản gốc (hoặc tính năng thay nó) phục vụ được cả hai
khách.

| Thành phần | Quyết định | Lý do (theo tiêu chí) |
| --- | --- | --- |
| Bộ đọc ACL tự viết | **Vào sản phẩm** (điểm mở rộng `ctx.allowed_prefixes`, patch đã gửi) | (c) |
| Cơ chế bảng rà soát | **Vào sản phẩm** (tính năng "rà soát theo luật") | (a): hai khách, khách thứ ba đang hỏi |
| Nội dung luật (23 luật pháp chế, 11 luật vật tư) | **Giữ ở khách** (tệp luật) | (b) |
| `hospext` | **Bỏ** sau khi bệnh viện chuyển sang tính năng sản phẩm | (e): bản chép, chi phí tăng theo mỗi lần sửa |
| `lawext.clauses` | **Bỏ**; 5 loại điều khoản chuyển thành 5 luật trong tệp luật | (d), bảng rà soát đã thay nó |
| `export.csv` và flag `lawext.customer` | **Bỏ** `export.csv` (3 request, `/api/documents` thay được); flag không còn gì để bật nên bỏ theo | (d) |
| Truy hồi chép lại trong `legal_ask` | **Vào sản phẩm** (điểm mở rộng `ctx.retrieve`) | (c) và (a): mọi prompt theo domain cần nó |
| Hai template pháp chế | **Giữ ở khách** (`legal_ask` mỏng đi, chỉ còn prompt) | (b) |

## 4. Phạm vi phần đưa vào sản phẩm

**Rà soát theo luật.** `QUILLO_REVIEW_RULES=<đường dẫn tệp TOML>`; không đặt thì tính năng tắt và không có route. Tệp có
`version = 1` và các luật `[[rules]]` gồm `id`, `label`, `severity` (`high`/`medium`/`low`), `phrases`; sai định dạng ⇒
api không lên, log nêu khoá sai. Route `/review/` (trang htmx) và `/api/review?rule=<id>` (JSON), mỗi dòng là (luật,
đoạn) mà văn bản đoạn chứa một cụm từ, không phân biệt hoa thường, **đã lọc theo ACL** của người xem.
`QUILLO_REVIEW_GROUPS` giới hạn nhóm được dùng. Luật đọc lúc khởi động.

TOML thay YAML vì Python có sẵn `tomllib`: sản phẩm không thêm phụ thuộc, khách hết phải vendor PyYAML.

Không làm trong bản này: biểu thức chính quy, phân loại bằng model, sửa luật trên giao diện, quyền theo từng luật, cảnh
báo khi có tài liệu mới khớp luật. Các mục này ghi vào backlog kèm khách đã hỏi.

**`ctx.retrieve(question, top_k, user)`** trả các đoạn như `/api/ask` dùng (đã áp ACL); **`ctx.allowed_prefixes(user)`**
như patch đã gửi. Cả hai chỉ thêm, không đổi hành vi hiện có.

**Chuyển đổi.** Script `ops/convert_rules.py` đổi `rules.yaml` của khách sang TOML, giữ nguyên `id` để luật sư nhận ra
luật của mình. Ở mỗi khách: cài bản quillo mới với tính năng **tắt**, chạy song song bảng cũ và mới một tuần trên staging,
so hai bảng bằng script (cùng tập (luật, đoạn) trên dữ liệu thật), rồi bật tính năng mới và gỡ extension trong một cửa sổ
bảo trì có rollback (module 09).

## 5. Kế hoạch và người

| Bước | Người | Thời lượng | Điểm quyết định |
| --- | --- | --- | --- |
| Issue và đặc tả (tệp này + patch ACL + ví dụ tệp luật thật đã ẩn danh) | FDE | 2 ngày | Đội sản phẩm nhận vào sprint |
| Làm tính năng, `ctx.retrieve`, script chuyển đổi, test | Đội sản phẩm (FDE review) | ~10 ngày | Bản phát hành có tính năng |
| Chuyển công ty luật: staging rồi production | FDE + IT khách | 2 ngày + 1 tuần chạy song song | Hai bảng khớp ⇒ gỡ extension |
| Chuyển bệnh viện, gỡ `hospext` | FDE + IT bệnh viện | 2 ngày + 1 tuần chạy song song | Như trên |
| Khách thứ ba chỉ cần tệp luật | FDE + khách | ≤ 1 ngày | |

Chi phí một lần: ~10 ngày sản phẩm + ~6 ngày FDE. Sau đó, lặp lại ước ~6 ngày/năm (kiểm `legal_ask` mỏng ở mỗi bản, hỗ
trợ tệp luật), so với 28 ngày hôm nay và 40 ngày nếu có khách thứ ba.

Kiểm sau 3 tháng: kiểm extension mỗi bản phát hành ≤ 0,5 ngày; không còn `hospext`; khách thứ ba lên bằng tệp luật;
không có sự cố quyền truy cập từ extension; mức dùng bảng ở công ty luật không giảm. Sai ở mục nào thì họp lại với số
liệu đó.

## 6. Rủi ro và phương án thay thế

Rủi ro: đội sản phẩm không có chỗ trong hai sprint tới (khi đó giữ hiện trạng nhưng gộp `hospext` về `lawext` có flag,
cắt ~6 ngày/năm); tính năng quá hẹp (chỉ cụm từ), khách cần hơn (giảm bằng `version` trong tệp luật để mở rộng sau mà
không vỡ tệp cũ); luật sư không quen TOML (cấu trúc giữ nguyên, script đổi tự động, hướng dẫn một trang).

Phương án đã cân nhắc: (1) thư viện extension dùng chung giữa các khách, ngoài sản phẩm: bớt bản chép nhưng vẫn phải
kiểm lại ở mỗi bản quillo, và quyền truy cập vẫn nằm ngoài CI của sản phẩm; (2) đưa cả luật pháp chế vào sản phẩm:
sai tiêu chí (b), mọi khách khác mang theo luật không dùng; (3) hệ thống plugin tổng quát có marketplace: chi phí lớn
hơn nhiều so với nhu cầu của ba khách.

---

## Vì sao bản này đủ điểm

| Tiêu chí | Ở đâu |
| --- | --- |
| Kho hiện trạng, tách chung/riêng, cách đo | Mục 1, số đếm từ log theo route |
| Chi phí có giả định, một lần và lặp lại, chi phí của fork | Mục 2 và câu cuối mục 5 |
| Quyết định nhất quán với tiêu chí, có "bỏ" và "giữ ở khách" | Mục 3: tiêu chí (a)–(e), ba thứ bỏ, hai thứ giữ |
| Phạm vi cụ thể, phần không làm, tương thích ngược, chuyển đổi | Mục 4 |
| Kế hoạch, người, kiểm sau 3 tháng | Mục 5 |
| Rủi ro, phương án thay thế | Mục 6 |

## Lỗi hay gặp

- Đếm chi phí làm mới mà quên chi phí duy trì; hoặc ngược lại, coi bản chép là "miễn phí vì đã viết rồi".
- Đưa "luật rủi ro pháp chế" vào lõi: sản phẩm mang nội dung một nghề, khách khác không dùng nhưng vẫn phải chạy.
- Đề xuất không có đường chuyển đổi: đội sản phẩm làm xong tính năng nhưng khách vẫn chạy extension cũ mãi.
- Không có tiêu chí kiểm sau: không ai biết quyết định đúng hay sai.
