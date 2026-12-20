# DSA II: cây, đồ thị, quy hoạch động và đề thực tế

Module 15 luyện các mẫu trên mảng, chuỗi và khoảng. Vòng phỏng vấn FDE thường có thêm một câu khó hơn: một cây (sơ đồ tổ
chức, cấu hình lồng), một đồ thị (mạng, phụ thuộc gói), hay một bài tối ưu cần quy hoạch động (ngân sách, lịch). Câu cuối
hay là một **đề thực tế dài**: parse log bẩn, gộp sự kiện lệch đồng hồ, xếp lịch có phụ thuộc. Phần thuật toán của đề dạng
này ngắn; phần khó là đọc luật cho đúng và chịu được dữ liệu hỏng.

Module này nối tiếp module 15, dùng cùng helper chấm `fdedsa` và cùng cách đo theo **đơn vị máy** (mục 1 của
[README module 15](../15-dsa-core/README.md)). Học song song với trụ 1 được, sau module 15.

Sau module này bạn sẽ:

- Duyệt cây và đồ thị bằng vòng lặp với stack hay hàng đợi tường minh, không phụ thuộc giới hạn đệ quy của Python.
- Dùng heap cho top-k, trộn k luồng, Dijkstra và mô phỏng sự kiện; union-find cho liên thông và cây khung nhỏ nhất; trie
  hay danh sách đã sắp cho truy vấn tiền tố.
- Nhận ra trạng thái của một bài quy hoạch động (1D, 2D, knapsack, trên đoạn), viết bản từ dưới lên và dựng lại lời giải.
- Viết backtracking có cắt nhánh, và chứng minh một thuật toán tham lam bằng lập luận đổi chỗ.
- Đọc một đề thực tế dài thành luật chính xác, chọn cấu trúc dữ liệu, xử lý dòng hỏng mà không làm sai phần còn lại.

## 1. Cây và đồ thị không đệ quy

Python dừng đệ quy ở khoảng 1.000 tầng. Dữ liệu của khách không biết điều đó: một chuỗi include cấu hình sâu 50.000 tầng,
một sơ đồ tổ chức đồng bộ sai thành một nhánh rất dài, một đường cáp ngoằn ngoèo trên sơ đồ rack. **Mọi bài trong module
này** chạy hàm của bạn trong tiến trình con với giới hạn đệ quy đặt lại về 1.000 tầng trước khi gọi, rồi khoá
`sys.setrecursionlimit` (gọi nó trong lúc chấm là lỗi); README bài nào cấm đệ quy thì đều có ca đủ sâu để đệ quy hỏng.

Ba khuôn duyệt cần viết thuộc lòng:

| Cần | Cấu trúc | Ghi chú |
| --- | --- | --- |
| Duyệt sâu (DFS), độ sâu, kiểm BST | `stack = [(node, trạng thái)]`, `pop()` cuối | Trạng thái đi kèm node: độ sâu, cận dưới và cận trên |
| Duyệt rộng (BFS), theo tầng, đường ngắn nhất không trọng số | `collections.deque` hoặc từng tầng là một list | `list.pop(0)` là O(n): hàng đợi n phần tử thành O(n²) |
| Thứ tự sau (post-order) để tính từ con lên cha | Thứ tự topo rồi duyệt **ngược** | Thay cho đệ quy "tính con trước": độ sâu cây con, `level` của việc |

Biểu diễn đồ thị: danh sách kề `adjacent[u] = [(v, w), …]` từ danh sách cạnh, một lần O(n + m). Đồ thị có tên (gói, người)
thì đánh chỉ số `index = {tên: i}` trước, làm việc trên số nguyên, đổi lại tên ở cuối.

```mermaid
flowchart LR
    E[Danh sách cạnh<br/>từ khách] --> A[Danh sách kề<br/>O n + m]
    A --> B{Câu hỏi}
    B -->|liên thông, số cụm| U[BFS/DFS lặp<br/>hoặc union-find]
    B -->|thứ tự phụ thuộc| T[Kahn + heap<br/>phát hiện vòng]
    B -->|đường ngắn nhất<br/>trọng số ≥ 0| D[Dijkstra + heap]
    B -->|nối tất cả, rẻ nhất| K[Kruskal + union-find]
    B -->|cấp trên chung| L[Binary lifting]
```

## 2. Heap: top-k, k luồng, sự kiện

