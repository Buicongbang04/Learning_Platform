# Lời giải: nhóm tên tệp bị xáo chữ

## Hướng làm

Khoá của một tên là chuỗi các ký tự đã sắp sau khi chuẩn hoá NFC: `"".join(sorted(unicodedata.normalize("NFC", tên)))`.
Mọi hoán vị có cùng khoá. Gom bằng `dict` khoá → list tên gốc; `dict` giữ thứ tự chèn nên các nhóm ra đúng thứ tự xuất
hiện đầu tiên.

Lời giải: `solution.py`. Thời gian O(n·k log k) với k là độ dài tên, bộ nhớ O(n·k).

Với tên dài và bảng chữ cái nhỏ, đếm ký tự (`tuple(sorted(Counter(...).items()))`) tránh được log k; với tên tệp ngắn
như ở đây, sắp ký tự đơn giản và nhanh hơn.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 20/12/2026)

- 1 đơn vị máy ≈ 0,064 s; giới hạn = 10 đơn vị ≈ 0,64 s.
- Lời giải tham chiếu ở n = 100.000 tên 12 ký tự: 0,09 s, tức 0,15 × giới hạn.
- `naive.py` (so với đại diện của từng nhóm đã có, O(n·g·k log k), g ≈ n khi mọi tên khác nhóm): 0,98 s ở n = 2.000.
  Ngoại suy theo n²: 0,98 × 2.500 ≈ 2.400 s, khoảng 3.800 × giới hạn.

## Lỗi hay gặp

- Không chuẩn hoá NFC: `"café"` gõ trên macOS (dấu kết hợp) và trên Windows (ký tự dựng sẵn) rơi vào hai nhóm.
- Hạ chữ thường để so: sai luật đề (hệ thống tệp của khách phân biệt hoa thường).
- Dùng `set` các tên trong nhóm: mất tên trùng và mất thứ tự.
