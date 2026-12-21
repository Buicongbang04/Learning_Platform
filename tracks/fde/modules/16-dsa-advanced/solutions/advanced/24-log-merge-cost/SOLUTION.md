# Lời giải: Chi phí nhỏ nhất để gộp các tệp log liền kề

## Hướng làm

Prefix sum cho tổng đoạn. `cost[i][j] = min_k (cost[i][k] + cost[k+1][j]) + tổng(i..j)`, tính theo độ dài đoạn tăng dần.
O(n³) thời gian, O(n²) bộ nhớ. Tối ưu Knuth (điểm chia tốt nhất đơn điệu) đưa về O(n²); thuật toán Garsia–Wachs giải bài
này trong O(n log n).

Lời giải: `solution.py`; lời giải bị chặn: `naive.py`.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 21/12/2026)

- 1 đơn vị máy ≈ 0,08 s; giới hạn = 25 đơn vị ≈ 2,0 s.
- Lời giải tham chiếu ở n = 200 tệp: 0,11 s, tức 0,06 × giới hạn.
- `naive.py` (đệ quy thử mọi điểm chia, không nhớ): 0,32 s ở n = 14, 2,9 s ở n = 16, 26 s ở n = 18: gấp khoảng 3 lần mỗi
  tệp thêm vào. Ở n = 200 không bao giờ xong.

## Rubric khi tự chấm (ngoài test)

| Mục | Đạt khi |
| --- | --- |
| Phản ví dụ tham lam | Đưa được một dãy mà gộp cặp kề nhỏ nhất trước không tối ưu |
| Trạng thái | Giải thích vì sao trạng thái là đoạn `[i, j]` chứ không phải tập tệp |
| Hiện trường | Nêu được khi nào ràng buộc "chỉ gộp kề nhau" có thể bỏ (khi đó Huffman với heap cho O(n log n)) |

## Lỗi hay gặp

- Gộp cặp kề nhỏ nhất trước: ca `[3, 2, 2, 3]`.
- Quên cộng tổng đoạn cho lần gộp cuối.
