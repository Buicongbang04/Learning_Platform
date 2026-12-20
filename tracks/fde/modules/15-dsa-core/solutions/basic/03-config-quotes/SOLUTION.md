# Lời giải: dòng cấu hình có đóng đủ ngoặc và nháy không

## Hướng làm

Một lượt quét với ba trạng thái: stack ngoặc mở, loại nháy đang mở (`None` khi ngoài chuỗi), cờ `escaped`. Thứ tự kiểm
trong vòng lặp quyết định đúng sai:

1. `escaped` đang bật: ký tự này là chữ thường, tắt cờ.
2. `\`: bật cờ (cả trong lẫn ngoài chuỗi).
3. Đang trong chuỗi: chỉ đúng loại nháy đã mở mới đóng chuỗi.
4. Ngoài chuỗi: nháy mở chuỗi, ngoặc mở thì `append`, ngoặc đóng thì `pop` và so loại.

Hết dòng: hợp lệ khi stack rỗng, không còn chuỗi mở và cờ `escaped` đã tắt (`\` cuối dòng không hợp lệ).

Lời giải: `solution.py`. Thời gian O(n), bộ nhớ O(độ sâu lồng). Không đệ quy, nên lồng 500.000 tầng vẫn chạy.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 20/12/2026)

- 1 đơn vị máy ≈ 0,062 s; giới hạn = 8 đơn vị (sàn 0,5 s).
- Lời giải tham chiếu ở n = 1.000.000 ký tự: 0,05 s, tức 0,10 × giới hạn.
- `naive.py` (cùng thuật toán nhưng stack chèn và lấy ở **đầu** list, mỗi thao tác O(độ sâu)): 1,15 s ở n = 200.000.
  Ngoại suy theo n²: 1,15 × 25 ≈ 29 s, khoảng 58 × giới hạn.

## Lỗi hay gặp

- Đếm số ngoặc mở và đóng thay vì dùng stack: `([)]` bị coi là hợp lệ.
- Coi `'` trong chuỗi `"…"` là mở chuỗi mới.
- Quên trường hợp `\` ở cuối dòng.
- Viết bằng đệ quy theo độ sâu lồng: `RecursionError` ở bài đo hiệu năng.
