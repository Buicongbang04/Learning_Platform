# Lời giải: kịch bản demo 30 phút cho công ty luật

## Hướng làm

Bắt đầu từ quyết định cần có, không từ tính năng. Ở đây quyết định là: **Phòng Pháp chế dùng bảng rà soát trong một đợt
rà soát thật (hợp đồng nhà phân phối quý tới), và IT đồng ý đưa nó lên máy production có SSO**. Mọi phút trong kịch bản
phục vụ quyết định đó; tính năng không giúp quyết định thì không lên màn hình. Partner chỉ ở 15 phút, nên phần đầu phải
tự kể xong một câu chuyện. Luật sư đã dùng thử ba ngày: để **họ** kể và thao tác, lời họ nặng hơn lời FDE.

Bài mẫu dưới đây (~550 từ chưa tính bảng) đạt 20/20 theo rubric; phần cuối giải thích vì sao.

---

# Kịch bản demo: bảng rà soát điều khoản rủi ro tại công ty luật

## 1. Mục tiêu của buổi

Thành công là khi trưởng Phòng Pháp chế nói: "đợt rà soát hợp đồng phân phối quý tới, nhóm anh Minh dùng bảng này trước,
rồi họp lại sau hai tuần", và trưởng IT nói: "gửi tôi danh sách việc cần cho máy production".

| Người | Cần thấy gì | Câu hỏi dự kiến |
| --- | --- | --- |
| Partner (15 phút đầu) | Thời gian rà soát một lô hợp đồng giảm, rủi ro không bị bỏ sót | "Có bỏ sót điều khoản nào không? Ai chịu trách nhiệm nếu bỏ sót?" |
| Trưởng Phòng Pháp chế | Luật rủi ro là của phòng mình, tự sửa được; kết quả kiểm được tới từng đoạn | "Thêm loại rủi ro mới thì mất bao lâu, có cần gọi các anh không?" |
| Hai luật sư dùng thử | Góp ý của họ trong ba ngày đã được sửa | "Bảng có lọc theo hợp đồng được không?" |
| Trưởng IT | Chạy trên máy của họ, không ra internet, cài/gỡ/khôi phục được | "Dữ liệu có rời máy không? Nâng cấp quillo thì extension có vỡ không?" |

## 2. Dòng thời gian

| Phút | Đoạn | Người nói | Thao tác trên màn hình | Câu chuyện |
| --- | --- | --- | --- | --- |
| 0–2 | Mở đầu | FDE | Màn hình tắt | Nhắc lại vấn đề chính họ nêu ở buổi khảo sát: đợt rà soát hợp đồng phân phối quý trước mất 3 tuần cho 40 hợp đồng, và một điều khoản độc quyền bị phát hiện muộn |
| 2–7 | Lô hợp đồng thật | Luật sư Minh | Mở `/ext/risk/` trên staging, chọn luật "Điều khoản độc quyền", rồi "Chấm dứt không cần lý do" | Anh Minh kể cách anh dùng ba ngày qua: lọc theo luật, bấm vào đoạn, đối chiếu bản gốc |
| 7–10 | Kiểm được tới từng đoạn | FDE | Mở một dòng, cho thấy tên tệp, số đoạn và trích đoạn; mở hợp đồng gốc ở đúng chỗ | "Bảng không kết luận thay luật sư. Nó chỉ ra đoạn cần đọc, và mỗi dòng truy được về văn bản gốc" |
| 10–13 | Giới hạn | FDE | Mở `rules.yaml` | Bảng tìm theo cụm từ: một điều khoản viết khác cách (không có cụm nào trong luật) sẽ không hiện. Vì vậy luật là của Phòng Pháp chế và cần bộ kiểm (đề xuất ở phút 25) |
| 13–15 | Tóm tắt cho partner | Trưởng Phòng Pháp chế (FDE mời) | Màn hình tổng: số đoạn theo mức rủi ro | Câu hỏi cho partner: "Nếu dùng cho đợt quý tới, anh muốn thấy con số nào sau hai tuần?" |
| 15–20 | Luật sư tự thêm luật | Luật sư Lan cầm chuột | Thêm luật "tự động gia hạn" vào `rules.yaml`, IT tạo lại container api, bảng có dòng mới | Phòng Pháp chế tự làm được, không cần FDE |
| 20–23 | Hỏi đáp pháp chế | Luật sư Lan | `/api/legal/ask` qua một trang thử đơn giản: "Hợp đồng phân phối Lucid chọn luật nào?" | Câu trả lời tiếng Việt, trích nguyên văn câu tiếng Anh, có nguồn `[n]` |
| 23–26 | Vận hành | FDE với trưởng IT | `docker compose ps`, `.env` (che token), thư mục `extensions/`, lệnh gỡ extension | Không có gì rời máy; gỡ bằng một biến và một lần tạo lại container; script triển khai tự lùi nếu api không lên |
| 26–30 | Thu yêu cầu và bước tiếp | FDE | Bảng trắng / tài liệu ghi chú chia sẻ màn hình | Các câu hỏi ở mục 6, đọc lại quyết định và việc cần làm trước khi kết thúc |

## 3. Dữ liệu demo

Sáu hợp đồng đã nạp trên staging (văn bản CUAD công khai mà khách đồng ý dùng thử), trong đó hợp đồng phân phối Lucid và
Blackbox có điều khoản độc quyền và chấm dứt rõ ràng, đúng loại rủi ro đã làm họ trễ quý trước. Luật demo: bảy luật mặc
định do luật sư viết cùng FDE. Câu hỏi đáp chọn trước và đã chạy thử ba lần trên staging với `temperature 0`.

