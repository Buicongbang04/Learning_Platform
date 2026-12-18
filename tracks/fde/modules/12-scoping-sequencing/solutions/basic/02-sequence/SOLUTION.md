# Lời giải: sequencing theo phụ thuộc, rủi ro rồi giá trị

## Hướng làm

Thuật toán Kahn với hàng đợi ưu tiên (`heapq`), khoá `(-risk, -value, id)`. Mỗi việc giữ số phụ thuộc còn chờ (đếm trên
tập `deps`, nên phụ thuộc lặp chỉ tính một lần) và danh sách việc đang chờ nó. Lấy việc đứng đầu hàng đợi, giảm số đếm
của các việc chờ nó, việc nào về 0 thì vào hàng đợi. Kết quả không phụ thuộc thứ tự đầu vào vì khoá có `id` ở cuối, là
thứ tự toàn phần.

Kahn dừng mà còn việc thì mỗi việc còn lại có ít nhất một phụ thuộc cũng còn lại. `find_cycle` bắt đầu từ id nhỏ nhất
trong số đó, mỗi bước đi sang phụ thuộc còn lại có id nhỏ nhất, tới khi gặp lại một việc đã đi qua; đoạn từ lần gặp đầu
là chu trình. Việc chỉ đứng chờ sau chu trình (phụ thuộc
một việc trên chu trình, nhưng không việc nào trên chu trình phụ thuộc nó) không lọt vào `cycle`: đường đi rời nó ngay
bước đầu và không bao giờ quay lại nó.

Lời giải: `sequence.py`.

## Vì sao rủi ro đứng trước giá trị

Ở pilot, rủi ro chưa được gỡ là thứ duy nhất có thể làm cả lịch vô nghĩa. Trong ca `pilot-ngan-hang`, `sso-ad` (rủi ro
5) xếp ngay sau `cai-dat` dù khách không "thấy" nó: nếu tới tuần ba mới biết hệ thống danh tính của khách không cấp được
claim nhóm, mọi việc ACL và đào tạo phải làm lại. Giá trị phân định các việc cùng mức rủi ro: `dao-tao` và `dashboard`
cùng rủi ro 1, `dao-tao` (giá trị 4) đứng trước `dashboard` (giá trị 2). `dashboard` sẵn sàng từ bước 2 nhưng xếp cuối.

Ca `viec-chan-rui-ro-cao` cho thấy giới hạn của luật tham lam: `chan` (rủi ro 1) mở khoá `lon` (rủi ro 5) nhưng vẫn xếp
sau `vua` (rủi ro 3). Ngoài đời, FDE thấy điều này khi đọc kết quả và nâng rủi ro của `chan`, kèm lý do ghi trong kế
hoạch. Luật giữ đơn giản để người khác đọc kế hoạch hiểu được vì sao thứ tự như vậy.

## Lỗi hay gặp

- Sắp xếp một lần theo `(risk, value)` rồi "sửa" cho thoả phụ thuộc: sai ở ca `kim-cuong` và ca `pilot-ngan-hang`.
- Dùng `sorted(..., reverse=True)` cho cả khoá: id hoà cũng bị đảo, sai ca `hoa-ca-hai-xet-id`.
- Báo chu trình bằng "mọi việc còn lại": ca `chu-trinh-sau-viec-hop-le` có `dao-tao` không nằm trên chu trình nhưng vẫn
  xếp được; ca `hai-chu-trinh` có hai chu trình tách rời, gộp chúng thành một danh sách thì không còn là chu trình.
- Đếm phụ thuộc theo danh sách thay vì theo tập: ca `phu-thuoc-lap` không bao giờ sẵn sàng.
