---
title: "Nối các site với chi phí nhỏ nhất, giữ link bắt buộc"
level: advanced
services: []
files:
  - path: starter/solution.py
    note: Hàm cheapest_network cần viết
  - path: tests/test_site_network.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/16-dsa-advanced/exercises/advanced/25-site-network -q
complexity: "O(m log m)"
perf:
  - func: cheapest_network
    n: 50000
    units: 20
    complexity: "O(m log m)"
---

## Mục tiêu

Khách muốn nối mọi chi nhánh vào mạng riêng của dự án với chi phí thuê đường truyền nhỏ nhất. Nhưng vài đường đã ký hợp
đồng dài hạn, **bắt buộc** giữ dù đắt (và có thể tạo vòng). Bài này là cây khung nhỏ nhất (Kruskal với union-find), sửa
cho ràng buộc thực tế: hợp nhất các link bắt buộc trước, rồi tham lam phần còn lại.

## Đề bài

Viết `cheapest_network(n, links, required)` trong `starter/solution.py`:

- Site đánh số `0 … n-1` (`n ≥ 0`). `links`: list `(a, b, cost)` hai chiều, `cost` nguyên ≥ 0; có thể có link song song và
  link tự nối. `required`: list chỉ số (vào `links`) của các link bắt buộc giữ, không lặp.
- Lỗi thì raise `ValueError`: site ngoài phạm vi, `cost` âm, chỉ số `required` ngoài phạm vi.
- Trả `(tổng chi phí, list chỉ số link đã chọn sắp tăng)` sao cho: mọi link bắt buộc đều được chọn; các link đã chọn nối
  mọi site thành một mạng liên thông; tổng chi phí nhỏ nhất trong mọi tập như vậy. Không nối được hết thì trả `None`.
  `n ≤ 1` vẫn phải chọn đủ link bắt buộc. Nhiều tập cùng tối ưu thì tập nào cũng được.

Ví dụ: 4 site, link `0: (0,1,4)`, `1: (1,2,1)`, `2: (2,3,2)`, `3: (0,3,3)`, `4: (0,2,5)`: không bắt buộc gì thì
`(6, [1, 2, 3])`; bắt buộc link 4 thì `(8, [1, 2, 4])`.

Bài advanced này **có test** (khác quy ước "advanced chỉ có SOLUTION.md" của module khác) vì đề thuật toán chấm được.

## Tiêu chí đạt

`tests/test_site_network.py` kiểm tập trả về hợp lệ và tối ưu (không so với một tập cố định):

- `test_cases`: 8 ca (không site, một site, không nối được, ví dụ đề bài, link bắt buộc đắt, link bắt buộc tạo vòng, chi phí
  0, link song song và tự nối); `test_invalid_input`.
- `test_random_against_brute_force`: 300 bộ nhỏ (seed cố định) so với tổng tối ưu tính độc lập.
- `test_perf`: `cheapest_network` ở n = 50.000 site, m khoảng 150.000 link, 50 link bắt buộc, xong trong 20 đơn vị máy, cần
  O(m log m). Test này chặn Kruskal gộp thành phần bằng cách gán lại nhãn cho mọi site (O(n) mỗi lần gộp, tổng O(n²)).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem mục
  1 của README module 15. Test chạy hàm trong tiến trình con (giới hạn đệ quy 1.000 tầng: `find` phải lặp) và giết nó khi
  quá hạn.

## Gợi ý

### Gợi ý 1

Vì sao Kruskal vẫn tối ưu khi đã ép một số link vào trước? Coi mỗi thành phần tạo bởi link bắt buộc là một "siêu site" và áp
lập luận lát cắt (cut property) cho đồ thị đã co.