`heapq` là min-heap trên list. Ba cách dùng lặp lại trong module:

- **Top-k** (bài 04, 11): giữ heap **kích thước k** các phần tử tốt nhất; phần tử mới tốt hơn đỉnh thì thay đỉnh. O(n log k)
  thay vì O(n log n). Khi k gần n, sắp toàn bộ cũng như nhau; khi k nhỏ và dữ liệu là luồng (không giữ hết được), heap thắng
  rõ. "Lớn thứ k" dùng **min**-heap, vì đỉnh là phần tử nhỏ nhất trong k phần tử lớn nhất.
- **Trộn k dãy đã sắp** (bài 12, 21): heap chứa phần tử đầu của mỗi dãy kèm chỉ số dãy; mỗi lần lấy ra thì đẩy phần tử kế
  của đúng dãy đó. O(N log k). Bộ `(khoá, chỉ số dãy, vị trí)` tự cho luật hoà ổn định.
- **Mô phỏng sự kiện** (bài 22): một heap việc sẵn sàng theo độ ưu tiên, một heap việc đang chạy theo thời điểm kết thúc.
  Thời gian "nhảy" tới sự kiện kế tiếp thay vì tăng từng phút.

`heapq` không có "giảm khoá". Dijkstra (bài 10) đẩy bản ghi mới mỗi lần tìm được khoảng cách tốt hơn và bỏ qua bản ghi cũ
khi lấy ra: O(m log m), với m ≤ n² thì log m ≤ 2 log n. Đó cũng là lý do Dijkstra cần trọng số **không âm**: một đỉnh đã lấy
ra là đã chốt.

## 3. Union-find, trie và cây tìm kiếm

**Union-find** trả lời "hai phần tử có cùng nhóm không" sau một chuỗi lệnh gộp. Hai kỹ thuật làm nó gần như O(1):

- nén đường đi (hay path halving: `parent[x] = parent[parent[x]]` khi đi lên);
- hợp theo kích thước (treo cây nhỏ vào cây lớn).

Thiếu cả hai, một chuỗi gộp xấu tạo cây dạng chuỗi và mỗi `find` thành O(n) (bài 07 dựng đúng chuỗi gộp như vậy). Kruskal
(bài 25) là union-find trên các cạnh đã sắp theo chi phí; ràng buộc "link bắt buộc" chỉ là gộp chúng trước.

**Trie** (bài 08) lưu chuỗi theo từng ký tự, truy vấn tiền tố tốn O(độ dài tiền tố). Bẫy thường gặp: tới được node của tiền
tố rồi **duyệt hết cây con** để lấy gợi ý; với tiền tố một ký tự, cây con là cả nghìn lệnh. Giữ sẵn `limit` kết quả ở mỗi
node, hoặc dùng danh sách đã sắp với `bisect` (mọi chuỗi cùng tiền tố nằm liền nhau).

**Cây tìm kiếm nhị phân** (bài 02): tính chất BST là ràng buộc **khoảng** do mọi tổ tiên đặt ra, không phải so với cha. Lỗi
kinh điển "chỉ kiểm con trái < cha < con phải" bỏ sót cháu vi phạm ông.

**LCA** (bài 13): binary lifting lưu tổ tiên thứ 2ʲ của mỗi node, trả lời mỗi câu hỏi O(log n) sau O(n log n) chuẩn bị. Đi
ngược lên gốc cho từng câu hỏi là O(độ sâu): ổn với cây thấp, hỏng với nhánh sâu.

## 4. Quy hoạch động: nhận ra trạng thái

Quy hoạch động (DP) áp dụng khi bài có **cấu trúc con tối ưu** (đáp án lớn dựng từ đáp án nhỏ) và **bài con chồng nhau**
(cùng một bài con được hỏi nhiều lần). Phần khó nhất luôn là chọn trạng thái. Câu hỏi giúp chọn: "quyết định **cuối cùng**
là gì, và sau khi bỏ nó đi thì còn lại bài nào?".

