# DSA I: nền tảng cho vòng phỏng vấn FDE

Vòng phỏng vấn Forward Deployed Engineer gần như luôn mở bằng một buổi coding 45–60 phút. Đề thường bọc trong ngữ cảnh
khách hàng (log, lịch bảo trì, danh sách máy, bundle cập nhật) nhưng phần lõi vẫn là cấu trúc dữ liệu và giải thuật cơ
bản. Người phỏng vấn chấm ba thứ: bạn có làm rõ đề trước khi viết không, lời giải có đúng độ phức tạp không, và bạn có tự
tìm ra ca biên không.

Ngoài phỏng vấn, các mẫu này xuất hiện thật ở hiện trường. Công cụ chẩn đoán chạy trên máy khách yếu, log dài vài GB và
cửa sổ bảo trì có hạn. Một vòng `x in list` trong script survey có thể biến 2 giây thành 2 giờ khi danh sách máy của khách
lớn gấp 100 lần bản demo.

Module này học được song song từ đầu track, không phụ thuộc module nào trước nó (xem README track). Mỗi bài là một hàm
Python có test đúng sai và test hiệu năng đo theo máy của bạn.

Sau module này bạn sẽ:

- Ước lượng và đo độ phức tạp của mã Python thật, biết chi phí ẩn của thao tác dựng sẵn (`list`, `deque`, `dict`, slice,
  `sorted`).
- Giải bài theo khung năm bước mà người phỏng vấn chờ đợi, nói to lời giải vét cạn trước khi tối ưu.
- Dùng đúng bảng băm, hai con trỏ, cửa sổ trượt, prefix sum, stack và monotonic stack, hàng đợi, linked list, binary
  search (kể cả trên đáp án) và các bài interval.
- Nhận ra mẫu giải từ tín hiệu của đề, kể cả khi đề nói về khách hàng chứ không nói về mảng.

## 1. Big-O và đo thực tế trong Python

Big-O mô tả chi phí tăng thế nào khi `n` tăng, bỏ qua hằng số. Ở hiện trường, hằng số quay lại: Python chậm hơn C khoảng
50–100 lần cho mỗi thao tác cơ bản. Một vòng lặp Python làm 10⁷ việc đơn giản mất cỡ 1 giây; thao tác dựng sẵn viết bằng
C (`sorted`, `sum`, `list.index`, `in` trên `list`) chạy nhanh hơn nhiều cho cùng số phần tử.

Quy tắc thô để chọn độ phức tạp từ cỡ dữ liệu, cho Python và giới hạn khoảng 1 giây:

| n | Chấp nhận được | Ví dụ |
| --- | --- | --- |
| ≤ 20 | O(2ⁿ), O(n!) | thử mọi tổ hợp |
| ≤ 2.000 | O(n²) | hai vòng lồng, 3Sum |
| ≤ 10⁶ | O(n log n), O(n) | sắp, quét, bảng băm |
| ≥ 10⁸ hoặc dữ liệu không nằm trong RAM | O(log n) | binary search, chỉ đọc vài ô |

Chi phí của thao tác dựng sẵn hay bị bỏ sót:

| Thao tác | Chi phí | Bẫy |
| --- | --- | --- |
| `x in list`, `list.index`, `list.count`, `list.remove` | O(n) | Đặt trong vòng lặp là O(n²) |
| `x in set`, `d[k]`, `d.get(k)` | O(1) trung bình | Khoá phải hashable; `list` không làm khoá được, `tuple` thì được |
| `list.append`, `list.pop()` | O(1) khấu hao | |
| `list.pop(0)`, `list.insert(0, x)` | O(n) | Hàng đợi bằng `list` là O(n²); dùng `collections.deque` |
| `deque.popleft`, `deque.appendleft` | O(1) | `deque[i]` ở giữa là O(n) |
| `xs[i:j]`, `s[i:]` | O(j − i) | Slice **chép**; slice trong vòng lặp là O(n²) |
| `sorted(xs)`, `xs.sort()` | O(n log n) | Timsort ổn định, gần O(n) khi dữ liệu đã gần sắp |
| `s1 + s2` trên chuỗi | O(len) | Nối dần trong vòng lặp có thể O(n²); dùng `"".join(parts)` |
| Đệ quy sâu | Giới hạn khoảng 1.000 tầng | `RecursionError` trên chuỗi hay cây sâu; chuyển sang vòng lặp |

