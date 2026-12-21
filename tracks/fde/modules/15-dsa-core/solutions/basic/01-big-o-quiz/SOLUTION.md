# Lời giải: đọc đoạn mã, nói độ phức tạp

| Câu | Đáp án | Vì sao |
| --- | --- | --- |
| `dedupe-list` | O(n²) | `h not in out` quét cả list `out`, dài tới n. n lần quét O(n). Với 200.000 tên là khoảng 2·10¹⁰ phép so sánh (bài basic 04 đo lời giải này chậm hơn giới hạn hàng trăm lần). |
| `dedupe-set` | O(n) | `in` và `add` trên `set` trung bình O(1). Trường hợp xấu nhất (mọi khoá trùng băm) là O(n) mỗi lần, nhưng không xảy ra với chuỗi thường vì Python ngẫu nhiên hoá hàm băm chuỗi. |
| `bisect-builds` | O(log n) | Mỗi vòng thu khoảng `[lo, hi)` còn một nửa; sau ⌈log₂(n + 1)⌉ vòng thì khoảng rỗng. Đây là cơ sở của trần ⌈log₂ n⌉ + 1 lời gọi ở bài basic 05. |
| `queue-pop-front` | O(n²) | `list.pop(0)` dời mọi phần tử còn lại sang trái: O(n) mỗi lần. Dùng `collections.deque.popleft()` thì O(1) và cả vòng là O(n). |
| `sort-then-scan` | O(n log n) | `sorted` là O(n log n); lượt quét sau đó O(n). Tổng bị chi phối bởi bước sắp. |
| `bounded-inner-loop` | O(n) | Vòng trong chạy tối đa 10 lần, một hằng số: tổng 10n phép cộng. Hai tầng vòng không có nghĩa là O(n²). |
| `slice-in-loop` | O(n²) | `line[i:]` chép n − i ký tự ra chuỗi mới ở mỗi vòng: tổng n + (n − 1) + … = O(n²), dù `startswith` chỉ so vài ký tự. Dùng `line.startswith(token, i)` thì không chép. |
| `monotonic-stack` | O(n) | Vòng `while` nằm trong `for` nhưng mỗi chỉ số được `append` một lần và `pop` tối đa một lần: tổng số lần `pop` ≤ n. Đây là phân tích **khấu hao** (amortized) của bài intermediate 17. |

Thói quen cần giữ: khi đọc mã, gạch chân mọi thao tác dựng sẵn và hỏi "thao tác này tốn bao nhiêu với n phần tử?",
trước khi đếm vòng lặp.
