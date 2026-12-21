# Lời giải: take-home CLI tóm tắt log

Lời giải: `summarize.py`. Test ẩn: `hidden_cases.yaml` (23 ca; 21 ca so đầu ra, 2 ca so exit code).

## Hướng làm

- Đọc bytes, tách theo `\n`, bỏ `\r` cuối, giải mã từng dòng; lỗi giải mã thì dòng đó hỏng.
- `parse`: tách timestamp ở dấu cách đầu tiên, kiểm bằng `strptime("%Y-%m-%dT%H:%M:%SZ")` (chặn cả phần lẻ giây lẫn ngày
  không có thật). Phần còn lại quét bằng một regex neo tại vị trí hiện tại (`FIELD.match(rest, pos)`): chỗ nào không khớp,
  hoặc khoá lặp, là dòng hỏng. Không dùng `shlex`: nó chấp nhận dấu `'` và escape mà spec không có.
- Đếm bằng `Counter`; `by_level` khởi tạo đủ 4 khoá. p95 nearest-rank: `sorted(v)[ceil(0.95 * k) - 1]`.
- `argparse` với `type=` tự viết cho `--top`, nên giá trị sai thoát bằng exit 2 đúng như spec.

## Bộ test ẩn được dựng thế nào

Mỗi gạch đầu dòng trong phạm vi ở README có ít nhất một ca. Đầu ra mong đợi được sinh bằng lời giải rồi soát tay từng ca
(ví dụ p95 của 1..20 là 19: ⌈0,95 × 20⌉ = 19). Bộ test chỉ báo khoá sai, không báo giá trị, để test ẩn vẫn còn ẩn.

## Lỗi hay gặp

- `line.split()` rồi `split("=")`: vỡ với `msg="a=b c d"`.
- Bỏ dòng hỏng mà không đếm, hay đếm cả dòng trống.
- p95 bằng nội suy (`statistics.quantiles`): ra 19,95 thay vì 19; spec ghi nearest-rank.
- Tự `sys.exit(1)` khi `--top` sai: spec ghi exit 2.
- `json.dumps` thiếu `ensure_ascii=False`: tiếng Việt thành `\u...`, test ví dụ so từng ký tự sẽ trượt.
