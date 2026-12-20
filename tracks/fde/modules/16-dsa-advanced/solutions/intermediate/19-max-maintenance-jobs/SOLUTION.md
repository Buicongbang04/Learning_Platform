# Lời giải: Nhiều job bảo trì nhất không chồng nhau

## Hướng làm

Sắp theo thời điểm kết thúc; chọn job nếu nó bắt đầu không sớm hơn thời điểm kết thúc của job vừa chọn. O(n log n).

Chứng minh (đổi chỗ): gọi `g` là job kết thúc sớm nhất. Một lời giải tối ưu bất kỳ có job đầu `o` kết thúc không sớm hơn
`g`; thay `o` bằng `g` vẫn hợp lệ, cùng số job. Vậy có lời giải tối ưu chứa `g`; quy nạp trên các job bắt đầu sau `g`.
Phản ví dụ cho luật khác: "bắt đầu sớm nhất" với `[(0, 10), (1, 2), (2, 3)]`; "ngắn nhất" với `[(0, 5), (4, 6), (5, 10)]`.

Lời giải: `solution.py`; lời giải bị chặn: `naive.py`.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 21/12/2026)

- 1 đơn vị máy ≈ 0,067 s; giới hạn = 12 đơn vị ≈ 0,80 s.
- Lời giải tham chiếu ở n = 200.000 job (một nửa là job dài phủ cả cuối tuần): 0,12 s, tức 0,15 × giới hạn.
- `naive.py` (DP "job trước gần nhất không chồng" tìm bằng quét ngược tuyến tính): 0,59 s ở n = 5.000. Các job dài bắt đầu
  trước mọi job khác nên mỗi lần quét đi hết danh sách; ngoại suy theo n²: ≈ 950 s, khoảng 1.200 × giới hạn. Cùng DP nhưng
  tìm bằng `bisect` là O(n log n) và qua.

## Lỗi hay gặp

- Sắp theo thời điểm bắt đầu.
- Dùng `>` thay vì `≥` khi so: bỏ mất job nối đuôi.
