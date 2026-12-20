---
title: "Take-home: CLI tóm tắt log gateway, có test ẩn"
level: intermediate
services: []
files:
  - path: starter/summarize.py
    note: CLI cần viết
  - path: tests/test_log_summarizer.py
    note: Test thấy được, và bộ chạy test ẩn; không sửa
run:
  - uv run pytest tracks/fde/modules/20-fde-interview/exercises/intermediate/03-log-summarizer -q
---

## Mục tiêu

Nhiều công ty tuyển FDE giao take-home: một spec một trang, vài giờ, và một bộ test ẩn chạy sau khi nộp. Điểm không nằm ở
thuật toán mà ở chỗ đọc spec kỹ, xử lý dòng hỏng thay vì sập, và tự viết test cho ca biên trước khi người chấm làm việc đó.
Bài này là một take-home như thế (tự canh 3 giờ).

## Đề bài

Viết `starter/summarize.py`, chạy bằng `python summarize.py LOGFILE [--top N]`, tóm tắt log của gateway.

**Định dạng một dòng.** `<timestamp> key=value key=value ...`:

- `timestamp` dạng `YYYY-MM-DDTHH:MM:SSZ` (UTC, không phần lẻ giây), là ngày giờ có thật, đứng đầu dòng.
- Sau đó là các trường, mỗi trường cách trường trước một hay nhiều dấu cách. Khoá gồm chữ thường a–z và `_`. Giá trị hoặc
  không có dấu cách và dấu `"`, hoặc nằm trong cặp `"..."` không chứa `"` (có thể chứa dấu cách và `=`). Dấu cách thừa cuối
  dòng được bỏ qua.
- Bắt buộc: `level` ∈ `DEBUG`, `INFO`, `WARN`, `ERROR` (phân biệt hoa thường) và `service` khác rỗng. Tuỳ chọn:
  `latency_ms` là số nguyên ≥ 0 viết bằng chữ số, `msg` (thiếu thì coi là chuỗi rỗng). Khoá khác bỏ qua.
- Dòng không đúng các luật trên (kể cả khoá lặp, hay không giải mã được UTF-8) là **dòng hỏng**: đếm, không làm sập chương
  trình. Dòng trống hoặc chỉ có khoảng trắng không tính. Chấp nhận cả `\n` và `\r\n`.

**Đầu ra.** Đúng một dòng JSON ra stdout (`json.dumps(..., ensure_ascii=False, sort_keys=True)`), exit 0:

- `lines`: số dòng không trống; `malformed`: số dòng hỏng.
- `by_level`: số dòng hợp lệ theo từng level, đủ 4 khoá kể cả khi bằng 0.
- `services`: mỗi service có ít nhất một dòng hợp lệ → `{count, errors, p95_latency_ms}`. `errors` là số dòng `ERROR`.
  `p95_latency_ms` theo nearest-rank: sắp tăng k giá trị, lấy phần tử thứ ⌈0,95 × k⌉ (đánh số từ 1); không có giá trị nào
  thì `null`.
- `top_errors`: các `msg` của dòng `ERROR`, gom và đếm, sắp theo số lần giảm dần rồi theo `msg` tăng dần, lấy tối đa `N`
  mục (`--top`, mặc định 3) dạng `{msg, count}`.

**Lỗi.** Không đọc được tệp: một dòng báo lỗi có đường dẫn ra stderr, stdout trống, exit 1. `--top` không phải số nguyên ≥ 1:
exit 2 (thông báo của `argparse`).

Ví dụ: với log

```text
2026-12-01T08:00:01Z level=INFO service=api latency_ms=120 msg="ok"
2026-12-01T08:00:02Z level=ERROR service=api latency_ms=900 msg="timeout gọi kho"
rác

2026-12-01T08:00:03Z level=ERROR service=worker msg="timeout gọi kho"
2026-12-01T08:00:04Z level=WARN service=worker latency_ms=40
```

đầu ra là

```json
{"by_level": {"DEBUG": 0, "ERROR": 2, "INFO": 1, "WARN": 1}, "lines": 5, "malformed": 1, "services": {"api": {"count": 2, "errors": 1, "p95_latency_ms": 900}, "worker": {"count": 2, "errors": 1, "p95_latency_ms": 40}}, "top_errors": [{"count": 2, "msg": "timeout gọi kho"}]}
```

## Tiêu chí đạt

`tests/test_log_summarizer.py` gọi CLI bằng tiến trình con:

- **Test thấy được** (6): ví dụ trên đúng từng ký tự, dòng hỏng, thứ tự `top_errors` khi hoà, p95 nearest-rank, tệp không
  có, `--top 0`.
- **Test ẩn** (`test_hidden[...]`, 23 ca): nạp từ `solutions/intermediate/03-log-summarizer/hidden_cases.yaml`, như bộ test
  người chấm chạy sau khi bạn nộp. Đừng mở tệp đó trước khi xong (dựa trên tự giác). Khi trượt, test chỉ báo tên ca và khoá
  đầu ra bị sai, không báo giá trị mong đợi. Phạm vi của test ẩn, và chỉ trong phạm vi đó:
  - xuống dòng `\r\n`, dòng trống và dòng chỉ có khoảng trắng, tệp rỗng, dòng cuối không có `\n`;
  - giá trị trong ngoặc kép có dấu cách và `=`, Unicode, ngoặc kép không đóng, byte không phải UTF-8;
  - khoá lặp, khoá lạ, thứ tự khoá, dấu cách thừa giữa trường và cuối dòng;
  - `level` sai hoa thường hay ngoài tập, thiếu hoặc rỗng `service`, `latency_ms` không phải số nguyên ≥ 0, timestamp sai
    dạng hay không có thật;
  - p95 với 1 và 20 giá trị, service không có `latency_ms`, `ERROR` không có `msg`;
  - `--top` lớn hơn số nhóm, hoà ở ranh giới `--top`, `--top` âm hay không phải số.

## Gợi ý

### Gợi ý 1

Tách hàm `parse(line) -> dict | None` khỏi phần đếm và phần CLI, rồi tự viết test cho `parse` với từng gạch đầu dòng trong
phạm vi test ẩn trước khi chạy bộ test của bài.

### Gợi ý 2

Đọc tệp ở dạng bytes và giải mã từng dòng: một byte hỏng chỉ làm hỏng dòng của nó, không làm sập cả tệp.
`datetime.strptime` từ chối ngày 2026-13-01; regex thì không.