Đo trước khi tin: `timeit` cho đoạn nhỏ, `time.perf_counter()` quanh lời gọi, và luôn đo ở **hai cỡ** `n` khác nhau.
Thời gian tăng 4 lần khi `n` gấp đôi là dấu hiệu O(n²).

### Bài trong module chấm hiệu năng thế nào

Mỗi bài có test hiệu năng dùng helper `fdedsa` của repo. Giới hạn thời gian không tính bằng giây cố định mà bằng **đơn vị
máy**:

- Đầu phiên test, `fdedsa.calibrate()` chạy một workload Python cố định (sắp 200.000 số, dựng `dict` 200.000 khoá, vòng lặp
  10⁶ lần) năm lần và lấy lần nhanh nhất. Đó là **1 đơn vị máy**: khoảng 0,06 s trên laptop 16 luồng, lâu hơn trên máy
  chậm hoặc đang bận.
- Bài ghi "xong trong 10 đơn vị máy" thì giới hạn là `10 × calibrate()`, sàn 0,5 s, trần 60 s.
- Hàm của bạn chạy trong **tiến trình con**; quá hạn thì tiến trình bị giết. Lời giải sai độ phức tạp không làm treo test.
- Test chạy tối đa 3 lần và lấy lần nhanh nhất; một lần quá hạn do máy bận chưa làm trượt.
- Với `SOLUTION=1`, bộ chấm còn chạy một lời giải ngây thơ (sai độ phức tạp) và đòi nó **phải** quá hạn. Lời giải tham
  chiếu chạy dưới một phần tư giới hạn; lời giải ngây thơ ước tính chậm hơn giới hạn ít nhất 10 lần.
- Test hiệu năng được dựng để chặn **lời giải ngây thơ của từng bài** (thường là O(n²)). Nó không phân biệt được hai bậc
  gần nhau như O(n) và O(n log n). Lời giải đúng bậc thường dư địa rộng, nhưng nếu hằng số nặng hơn lời giải tham chiếu
  nhiều lần (dựng chuỗi, list hay `set` mới ở mỗi bước) thì vẫn có thể trượt.

```mermaid
flowchart LR
    C[calibrate: workload cố định<br/>min của 5 lần] --> L[giới hạn = units × đơn vị máy<br/>sàn 0,5 s, trần 60 s]
    I[make_input n<br/>dựng ở tiến trình cha] --> F[fork tiến trình con<br/>chỉ đo lời gọi hàm]
    L --> F
    F -->|xong trước hạn| V[verify kết quả]
    F -->|quá hạn| K[SIGKILL cả nhóm tiến trình<br/>TooSlow]
    K --> R{Lần thứ hai quá hạn?}
    R -->|chưa| F
    R -->|rồi| X[Trượt: README yêu cầu O ...]
```

Test đúng sai cũng gọi hàm của bạn trong tiến trình con. Hệ quả thực tế: hàm không được dựa vào biến toàn cục hay cache
giữ lại giữa các lần gọi, vì mỗi lời gọi bắt đầu từ trạng thái của tiến trình pytest, không từ lời gọi trước.

## 2. Ôn nhanh: khung giải năm bước và các mẫu cơ bản

Track Data Scientist đã có khung vòng coding và năm mẫu giải (hash map, two pointers, sliding window, binary search, heap)
ở [DS 08: Coding cho Data Scientist](../../../data-science/modules/08-coding-for-ds/README.md), mục 1 và 2. Phần này chỉ
nhắc khung và chỉ ra chỗ vòng FDE khác.

Khung năm bước, nói to trong lúc làm:

