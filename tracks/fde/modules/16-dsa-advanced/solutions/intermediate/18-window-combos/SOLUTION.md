# Lời giải: Tổ hợp khung giờ bảo trì đạt đúng tổng thời lượng

## Hướng làm

Sắp tăng; backtracking `extend(start, còn thiếu)`: thử `ordered[i]` từ `start`; vượt phần còn thiếu thì `break` (mọi phần tử
sau cũng vượt); bằng phần tử vừa thử ở cùng tầng thì bỏ qua (khử trùng). Độ sâu đệ quy ≤ n = 40. Kết quả tự ra theo thứ tự
tăng vì thử theo thứ tự đã sắp.

Lời giải: `solution.py`; lời giải bị chặn: `naive.py`.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 21/12/2026)

- Giới hạn = 8 đơn vị (sàn 0,5 s).
- Lời giải tham chiếu ở n = 40 khung (60–240 phút, cần 480): 0,005 s, tức 0,01 × giới hạn (399 tổ hợp).
- `naive.py` (thử mọi tập con): 1,1 s ở n = 20 và gấp đôi mỗi khi n tăng 1; ở n = 40 là khoảng 10¹² tập.
- Bản thay `break` bằng `continue` (vẫn bỏ nhánh vượt, nhưng không dừng vòng lặp) mất 0,01 s, khoảng gấp đôi, và vẫn qua.
  Khác biệt lớn dần khi khung giờ ngắn hơn so với tổng cần đạt: thời gian của backtracking phụ thuộc dữ liệu (mục 5 của
  README module).

## Lỗi hay gặp

- Khử trùng bằng `set` các tuple: đúng nhưng vẫn sinh mọi bản trùng.
- Dùng một khung hai lần (gọi tiếp từ `i` thay vì `i + 1`).