| Dạng | Trạng thái | Quyết định cuối | Bài |
| --- | --- | --- | --- |
| 1D trên độ dài | `ways[t]`: số cách cho `t` bản ghi | Batch cuối có kích thước `s` | 06 |
| 1D trên giá trị | `best[t]`: số node ít nhất đạt `t` | Node cuối có công suất `c` | 15 |
| 1D trên vị trí | `best[i]`: số token ít nhất cho `text[i:]` | Token đầu tiên của `text[i:]` | 14 |
| 2D hai dãy | `L[i][j]`, `D[i][j]` trên hai tiền tố/hậu tố | Hai phần tử cuối có khớp không | 16, 23 |
| Knapsack 0/1 | `best[i][b]`: i món đầu, ngân sách `b` | Món thứ `i` lấy hay không | 17 |
| Trên đoạn | `cost[i][j]` của đoạn `[i, j]` | Lần gộp cuối chia đoạn ở `k` | 24 |

Ba thói quen:

- **Viết từ dưới lên.** Đệ quy có nhớ (`functools.cache`) dễ viết nhưng độ sâu đệ quy bằng kích thước bài: với `n` hàng
  chục nghìn là `RecursionError`. Vòng lặp theo thứ tự "bài con trước bài lớn" không có giới hạn đó.
- **Dựng lại lời giải.** Phỏng vấn và hiện trường đều cần "chọn những gì", không chỉ "tối ưu bằng bao nhiêu". Giữ bảng (hay
  bảng đánh dấu lựa chọn) rồi đi ngược từ ô đích.
- **Luật hoà phải viết ra.** Nhiều lời giải cùng tối ưu: hoặc đề công bố luật chọn (bài 14), hoặc bộ chấm kiểm tính hợp lệ
  và tối ưu thay vì so với một đáp án (bài 16, 17, 23, 25).

```mermaid
flowchart TD
    Q[Đề hỏi tối ưu<br/>hay đếm số cách] --> S{Có tham lam<br/>chứng minh được?}
    S -->|có| G[Tham lam + lập luận đổi chỗ]
    S -->|không chắc| P[Tìm phản ví dụ nhỏ]
    P --> D[Chọn trạng thái:<br/>quyết định cuối cùng là gì?]
    D --> O{Bài con chồng nhau?}
    O -->|có| DP[DP từ dưới lên<br/>giữ bảng để dựng lại]
    O -->|không, cần liệt kê hết| BT[Backtracking + cắt nhánh]
```

## 5. Tham lam, backtracking và cách chứng minh

**Tham lam** đúng khi có lập luận, không phải khi "trông có vẻ đúng". Lập luận đổi chỗ (exchange argument) cho bài chọn nhiều
job không chồng nhau nhất (bài 19): lấy một lời giải tối ưu bất kỳ; job đầu tiên của nó kết thúc không sớm hơn job kết thúc
sớm nhất `j`; thay nó bằng `j` vẫn hợp lệ và không giảm số job; lặp lại trên phần còn lại. Luật "bắt đầu sớm nhất" hay "ngắn
nhất" có phản ví dụ ba job; tìm phản ví dụ nhỏ là cách nhanh nhất để loại một luật tham lam sai trong phỏng vấn. Bài 15
(số node ít nhất) và bài 24 (gộp tệp) là hai bài mà tham lam tự nhiên **sai**.

**Backtracking** (bài 18) là liệt kê có cắt nhánh: sắp đầu vào để cắt được sớm (phần tử kế đã quá phần còn thiếu thì mọi
phần tử sau cũng quá), và khử trùng ngay trong lúc sinh (ở cùng một tầng, bỏ giá trị vừa thử) thay vì gom vào `set` rồi lọc.
Độ phức tạp tính theo **số nút được thăm**, không theo 2ⁿ, và phụ thuộc mạnh vào dữ liệu: cùng code có thể nhanh với khung
giờ dài và chậm với khung giờ ngắn. Nói rõ điều này khi được hỏi độ phức tạp.

## 6. Đề thực tế kiểu FDE

Ba bài advanced 20–22 mô phỏng loại đề dài của vòng phỏng vấn cuối hay take-home:

- **Parse chịu lỗi** (bài 20): mỗi định dạng một hàm parse trả kết quả hoặc `None`; bắt đúng ngoại lệ cần bắt; đếm dòng
  hỏng thay vì dừng. Kiểm kiểu sau khi parse JSON (`true` là `int` trong Python). Biết chi phí parse: `fromisoformat`
  nhanh hơn `strptime` vài lần, và ở 10⁵ dòng thì đó là khác biệt thấy được.
