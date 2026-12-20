# Lời giải: đoạn mã kích hoạt dài nhất không lặp ký tự

## Hướng làm

Cửa sổ `[left, right]` luôn không lặp. `last[ch]` là vị trí gần nhất của `ch`. Khi gặp `ch` mà `last[ch] ≥ left` (lần
trước nằm **trong** cửa sổ), nhảy `left = last[ch] + 1`. Cập nhật đáp án chỉ khi dài **hơn hẳn**, nên đoạn đầu tiên được
giữ khi hoà.

Lời giải: `solution.py`. Thời gian O(n), bộ nhớ O(số ký tự khác nhau).

## Số đo (máy builder, 16 luồng, `nice -n 15`, 20/12/2026)

- Giới hạn = 8 đơn vị (sàn 0,5 s).
- Lời giải tham chiếu ở n = 200.000 ký tự gần như khác nhau hết: 0,05 s, tức 0,10 × giới hạn.
- `naive.py` (từ mỗi vị trí, mở rộng bằng `set` tới khi lặp, O(n·L) với L là độ dài đoạn không lặp; ở dữ liệu đo L ≈ n):
  0,55 s ở n = 3.000. Ngoại suy theo n²: 0,55 × (200.000 / 3.000)² ≈ 2.400 s, khoảng 4.900 × giới hạn.

## Lỗi hay gặp

- Kéo `left` lùi lại khi lần gặp trước nằm ngoài cửa sổ (`"abba"` trả sai độ dài 3).
- Co trái từng bước bằng `while s[left] != ch`: vẫn O(n) tổng, nhưng dễ lệch một khi bỏ phần tử.
- Cập nhật đáp án với `>=`: hoà thì chọn đoạn sau, sai luật đề.