Không đưa lên màn hình: hợp đồng thật của khách hàng của công ty (chưa có chấp thuận), câu hỏi về điều khoản trách nhiệm
của Steel Vault (model 0.5B đã trả lời sai khi thử), bất kỳ màn hình nào có token, mật khẩu hay địa chỉ máy nội bộ.

## 4. Kế hoạch dự phòng

| Tình huống | Dấu hiệu | Việc làm trong 30 giây | Câu nói |
| --- | --- | --- | --- |
| Staging chậm | Bảng tải quá 5 giây | Chuyển sang lọc một luật thay vì "Tất cả"; nếu vẫn chậm, mở bản ghi màn hình quay hôm qua trên cùng máy | "Máy staging đang dùng chung; tôi cho anh chị xem bản quay hôm qua trên chính máy này, rồi mình thử lại sau phần hỏi đáp" |
| Api không lên | `/healthz` lỗi | Chuyển sang ảnh chụp và bản quay; ghi lại giờ để đọc log sau buổi, không gỡ lỗi trước mặt khách | "Đây đúng là tình huống IT sẽ gặp; tôi ghi lại và gửi anh Hùng phân tích trong chiều nay" |
| Model trả lời sai trước mặt partner | Câu trả lời không khớp trích dẫn | Bấm vào trích dẫn, đọc to đoạn gốc | "Đây là lý do mỗi câu trả lời có nguồn: luật sư kiểm trong mười giây. Model nhỏ chạy trên máy anh chị sẽ có lúc sai" |
| Câu hỏi ngoài phạm vi (vd. "đọc được PDF scan không?") | Câu hỏi không có trong kịch bản | Ghi lên bảng "câu hỏi mở", không trả lời đoán | "Tôi chưa thử với tài liệu của anh chị nên không muốn đoán; tôi ghi lại và trả lời kèm kết quả thử trước thứ Tư" |
| Partner phải đi sớm ở phút 8 | Partner đứng dậy | Nhảy tới phần tóm tắt phút 13 | Câu hỏi cho partner ở phút 13 |

## 5. Giới hạn và lúc nói ra

Nói ở phút 10–13, trước khi ai hỏi, và nói thẳng: (1) bảng tìm theo cụm từ, sẽ sót điều khoản diễn đạt khác; đề xuất:
luật sư gắn nhãn 30 đoạn và chạy bộ kiểm trước khi dùng thật; (2) bảng trên staging chưa lọc theo quyền xem tài liệu
(staging chưa bật SSO), là điều kiện bắt buộc trước khi lên production; (3) hợp đồng tiếng Việt chưa thử. Câu chốt: "Đây
là prototype ba ngày, đủ để quyết định có đáng làm tiếp không; chưa phải sản phẩm để dựa vào mà không kiểm".

## 6. Thu yêu cầu và bước tiếp

Câu hỏi: "Trong ba ngày qua, lần nào bảng giúp chị nhanh hơn, lần nào chị phải làm lại bằng tay?"; "Nếu chỉ giữ một
tính năng, anh giữ cái nào?"; "Luật nào còn thiếu cho đợt quý tới?"; với IT: "Điều gì phải có thì anh mới cho lên máy
production?". Ghi trực tiếp vào tài liệu chia sẻ trên màn hình để khách thấy và sửa ngay.

Trước khi rời phòng: tên người phụ trách phía khách (anh Minh), ngày họp lại (sau hai tuần), tiêu chí thành công (tỉ lệ
điều khoản luật sư tìm thấy mà bảng không hiện, thời gian rà soát mỗi hợp đồng), và danh sách việc IT cần (SSO, ACL trên
bảng, quy trình nâng cấp). Không hứa ngày cho tính năng mới trước khi hỏi đội sản phẩm.

## 7. Danh sách kiểm trước buổi

- T−1 ngày: chạy lại toàn bộ kịch bản trên staging, quay màn hình bản dự phòng, chụp ảnh từng bước; xác nhận với anh Minh
  và chị Lan phần họ nói; kiểm tài khoản và quyền SSH; dọn dữ liệu thử thừa; xác nhận ai trong IT sẽ tạo lại container.
- T−1 giờ: `/healthz`, mở sẵn các tab, tắt thông báo trên máy chiếu, kiểm mạng phòng họp tới staging, mở bản quay sẵn ở tab
  cuối.

---

## Vì sao bản này đủ điểm

| Tiêu chí | Ở đâu |
| --- | --- |
| Mục tiêu là quyết định cụ thể, bảng theo người | Mục 1 |
| 30 phút, mở bằng vấn đề, 15 phút đầu đứng một mình, khách thao tác | Mục 2: phút 0–15 có vấn đề, bằng chứng, giới hạn, câu hỏi cho partner; phút 15–23 luật sư cầm chuột |
| Dữ liệu có lý do, điều không đưa lên | Mục 3 |
| Dự phòng 5 tình huống, có bản quay | Mục 4 |
| Giới hạn chủ động | Mục 5, phút 10–13 |
| Bước tiếp có người, ngày, tiêu chí | Mục 6 |
| Kiểm trước buổi | Mục 7 |

## Lỗi hay gặp

- Mở bằng sơ đồ kiến trúc: partner rời phòng trước khi thấy giá trị.
- Demo bằng dữ liệu mẫu đẹp trên laptop: khách không tin nó chạy trên máy họ, và bạn bỏ lỡ chính chỗ sẽ hỏng (intermediate 01).
- Giấu giới hạn đến khi bị hỏi: mất uy tín đúng lúc cần nó nhất.
- Kết thúc bằng "anh chị thấy thế nào?" thay vì một quyết định và một ngày.