- **Dữ liệu nhiều nguồn** (bài 21): hiệu chỉnh trước, trộn sau, khử trùng theo trạng thái nhỏ nhất cần nhớ (lần giữ gần nhất
  của mỗi id), không nhìn ngược cả cửa sổ.
- **Luật công bố** (bài 22): khi đề có luật xếp lịch, luật hoà, luật đường găng, bộ chấm so khớp từng con số. Viết luật thành
  câu điều kiện trước khi viết mã; mỗi luật một dòng trong code là dấu hiệu tốt.

Cách đọc một đề dài trong phỏng vấn: gạch chân mọi chỗ có "nếu", "khi", "hoà", "bằng"; tự đặt một ví dụ chạm từng chỗ; hỏi
lại người phỏng vấn mọi chỗ còn mơ hồ (ở hiện trường, đó là câu hỏi cho IT của khách).

## 7. Ôn nhanh: lộ trình và cách test chấm module này

Cách đo **đơn vị máy**, cách chạy trong tiến trình con và ý nghĩa của thông báo "Quá … s ở n=…" giống module 15 (mục 1 và 7
của [README module 15](../15-dsa-core/README.md)). Hai điểm riêng của module này:

- Mọi lời gọi hàm của bạn (cả test đúng sai) chạy với giới hạn đệ quy 1.000 tầng, và `sys.setrecursionlimit` bị khoá
  trong tiến trình con.
- Test hiệu năng của mỗi bài chặn **một hoặc vài lời giải sai bậc cụ thể** mà README bài nêu tên (vd. union-find không nén,
  trie duyệt hết cây con, hàng đợi `pop(0)`). Nó không phân biệt các bậc gần nhau (O(n log n) với O(n), heap với sắp toàn
  bộ ở cỡ đo); lời giải đúng bậc nhưng hằng số nặng hơn tham chiếu nhiều lần vẫn có thể trượt. Mỗi `SOLUTION.md` ghi số
  đo của lời giải tham chiếu và lời giải bị chặn.

Lộ trình gợi ý: basic 01–08 (mỗi bài một cấu trúc), intermediate 09–19 (đồ thị, heap, DP, tham lam), rồi advanced 20–25.
Hẹn giờ 30, 40 và 60 phút cho ba mức. Chạy một bài:

```bash
uv run pytest tracks/fde/modules/16-dsa-advanced/exercises/basic/01-config-tree-depth -q
```

## 8. Tài liệu tham khảo

- Lộ trình vai trò: [roadmap.sh: Forward Deployed Engineer](https://roadmap.sh/forward-deployed-engineer).
- Python: [`heapq`](https://docs.python.org/3/library/heapq.html);
  [`collections.deque`](https://docs.python.org/3/library/collections.html#collections.deque);
  [`bisect`](https://docs.python.org/3/library/bisect.html);
  [`sys.setrecursionlimit`](https://docs.python.org/3/library/sys.html#sys.setrecursionlimit);
  [`datetime.fromisoformat`](https://docs.python.org/3/library/datetime.html#datetime.datetime.fromisoformat).
- Giải thuật: Cormen, Leiserson, Rivest, Stein, *Introduction to Algorithms* (4th ed., MIT Press, 2022), chương 6 (heap),
  14 (quy hoạch động), 15 (tham lam), 19 (disjoint sets), 20–22 (đồ thị, cây khung, đường ngắn nhất);
  Kleinberg, Tardos, *Algorithm Design* (Pearson, 2005), chương 4 (tham lam và lập luận đổi chỗ), 6 (quy hoạch động);
  [Wikipedia: Lowest common ancestor](https://en.wikipedia.org/wiki/Lowest_common_ancestor);
  [Wikipedia: List scheduling](https://en.wikipedia.org/wiki/List_scheduling);
  [Wikipedia: Levenshtein distance](https://en.wikipedia.org/wiki/Levenshtein_distance).
- Luyện phỏng vấn: [Tech Interview Handbook: Graph](https://www.techinterviewhandbook.org/algorithms/graph/);
  [Tech Interview Handbook: Dynamic programming](https://www.techinterviewhandbook.org/algorithms/dynamic-programming/);
  [NeetCode roadmap](https://neetcode.io/roadmap).
- Track này: [module 15 DSA I](../15-dsa-core/README.md); `fdedsa.py` và mục `### Helper fdedsa` trong `CONTENT_SPEC.md`.