1. **Làm rõ đề.** Đầu vào rỗng thì sao, có trùng không, có số âm không, thứ tự kết quả khi hoà, có được sửa đầu vào không.
2. **Ví dụ nhỏ.** Tự viết 2–3 ví dụ, gồm một ca biên, và chạy tay kết quả mong đợi.
3. **Vét cạn.** Nói lời giải đơn giản nhất và độ phức tạp của nó. Nhiều ứng viên bỏ bước này và mất điểm vì người phỏng vấn
   không biết bạn có hiểu đề không.
4. **Tối ưu.** Chỉ ra phần lặp lại tốn kém trong lời giải vét cạn và cấu trúc dữ liệu nào bỏ được nó.
5. **Kiểm.** Chạy tay ví dụ ở bước 2 trên mã vừa viết, rồi ca biên.

```mermaid
flowchart TD
    A[Đọc đề] --> B[Làm rõ: rỗng, trùng, âm,<br/>hoà, sửa đầu vào, cỡ n]
    B --> C[Ví dụ nhỏ + một ca biên]
    C --> D[Vét cạn và độ phức tạp]
    D --> E{Đủ nhanh cho cỡ n?}
    E -->|Có| G[Viết mã]
    E -->|Không| F[Tìm việc lặp lại<br/>chọn cấu trúc dữ liệu]
    F --> G
    G --> H[Chạy tay ví dụ và ca biên]
    H -->|Sai| F
```

Khác biệt của vòng FDE:

- **Đề bọc trong ngữ cảnh khách** và cố ý thiếu thông tin. "Gộp lịch bảo trì" không nói hai lịch chạm nhau có gộp không;
  câu hỏi đó chính là phép thử bước 1. Ở hiện trường, bạn sẽ hỏi IT của khách đúng câu ấy.
- **Dữ liệu bẩn được tính.** Tên máy có chữ hoa và dấu chấm cuối, chuỗi Unicode có hai cách mã hoá, log có dòng rỗng.
  Bài 04, 09 và 25 chấm đúng những điểm đó.
- **Ràng buộc tài nguyên của máy khách.** "Agent chỉ có vài chục KB RAM" (bài 19) hay "mỗi lần đọc là một lần đi qua cổng
  serial" (bài 16, 23) biến câu hỏi độ phức tạp thời gian thành câu hỏi bộ nhớ hay số lần truy cập.

## 3. Bảng băm, hai con trỏ và cửa sổ trượt trên dữ liệu thật

**Bảng băm và khoá chuẩn hoá.** Phần lớn bài "đã thấy chưa", "đếm bao nhiêu", "nhóm theo" là bảng băm. Chỗ khó thường
không phải bảng băm mà là **khoá**: hai bản ghi "là một" khi nào? Tên máy so sau khi bỏ khoảng trắng, dấu chấm cuối và hạ
chữ thường (bài 04). Tên tệp tiếng Việt phải chuẩn hoá Unicode NFC trước khi so, vì `é` có thể là một ký tự hay `e` cộng
dấu kết hợp tuỳ hệ điều hành đã ghi nó (bài 09). Viết hàm `key(x)` riêng, thử trên ví dụ bẩn trước khi viết phần còn lại.

**Two sum và biến thể.** Với mỗi phần tử, hỏi "phần bù đã xuất hiện chưa?" trong O(1). Luật chọn khi có nhiều đáp án
(cặp gặp đầu tiên) quyết định bạn ghi vị trí nào vào bảng: lần đầu (`setdefault`) hay lần cuối (gán đè). Sắp rồi hai con
trỏ cũng giải được nhưng mất chỉ số gốc; nó hợp với 3Sum (bài 15), nơi kết quả theo giá trị và cần khử trùng.

**Cửa sổ trượt cố định và thay đổi.**

- Cố định (trung bình trượt, bài 10): cộng phần tử vào, trừ phần tử ra. O(n), không phụ thuộc độ rộng cửa sổ.
- Thay đổi, "dài nhất thoả" (bài 11): mở rộng phải, khi vi phạm thì co trái. Nhảy thẳng cạnh trái tới vị trí cần thay vì
  co từng bước, nhưng **không bao giờ** kéo cạnh trái lùi lại.
