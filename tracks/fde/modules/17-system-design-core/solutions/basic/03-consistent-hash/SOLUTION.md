# Lời giải: consistent hashing với virtual node

## Hướng làm

- Điểm băm: 8 byte đầu của `md5` (số nguyên 64 bit). `md5` không dùng cho bảo mật ở đây, chỉ cần phân bố đều và ổn
  định; `sha256` hay `blake2b` cũng được.
- Mỗi node có `vnodes` điểm `md5(f"{node}#{i}")`, chèn vào list đã sắp các bộ `(điểm, node)` bằng `bisect.insort`. Bộ có
  node làm phần thứ hai nên hai điểm trùng băm vẫn sắp theo tên: kết quả không phụ thuộc thứ tự thêm.
- `lookup`: `bisect_left` với `(băm khoá, "")`, quay vòng. O(log V).
- `remove`: dựng lại list bỏ điểm của node, O(V).

Lời giải: `consistent_hash.py`.

## Vì sao virtual node

Với một điểm mỗi node, các cung giữa hai điểm liên tiếp dài ngắn rất khác nhau: một node có thể giữ 30% khoá. Mỗi node
nhiều điểm thì tải là tổng của nhiều cung ngẫu nhiên, nên đều hơn (độ lệch giảm theo căn bậc hai số điểm). Đo với lời
giải này: 10 node × 200 điểm, 20.000 khoá, node nặng nhất khoảng 1,1–1,2 lần trung bình; 1 điểm mỗi node thì có lần trên
2 lần.

Virtual node còn cho phép **trọng số**: node RAM gấp đôi thì nhận gấp đôi số điểm.

## Lỗi hay gặp

- `hash(key)` có sẵn: mỗi tiến trình một vòng khác.
- `hash % n`: thêm một node làm đổi chủ khoảng n/(n+1) số khoá.
- Tìm tuyến tính trên vòng cho mỗi `lookup`.
