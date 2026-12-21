# Lời giải: Drift cấu hình: khoảng cách sửa và chuỗi thao tác

## Hướng làm

Bảng `D` đầy đủ (n + 1) × (m + 1): hàng 0 là `0 … m`, cột 0 là `0 … n`, `D[i][j] = min(D[i-1][j] + 1, D[i][j-1] + 1,
D[i-1][j-1] + (khác nhau))`. Đi ngược từ `(n, m)`: ưu tiên ô chéo nếu nó cho đúng giá trị (`keep` hay `sub`), rồi `del`,
rồi `ins`; đảo danh sách ở cuối. O(n·m) thời gian và bộ nhớ.

Lời giải: `solution.py`; lời giải bị chặn: `naive.py`.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 21/12/2026)

- 1 đơn vị máy ≈ 0,07 s; giới hạn = 25 đơn vị ≈ 1,75 s.
- Lời giải tham chiếu ở n = m = 800 (80 dòng bị sửa): 0,12 s, tức 0,07 × giới hạn.
- `naive.py` (thử mọi chuỗi thao tác bằng stack, có cắt nhánh theo chi phí tốt nhất đã thấy): 0,005 s ở n = 60, 2,3 s ở
  n = 100, quá 120 s ở n = 140. Tăng theo hàm mũ; ở n = 800 không bao giờ xong.

## Rubric khi tự chấm (ngoài test)

| Mục | Đạt khi |
| --- | --- |
| Khác diff | Giải thích được vì sao `sub` (chi phí 1) cho số khác LCS (`del` + `ins`, chi phí 2) |
| Bộ nhớ | Nêu được cách giảm bộ nhớ khi chỉ cần con số (giữ hai hàng) và cái giá khi cần chuỗi thao tác (Hirschberg) |
| Báo cáo | Trình bày drift cho IT của khách theo nhóm thay đổi, không phải danh sách thao tác thô |

## Lỗi hay gặp

- Đi ngược mà không kiểm ô chéo thật sự cho giá trị hiện tại: chuỗi thao tác không khớp chi phí.
- Đệ quy có nhớ: vỡ giới hạn đệ quy khi n + m vượt 1.000.