- Thay đổi, "ngắn nhất phủ đủ" (bài 12): mở rộng tới khi đủ, rồi co hết mức trong khi vẫn đủ. Giữ bộ đếm `have` để kiểm
  "đủ chưa" trong O(1).

Mỗi con trỏ chỉ tiến, nên tổng số bước là O(n) dù có vòng `while` lồng trong `for`.

**Prefix sum.** Tổng đoạn `i..j` là hiệu hai prefix. Trả nhiều câu hỏi khoảng trong O(1) mỗi câu sau một lượt O(n) (bài 07).
Khi có số âm, cửa sổ trượt không dùng được vì tổng không còn đơn điệu khi mở rộng; kết hợp prefix sum với bảng băm đếm
"đã có bao nhiêu prefix bằng `total − k`" (bài 18). Nhớ prefix rỗng (tổng 0) trước phần tử đầu.

## 4. Stack, queue và linked list

**Stack** cho mọi thứ "mở rồi đóng theo thứ tự ngược": ngoặc trong cấu hình, thẻ HTML, lời gọi hàm lồng nhau. Bài 03 thêm
trạng thái "đang trong chuỗi" và ký tự thoát: bộ quét nhiều trạng thái là việc FDE làm thật khi tệp cấu hình của khách hỏng
mà parser chỉ báo "unexpected token ở dòng 1".

**Monotonic stack** trả lời "phần tử lớn hơn kế tiếp ở đâu" cho mọi vị trí trong O(n) (bài 17). Stack giữ các chỉ số chưa
có đáp án, giá trị không tăng từ đáy lên đỉnh. Phân tích **khấu hao**: mỗi chỉ số vào một lần và ra tối đa một lần, nên
tổng chi phí O(n) dù trông như hai vòng lồng. Người phỏng vấn hay hỏi đúng câu "sao đây không phải O(n²)?".

**Queue.** `list.pop(0)` là O(n); hàng đợi bằng `list` biến BFS hay xử lý job thành O(n²). Dùng `collections.deque`. Cửa sổ
trượt theo thời gian (rate limit, bài 21) là một `deque` mỗi khoá: bỏ phần quá hạn ở đầu, thêm ở cuối.

**Linked list** ít gặp trong mã Python hằng ngày nhưng là bài phỏng vấn quen thuộc vì nó kiểm tra bạn thao tác con trỏ có
cẩn thận không:

- Đảo tại chỗ (bài 08): ba biến `prev`, `cur`, `next`; nhớ `next` **trước** khi ghi đè. Không đệ quy với chuỗi dài.
- Phát hiện vòng và điểm vào (bài 19): Floyd với hai con trỏ nhanh, chậm, bộ nhớ O(1). Biết chứng minh vì sao đưa một con
  trỏ về đầu rồi đi cùng tốc độ thì gặp nhau ở điểm vào.
- LRU cache (bài 20): bảng băm trỏ vào node của danh sách liên kết đôi, hai node canh ở đầu và cuối. Mọi thao tác O(1).
  `OrderedDict` làm được cùng việc; hãy viết được cả hai.

## 5. Binary search: trên mảng, trên mảng xoay và trên đáp án

Binary search cần một **tính chất đơn điệu**: có một điểm cắt mà trước nó điều kiện sai, từ nó trở đi điều kiện đúng.
Mảng đã sắp chỉ là một trường hợp.

Một mẫu viết duy nhất tránh được hầu hết lỗi lệch một: khoảng nửa mở `[lo, hi)`, tìm vị trí đầu tiên điều kiện đúng.

```python
lo, hi = 0, n
while lo < hi:
    mid = (lo + hi) // 2
    if ok(mid):
        hi = mid
    else:
        lo = mid + 1
```

Kết thúc thì `lo == hi` là vị trí đầu tiên `ok` đúng, hoặc `n` nếu không có. Số lần gọi `ok` không quá ⌈log₂(n + 1)⌉.

Ba dạng trong module:

