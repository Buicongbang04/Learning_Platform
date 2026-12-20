# Lời giải: Nối các site với chi phí nhỏ nhất, giữ link bắt buộc

## Hướng làm

Union-find (path halving, hợp theo kích thước). Gộp mọi link bắt buộc trước, cộng chi phí (kể cả khi chúng tạo vòng). Sắp
các link còn lại theo chi phí; link nối hai thành phần khác nhau thì chọn. Dừng sớm khi còn một thành phần. O(m log m).

Vì sao tối ưu: co mỗi thành phần của link bắt buộc thành một đỉnh; phần còn lại là bài cây khung nhỏ nhất trên đồ thị đã co,
và Kruskal tối ưu theo tính chất lát cắt (cạnh rẻ nhất qua một lát cắt luôn thuộc một cây khung nhỏ nhất).

Lời giải: `solution.py`; lời giải bị chặn: `naive.py`.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 21/12/2026)

- 1 đơn vị máy ≈ 0,063 s; giới hạn = 20 đơn vị ≈ 1,25 s.
- Lời giải tham chiếu ở n = 50.000 site, khoảng 150.000 link, 50 link bắt buộc: 0,16 s, tức 0,13 × giới hạn.
- `naive.py` (Kruskal gộp thành phần bằng cách gán lại nhãn cho mọi site, O(n) mỗi lần gộp): 0,22 s ở n = 3.000. Ngoại suy
  theo n²: ≈ 61 s, khoảng 49 × giới hạn.

## Rubric khi tự chấm (ngoài test)

| Mục | Đạt khi |
| --- | --- |
| Chứng minh | Phát biểu được tính chất lát cắt và áp nó cho đồ thị đã co |
| Ràng buộc | Xử lý đúng link bắt buộc tạo vòng (vẫn chọn, vẫn tính tiền) và link tự nối |
| Hiện trường | Nêu được cách trình bày cho khách: phần chi phí do hợp đồng dài hạn ép buộc so với phương án tối ưu không ràng buộc |

## Lỗi hay gặp

- Bỏ link bắt buộc tạo vòng.
- Không phát hiện mạng không nối được (trả tổng thay vì `None`).