- **Tìm bản build hỏng đầu tiên** (bài 05): đúng mẫu trên, chấm bằng **số lời gọi** vì mỗi lần thử là một lần cài lại
  trên máy khách. Ở hiện trường, đây là `git bisect` trên các bản phát hành.
- **Mảng đã sắp bị xoay** (bài 16): tìm điểm xoay bằng điều kiện "`ring[i] ≤ ring[n − 1]`", rồi tìm trên đúng một đoạn.
  Hoặc mỗi bước xác định nửa nào đã sắp.
- **Binary search trên đáp án** (bài 22): không có mảng để tìm, nhưng có câu hỏi có/không đơn điệu theo đáp án ("hạn mức
  `q` có đủ chuyển hết trong D ngày không?"). Tìm `q` nhỏ nhất làm câu đó đúng; mỗi lần thử là một lượt tham lam O(n).
  Tín hiệu nhận ra: đề hỏi "tối thiểu bao nhiêu để…" hay "tối đa bao nhiêu mà vẫn…".

Bài 23 (trung vị của hai dãy đã sắp) mở rộng ý tưởng: mỗi bước loại một nửa số phần tử **ứng viên** thay vì một nửa mảng.

Khi dữ liệu nằm trên thiết bị chậm hay dữ liệu ảo (bài 16, 23 cho dãy 10⁸ phần tử không nằm trong RAM), mọi lối tắt như
`in`, `index`, `list(...)` đều là quét tuần tự trá hình.

## 6. Intervals: gộp, quét sự kiện, cắt theo kỳ

Lịch bảo trì, lịch onsite, khoảng thời gian một shard giữ log: FDE gặp interval hằng tuần. Ba việc hay gặp:

| Câu hỏi | Cách làm | Bài |
| --- | --- | --- |
| Hệ thống thực sự gián đoạn những khoảng nào? | Sắp theo điểm đầu, quét, gộp với khoảng cuối cùng | 13 |
| Cần ít nhất bao nhiêu người hay máy cùng lúc? | Sắp điểm đầu và điểm cuối riêng, quét như trộn hai dãy; hoặc min-heap điểm kết thúc | 14 |
| Kỳ kiểm toán còn trống chỗ nào? | Cắt mọi khoảng về kỳ, sắp, quét với "đã phủ tới đâu" | 24 |

Hai chi tiết quyết định đúng sai:

- **Nửa mở hay đóng.** `[start, end)` là quy ước an toàn cho thời gian: hai khoảng `[0, 30)` và `[30, 45)` chạm nhau mà
  không chồng nhau. Đề phải nói rõ hai khoảng chạm nhau thì gộp (hệ thống không kịp lên giữa hai cửa sổ) hay không (kỹ sư
  đi thẳng từ khách này sang khách kia). Hỏi nếu đề không nói.
- **Thứ tự sự kiện cùng thời điểm.** Khi quét sự kiện, kết thúc lúc `t` xử lý trước hay sau bắt đầu lúc `t` thay đổi đáp
  án đúng một đơn vị.

Trộn hai dãy đã sắp (bài 06) là nửa sau của merge sort và là cách ghép log của nhiều node. Giữ thứ tự ổn định khi cùng
thời điểm bằng điều kiện `<=` khi lấy từ nguồn ưu tiên.

## 7. Nhận ra mẫu từ đề hiện trường và lộ trình luyện

Đề hiện trường không nói "dùng monotonic stack". Tín hiệu nằm ở câu hỏi:

```mermaid
flowchart TD
    Q[Đề hỏi gì?] --> A{Đã thấy, đếm,<br/>nhóm theo?}
    A -->|có| H[Bảng băm<br/>cẩn thận với khoá]
    Q --> B{Đoạn liên tiếp<br/>dài nhất, ngắn nhất?}
    B -->|có, số không âm| W[Cửa sổ trượt]
    B -->|có số âm, tổng bằng k| P[Prefix sum + bảng băm]
    Q --> C{Phần tử lớn hơn<br/>kế tiếp, mở đóng lồng nhau?}
    C -->|có| S[Stack, monotonic stack]
    Q --> D{Dữ liệu đã sắp, đơn điệu,<br/>hay hỏi tối thiểu để đủ?}
    D -->|có| BS[Binary search<br/>trên mảng hoặc trên đáp án]
    Q --> E{Khoảng thời gian<br/>chồng, gộp, trống?}
    E -->|có| I[Sắp theo điểm đầu rồi quét]
    Q --> F{Vòng, bộ nhớ O1,<br/>đảo thứ tự?}
    F -->|có| L[Hai con trỏ trên linked list]
```

Lộ trình gợi ý trong module, mỗi tuần vài bài song song với trụ 1 của track:

1. Bài 01 (trắc nghiệm Big-O) trước, để quen đọc chi phí của mã.
2. Basic 02–10 theo thứ tự: mỗi bài một mẫu, đề ngắn. Hẹn giờ 25 phút một bài.
3. Intermediate 11–20: mẫu kết hợp và ca biên khó hơn. Hẹn giờ 35 phút.
4. Advanced 21–24: đề dài hơn, nhiều luật. Đọc kỹ luật trong README trước khi viết; đó là phần "làm rõ đề" đã được viết
   sẵn.
5. Bài 25 cuối cùng: mock 45 phút ba câu, làm như phỏng vấn thật.

Chạy test một bài:

```bash
uv run pytest tracks/fde/modules/15-dsa-core/exercises/basic/02-invoice-pair -q
```

Test hiệu năng trượt với thông báo "Quá … s ở n=… (máy này: 1 đơn vị = … s). README yêu cầu O(…)". Thường đó là dấu hiệu
sai bậc độ phức tạp, hoặc đúng bậc nhưng hằng số quá nặng; ít khi do máy chậm, vì giới hạn đã co giãn theo máy và cho dư
ít nhất 4 lần so với lời giải tham chiếu. Đo hàm
của bạn ở `n` và `2n` để thấy bậc thật trước khi tối ưu.

Module 16 (DSA II) tiếp tục với cây, heap, đồ thị, quy hoạch động và đề thực tế dài hơn.

## 8. Tài liệu tham khảo

- Lộ trình vai trò: [roadmap.sh: Forward Deployed Engineer](https://roadmap.sh/forward-deployed-engineer).
- Chi phí thao tác Python: [Python Wiki: TimeComplexity](https://wiki.python.org/moin/TimeComplexity);
  [Python docs: `collections.deque`](https://docs.python.org/3/library/collections.html#collections.deque);
  [Python docs: Sorting Techniques](https://docs.python.org/3/howto/sorting.html);
  [Python docs: `bisect`](https://docs.python.org/3/library/bisect.html);
  [Python docs: `timeit`](https://docs.python.org/3/library/timeit.html);
  [Python docs: `tracemalloc`](https://docs.python.org/3/library/tracemalloc.html);
  [Python docs: `unicodedata.normalize`](https://docs.python.org/3/library/unicodedata.html#unicodedata.normalize).
- Giải thuật: Cormen, Leiserson, Rivest, Stein, *Introduction to Algorithms* (4th ed., MIT Press, 2022), chương 2–3
  (phân tích), 10 (stack, queue, linked list), 11 (bảng băm), 16 (phân tích khấu hao);
  [Wikipedia: Cycle detection (Floyd)](https://en.wikipedia.org/wiki/Cycle_detection);
  [Wikipedia: Binary search](https://en.wikipedia.org/wiki/Binary_search).
- Luyện phỏng vấn: [Tech Interview Handbook: Coding interview study plan](https://www.techinterviewhandbook.org/coding-interview-study-plan/);
  [NeetCode roadmap](https://neetcode.io/roadmap).
- Track khác: [DS 08: Coding cho Data Scientist](../../../data-science/modules/08-coding-for-ds/README.md) (khung vòng
  coding, năm mẫu giải).
- Repo này: `fdedsa.py` và mục `### Helper fdedsa` trong `CONTENT_SPEC.md` (cách đo đơn vị máy và số đo trên máy builder).
