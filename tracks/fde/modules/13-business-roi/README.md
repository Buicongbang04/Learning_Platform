# Business acumen, ROI và AI impact

Pilot chạy tốt, eval đẹp, người dùng khen. Rồi dự án dừng ở buổi họp ngân sách vì không ai trả lời được câu của Giám đốc
Tài chính: "bỏ ra bao nhiêu, bao lâu lấy lại?". Hoặc tệ hơn: dự án được duyệt nhờ một con số "AI tiết kiệm 40%", sáu
tháng sau đo lại chỉ còn một nửa, và từ đó mọi con số của nhóm triển khai đều bị nghi.

FDE đứng giữa hai thế giới: biết hệ thống làm được gì, và ngồi đủ gần khách để biết khách kiếm tiền và tốn tiền ở đâu.
Module này dạy phần việc biến điều thứ nhất thành ngôn ngữ của điều thứ hai: đo baseline trước khi triển khai, dựng mô
hình ROI có quy ước rõ ràng, so TCO on-prem với cloud, đo tác động thật sau triển khai khi có mùa vụ và hiệu ứng "biết
mình bị đo", rồi trình bày cho CFO và CTO mà không phóng đại.

Ví dụ trong phần lý thuyết là một công ty logistics hư cấu dùng AI đối soát hoá đơn vận chuyển; bài tập dùng một khách hư
cấu khác (Ban Pháp chế của một công ty bảo hiểm, rà soát hợp đồng), để ví dụ không thành đáp án. Ba bài code viết công
cụ ROI, TCO và baseline; hai bài tài liệu chấm số bằng cách tính lại và chấm lập luận bằng LLM-judge local như module 11
và 12.

Sau module này bạn sẽ:

- Hỏi đúng câu để biết giá trị của khách nằm ở giờ công, lỗi, doanh thu hay rủi ro, và ai trong khách giữ con số đó.
- Thiết kế phép đo baseline: đơn vị, đồng hồ, quy tắc loại dữ liệu viết trước, cỡ mẫu, khoảng tin cậy bootstrap.
- Dựng mô hình ROI với quy ước rõ: lợi ích, chi phí năm có khấu hao, dòng tiền, hoàn vốn, NPV; và TCO on-prem so với
  cloud có điểm hoà vốn theo giờ chạy.
- Đo AI impact bằng nhóm đối chứng (difference-in-differences), nói được giả định và cái gì làm con số lệch.
- Trình bày cho CFO (tiền, rủi ro, trường hợp xấu) và CTO (giới hạn của con số, phạm vi) bằng một trang.

## 0. Cài đặt

Bài basic 01–03 chỉ cần `uv` (`numpy`, `pyyaml` đã có trong môi trường của repo). Bài intermediate 01 và 02 có phần lập
luận chấm bằng **Ollama chạy trên máy host** với model `qwen2.5:3b` cho LLM-judge của `fdesoft`. Không có Ollama thì
test judge **skip** kèm lệnh cài, phần chấm xác định vẫn chạy.

| Thứ | Phiên bản đã kiểm | Lệnh | Kiểm |
| --- | --- | --- | --- |
| Ollama | 0.13.5 | Theo hướng dẫn chính thức của Ollama cho hệ điều hành của bạn, rồi `ollama serve` | `curl -s localhost:11434/api/tags` |
| Model | `qwen2.5:3b` (~1,9 GB) | `ollama pull qwen2.5:3b` | Danh sách ở lệnh trên có `qwen2.5:3b` |

Không có bước tải tay nên không cần checksum riêng: `ollama pull` tự kiểm digest sha256 của từng lớp model. Đổi model,
đặt `OLLAMA_HOST`, số đo và cách judge chấm: `setup/fde/SOFT-SKILLS.md`. Gỡ: `ollama rm qwen2.5:3b`.

## 1. Khách kiếm tiền và tốn tiền ở đâu

Trước khi tính ROI, FDE cần biết hệ thống của mình chạm vào dòng tiền nào của khách. Câu hỏi không phải "AI giúp gì" mà
"nếu việc này nhanh hơn hay ít lỗi hơn, ai trong công ty thấy con số của mình đổi, và con số đó là gì". Bốn nguồn giá trị
hay gặp:

| Nguồn | Ví dụ ở khách | Con số mà ai đó đang giữ | Bẫy |
| --- | --- | --- | --- |
| Giờ công | Đối soát hoá đơn, rà hợp đồng, trả lời ticket | Số việc mỗi tháng, phút mỗi việc, chi phí đầy đủ một giờ (Nhân sự) | Giờ tiết kiệm chỉ thành tiền khi được dùng vào việc khác hay bớt tuyển; không thì nó là "thời gian rảnh" |
| Lỗi tránh được | Trả nhầm cước, sót điều khoản, duyệt sai hồ sơ | Số lỗi năm trước, chi phí trung bình một lỗi (Tài chính, Kiểm toán nội bộ) | Lỗi hiếm nên số ước rất rộng; chi phí một lỗi hay bị thổi phồng |
| Doanh thu | Trả lời báo giá nhanh hơn, giữ khách | Tỉ lệ chốt, doanh thu mỗi khách (Kinh doanh) | Khó tách tác động của AI khỏi thị trường; thường cần thí nghiệm |
| Rủi ro, tuân thủ | Lưu vết, giữ dữ liệu trong nước, kiểm toán | Mức phạt, chi phí sự cố (Pháp chế, An toàn thông tin) | Giá trị có thật nhưng hiếm khi nên quy ra một con số tiền chính xác |

Ba thói quen của FDE:

- **Hỏi người giữ con số, không đoán.** Chi phí một giờ công là con số của Phòng Nhân sự (lương, bảo hiểm, phúc lợi), không
  phải lương tháng chia 176. Chi phí một lỗi là con số của Tài chính. Ghi nguồn bên cạnh mỗi giả định.
- **Tách chi phí một lần khỏi chi phí hằng năm.** Máy chủ, tích hợp, đào tạo là một lần; điện, hỗ trợ, giờ quản trị,
  bản quyền là hằng năm. CFO đọc hai loại này ở hai chỗ khác nhau của báo cáo.
- **Biết ai duyệt và theo ngưỡng nào.** Khoản chi trên một mức nào đó phải lên Giám đốc Tài chính, có lịch họp cố định.
  Con số đúng mà lỡ buổi duyệt thì dự án vẫn chờ một quý.

Phân tích tài chính chung (P&L, margin, unit economics, scenario) đã có ở
[DA 13: Business và phân tích tài chính](../../../data-analyst/modules/13-business-financial-analytics/README.md).
Module này chỉ dùng phần nhỏ cần cho một quyết định đầu tư vào hệ thống AI.

## 2. Baseline: đo trước khi triển khai

Baseline là con số "trước" mà mọi con số "tiết kiệm" sẽ so vào. Sau khi bật hệ thống thì không đo lại được nữa, nên kế
hoạch đo phải xong **trước** buổi cài đặt. Công ty logistics trong ví dụ đối soát khoảng 6.000 hoá đơn vận chuyển mỗi
tháng; câu hỏi là "mỗi hoá đơn mất bao lâu".

```mermaid
flowchart LR
  Q["Câu hỏi: phút mỗi hoá đơn"] --> U["Đơn vị và đồng hồ<br/>bắt đầu, kết thúc ở đâu"]
  U --> R["Quy tắc loại dữ liệu<br/>viết trước khi nhìn số"]
  R --> N["Cỡ mẫu và thời gian đo<br/>tránh mùa vụ"]
  N --> M["Đo: log có id, người, loại việc"]
  M --> S["Trung bình, trung vị,<br/>khoảng tin cậy bootstrap"]
  S --> B["Baseline ký xác nhận với khách"]
```

Những chỗ hay sai:

- **Giờ công hay thời gian chờ.** Hai con số khác nhau, dùng cho hai việc khác nhau. *Giờ công* là thời gian người làm
  (người rà, cộng người duyệt lại): nó vào mô hình ROI và quyết định nhân sự. *Thời gian chờ* (turnaround) là từ lúc nhận
  việc tới lúc xong, gồm cả lúc việc nằm trong hàng đợi hay AI xử lý trước: nó là thứ phòng ban chờ kết quả cảm nhận,
  nhưng phút máy chạy không tốn giờ công. Đồng hồ của phần mềm thường chỉ chạy khi người dùng mở việc, tức chỉ đo một
  phần giờ công; việc chuyển sang người duyệt lại cũng phải đo, bằng cùng cách, cả trước lẫn sau.
- **Quy tắc loại dữ liệu viết trước.** Log thật có dòng 2 phút (mở rồi đóng) và dòng 600 phút (quên tắt đồng hồ qua đêm).
  Quy tắc như "dưới 10 phút là ghi lỗi; ngoại lai theo hàng rào Tukey `q3 + 3 × IQR` tính riêng từng loại việc" phải nằm
  trong kế hoạch đo. Chọn quy tắc sau khi thấy kết quả là chọn kết quả.
- **Loại việc khác nhau thì rào riêng.** Hoá đơn quốc tế dài gấp ba hoá đơn nội địa; một hàng rào chung sẽ cắt mất việc
  dài thật.
- **Báo khoảng, không chỉ một số.** Thời gian làm việc lệch phải, nên báo cả trung bình và trung vị. Khoảng tin cậy của
  trung bình lấy bằng bootstrap: lấy lại mẫu có hoàn lại nhiều lần, tính trung bình mỗi lần, lấy percentile 2,5 và 97,5.
  Seed cố định thì người khác chạy lại ra đúng số.
- **Cỡ mẫu.** Để biết trung bình với sai số ±E phút ở mức 95%, cần khoảng $$n = \left(\frac{1{,}96 \cdot s}{E}\right)^2$$
  việc, với $$s$$ là độ lệch chuẩn. Ví dụ $$s = 4$$ phút và $$E = 0{,}5$$ phút cần 246 hoá đơn. Nếu mức tiết kiệm bạn kỳ
  vọng nhỏ hơn sai số đo được, đừng hứa nó.
- **So trước với sau cần nhiều hơn.** Mức giảm là hiệu của hai trung bình, nên phương sai cộng từ hai phía (gần gấp đôi),
  và muốn có 80% cơ hội phát hiện một mức giảm $$\Delta$$ có thật ở mức ý nghĩa 5% thì mỗi giai đoạn cần khoảng
  $$n \approx 2(1{,}96 + 0{,}84)^2 s^2/\Delta^2 \approx 16\,s^2/\Delta^2$$ việc. Với $$s = 4$$ phút, muốn phát hiện mức giảm 1
  phút cần khoảng 251 hoá đơn mỗi giai đoạn.
- **Mùa vụ.** Tháng cao điểm, tháng nhiều việc theo mẫu, tuần nghỉ lễ đều đổi số. Đo ít nhất một chu kỳ nghiệp vụ, hoặc
  giữ một nhóm đối chứng (mục 5).

Bài basic 03 viết đúng quy trình này trên log rà soát hợp đồng, với quy tắc bootstrap công bố từng bước.

## 3. Mô hình ROI: lợi ích, chi phí, hoàn vốn, NPV

Mô hình ROI của một hệ thống AI tại khách không cần phức tạp, nhưng mọi quy ước phải viết ra. Hai người dùng cùng giả
định mà ra hai NPV khác nhau là hai người dùng hai quy ước khác nhau.

| Đại lượng | Công thức | Góc nhìn |
| --- | --- | --- |
| Lợi ích năm | giờ tiết kiệm × chi phí giờ công + lỗi tránh được × chi phí một lỗi | Tiền mặt |
| Chi phí năm | phần cứng / số năm khấu hao + vận hành + hỗ trợ | Kế toán (có khấu hao) |
| Dòng tiền ròng năm | lợi ích năm − vận hành − hỗ trợ | Tiền mặt (không có khấu hao) |
| Hoàn vốn (tháng) | 12 × phần cứng / dòng tiền ròng năm; không hoàn vốn khi dòng tiền ≤ 0 | Tiền mặt, không chiết khấu |
| NPV | −phần cứng (năm 0) + Σ dòng tiền / (1 + r)^t, t = 1…N (cuối mỗi năm) | Tiền mặt, có chiết khấu |

```mermaid
flowchart LR
  Y0["Năm 0<br/>−phần cứng"] --> Y1["Cuối năm 1<br/>+dòng tiền / (1+r)"]
  Y1 --> Y2["Cuối năm 2<br/>+dòng tiền / (1+r)²"]
  Y2 --> Y3["Cuối năm 3<br/>+dòng tiền / (1+r)³"]
  Y3 --> NPV["NPV = tổng"]
```

Ví dụ logistics: AI giảm thời gian đối soát từ 9 xuống 4 phút mỗi hoá đơn, 72.000 hoá đơn mỗi năm, tức 6.000 giờ công;
chi phí đầy đủ một giờ 200.000 đồng; tránh được khoảng 40 lần trả nhầm cước mỗi năm, mỗi lần 5 triệu. Máy chủ 1,5 tỷ
khấu hao 4 năm, vận hành 150 triệu, hỗ trợ 250 triệu mỗi năm, chiết khấu 10%, đánh giá 3 năm.

- Lợi ích năm: 6.000 × 0,2 + 40 × 5 = 1.200 + 200 = **1.400 triệu**.
- Chi phí năm: 1.500 / 4 + 150 + 250 = **775 triệu**; lãi ròng năm 625 triệu.
- Dòng tiền ròng: 1.400 − 400 = 1.000 triệu; hoàn vốn 12 × 1.500 / 1.000 = **18 tháng**.
- NPV 3 năm: 1.000 × (1/1,1 + 1/1,1² + 1/1,1³) − 1.500 ≈ 1.000 × 2,4869 − 1.500 ≈ **987 triệu**.

Ba điểm hay sai:

- **Trừ khấu hao trong dòng tiền.** Khấu hao là cách kế toán chia tiền máy qua các năm. Trong NPV, tiền máy đã nằm ở năm
  0; trừ thêm khấu hao là trừ hai lần.
- **Hoàn vốn và NPV trả lời hai câu khác nhau.** Nếu thời gian tiết kiệm chỉ còn 3.600 giờ, hoàn vốn là 34,6 tháng, vẫn
  dưới 36 tháng, nhưng NPV 3 năm âm khoảng 207 triệu vì tiền năm 3 bị chiết khấu. Báo cả hai.
- **Trước thuế.** NPV ở đây là trước thuế thu nhập doanh nghiệp. Sau thuế, lợi ích ròng bị đánh thuế nhưng khấu hao được
  trừ vào thu nhập chịu thuế (tấm chắn thuế từ khấu hao, bằng khấu hao × thuế suất mỗi năm), nên con số sau thuế khác.
  Hỏi phòng tài chính của khách họ đánh giá trước hay sau thuế.
- **Giá trị còn lại.** Mô hình bài tập không tính giá trị còn lại của máy ở cuối kỳ (thận trọng), và không cho số năm mô
  hình vượt số năm khấu hao (không tính thay máy giữa chừng). Mô hình khác có thể chọn khác; điều quan trọng là ghi ra.

Bài basic 01 viết mô hình này thành mã với từng quy ước được kiểm. Bài intermediate 02 và milestone m13 của capstone tính
lại con số trong tài liệu của bạn bằng đúng công thức đó.

## 4. TCO on-prem và cloud

"Mua máy hay thuê cloud?" là câu CTO hỏi ngay sau pilot. TCO (total cost of ownership) đặt hai phương án lên cùng một
khoảng thời gian, cùng đơn vị, gồm mọi khoản:

| Khoản | On-prem | Cloud |
| --- | --- | --- |
| Một lần | Máy chủ, GPU, lắp đặt | Thường không có |
| Theo thời gian | Điện × PUE của phòng máy, chỗ đặt máy, bảo trì (% giá máy mỗi năm), giờ quản trị | Giờ chạy máy ảo, lưu trữ theo GB-tháng, dữ liệu đi ra theo GB, giờ quản trị ít hơn |
| Phụ thuộc mức dùng | Gần như không: máy mua rồi thì chạy 24/7 | Tỉ lệ thuận với giờ chạy |

Vì chi phí on-prem gần như cố định còn chi phí cloud tăng theo giờ chạy, có một **số giờ chạy mỗi tháng** mà tại đó hai
phương án bằng nhau. Dưới mức đó thuê rẻ hơn; trên mức đó mua rẻ hơn. Với hệ thống trợ lý nội bộ chỉ dùng giờ hành chính
(khoảng 220 giờ mỗi tháng), cloud thường thắng; với hệ thống chạy batch đêm và phục vụ ngày (24/7), on-prem thường thắng
sau 2–3 năm.

Ngoài con số, khách enterprise còn những ràng buộc làm cloud không phải lựa chọn: dữ liệu không được ra khỏi trung tâm
dữ liệu, quy trình mua sắm không có ngân sách opex cho cloud, hay hợp đồng khung với một nhà cung cấp. Hỏi những điều đó
trước khi trình bảng so sánh. Ngược lại, on-prem có những chi phí ẩn khách hay quên: thời gian mua sắm phần cứng (8–12
tuần với GPU), giờ của đội IT, và việc không co giãn được khi tải tăng.

Bảng giá cloud thay đổi liên tục. Khi trình cho khách, ghi **ngày lấy giá và nguồn** (trang giá chính thức, báo giá có
số), và chạy lại trước buổi họp. Bài basic 02 dùng một bảng giá hư cấu có ngày ghim, để con số tái lập được.

## 5. Ôn nhanh: đo AI impact bằng nhóm đối chứng

Phần này ôn kiến thức nhân quả đã học ở track Data Science, áp vào câu hỏi FDE gặp nhất: "trợ lý giúp nhanh hơn bao
nhiêu?". Chi tiết và chứng minh ở [DS 06: Causal inference](../../../data-science/modules/06-causal-inference/README.md)
(mục Difference-in-Differences) và [DS 03: A/B testing](../../../data-science/modules/03-ab-testing/README.md).

So trước và sau đơn thuần trộn tác động của AI với mọi thứ khác đổi cùng lúc: mùa vụ, loại việc, người mới, và việc người
dùng biết mình đang được đo. Cách đỡ tốn nhất ở khách là giữ một nhóm **chưa** dùng AI trong cùng giai đoạn
(difference-in-differences, DiD):

```mermaid
flowchart TB
  subgraph T["Kho A: dùng AI từ tuần 7"]
    TA["Trước: 9,0 phút"] --> TB["Sau: 5,5 phút<br/>đổi −3,5"]
  end
  subgraph C["Kho B: chưa dùng"]
    CA["Trước: 8,6 phút"] --> CB["Sau: 7,9 phút<br/>đổi −0,7"]
  end
  TB --> D["DiD = −3,5 − (−0,7) = −2,8 phút"]
  CB --> D
```

Trong ví dụ logistics, dashboard của kho A ghi giảm 3,5 phút (39%). Kho B không dùng AI mà vẫn giảm 0,7 phút, vì cuối
quý nhiều hoá đơn của khách quen, ít ngoại lệ. Tác động ước lượng của AI là 2,8 phút (31%).

Những điều cần nói kèm con số DiD:

- **Giả định xu hướng song song:** nếu không có AI, hai nhóm đã thay đổi giống nhau. Không kiểm trực tiếp được, nhưng
  nhìn được các tuần trước: khoảng chênh giữa hai nhóm có đứng yên không.
- **Nhóm không được chia ngẫu nhiên.** Kho, văn phòng, khu vực thường khác nhau về loại việc. DiD chịu được khác biệt cố
  định, không chịu được khác biệt thay đổi theo thời gian.
- **Hiệu ứng biết mình bị đo (Hawthorne) và hiệu ứng mới lạ.** Nhóm dùng AI biết mình đang thử, nhóm đối chứng thì
  không. Đo lâu hơn đợt thử, hoặc báo cho cả hai nhóm.
- **Chất lượng đi cùng thời gian.** Nhanh hơn mà tỉ lệ bị trả lại tăng thì một phần thời gian đã chuyển sang người duyệt.
- **Cỡ mẫu nhỏ thì khoảng rộng.** Báo khoảng tin cậy, và nói phạm vi (loại việc, nhóm, thời gian) mà con số đúng.

Khi khách cho phép, chia ngẫu nhiên theo người hay theo tổ (A/B test) cho con số sạch hơn DiD. Ở hiện trường, điều đó
hiếm khi có, nên FDE thường thiết kế DiD ngay từ kế hoạch triển khai: bật theo đợt, đợt sau là đối chứng của đợt trước.

## 6. Độ nhạy, kịch bản và trình bày cho CFO, CTO

Một NPV là một lời hứa ngầm rằng mọi giả định đều đúng. Hai công cụ giúp nói thật về độ bất định:

- **Tornado (độ nhạy một chiều):** đổi từng giả định từ mức thấp tới mức cao, giữ các giả định khác, ghi NPV. Sắp theo
  độ chênh. Giả định đứng đầu là thứ cần đo hay đàm phán trước khi ký; giả định đứng cuối thì đừng tốn buổi họp vào nó.
  Trong ví dụ logistics, giờ tiết kiệm từ 3.600 tới 7.200 giờ đổi NPV từ âm 207 triệu tới dương 1.584 triệu; giá hỗ trợ từ
  200 tới 300 triệu chỉ đổi NPV khoảng 249 triệu.
- **Kịch bản:** xấu, giữa, tốt, mỗi kịch bản là một tổ hợp giả định có lý do (không phải "mọi thứ cùng hỏng"). Thêm
  **điểm hoà vốn** của giả định chi phối: giá trị làm NPV bằng 0. "Dự án hoà vốn khi AI tiết kiệm từ 3,4 phút mỗi hoá đơn
  trở lên" là câu CFO nhớ được và theo dõi được.

Một tờ trình cho **CFO** đi theo thứ tự câu hỏi của họ:

1. Xin bao nhiêu, cho cái gì, ai duyệt, trước ngày nào.
2. Lợi ích mỗi năm và cách tính (nguồn của từng giả định).
3. Hoàn vốn, NPV, lãi suất chiết khấu do chính phòng tài chính của khách cho.
4. Trường hợp xấu, kể cả khi NPV âm. CFO tự tìm ra trường hợp xấu thì tờ trình mất uy tín.
5. Chi phí hằng năm và giả định quan trọng nhất, kèm cách theo dõi sau khi duyệt.

Một memo cho **CTO** nhấn vào khác: phạm vi con số đúng (loại việc, nhóm, thời gian), chất lượng có đổi không, vận hành
thêm gì (GPU, người trực, cập nhật model), và câu nào nói được trước Hội đồng quản trị mà sáu tháng sau không phải rút
lại. Khi CTO muốn công bố một con số lớn, việc của FDE là đưa ra con số nhỏ hơn mà đứng được, cùng kế hoạch đo để có con
số lớn hơn nếu nó có thật.

```mermaid
flowchart LR
  A["Giả định có nguồn"] --> B["Mô hình ROI<br/>quy ước viết ra"]
  B --> C["Tornado và kịch bản"]
  C --> D{"Giả định chi phối<br/>đã đo chưa?"}
  D -- "chưa" --> E["Đề xuất đo trước khi ký<br/>ngưỡng = điểm hoà vốn"]
  D -- "rồi" --> F["Tờ trình: trường giữa,<br/>trường hợp xấu, theo dõi"]
```

Ba điều không làm:

- Không báo một con số tiết kiệm không có khoảng và phạm vi.
- Không để con số tiết kiệm thời gian gánh một quyết định nhân sự khi chưa đo trên mọi loại việc và chưa tính thời gian
  duyệt lại.
- Không dùng giả định của nhà cung cấp (kể cả của chính công ty bạn) thay cho số đo ở khách.

## 7. Tài liệu tham khảo

- Roadmap: [roadmap.sh: Forward Deployed Engineer](https://roadmap.sh/forward-deployed-engineer).
- Tài chính: [Wikipedia: Net present value](https://en.wikipedia.org/wiki/Net_present_value);
  [Wikipedia: Payback period](https://en.wikipedia.org/wiki/Payback_period);
  [Wikipedia: Depreciation](https://en.wikipedia.org/wiki/Depreciation);
  [Wikipedia: Total cost of ownership](https://en.wikipedia.org/wiki/Total_cost_of_ownership);
  Richard Brealey, Stewart Myers, Franklin Allen, *Principles of Corporate Finance* (McGraw-Hill), chương về NPV và
  quyết định đầu tư.
- Cloud và phòng máy: [FinOps Foundation: What is FinOps](https://www.finops.org/introduction/what-is-finops/);
  [Wikipedia: Power usage effectiveness](https://en.wikipedia.org/wiki/Power_usage_effectiveness).
- Đo lường: [Wikipedia: Bootstrapping (statistics)](https://en.wikipedia.org/wiki/Bootstrapping_(statistics));
  [Wikipedia: Outlier, Tukey's fences](https://en.wikipedia.org/wiki/Outlier#Tukey's_fences);
  [NumPy: Generator.integers](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.integers.html);
  [Wikipedia: Hawthorne effect](https://en.wikipedia.org/wiki/Hawthorne_effect).
- Nhân quả: [Wikipedia: Difference in differences](https://en.wikipedia.org/wiki/Difference_in_differences);
  Scott Cunningham, [*Causal Inference: The Mixtape*, chương Difference-in-Differences](https://mixtape.scunning.com/09-difference_in_differences);
  Joshua Angrist, Jörn-Steffen Pischke, *Mostly Harmless Econometrics* (Princeton University Press, 2009), chương 5.
- Độ nhạy: [Wikipedia: Tornado diagram](https://en.wikipedia.org/wiki/Tornado_diagram);
  [Wikipedia: Sensitivity analysis](https://en.wikipedia.org/wiki/Sensitivity_analysis).
- Track khác: [DS 06: Causal inference](../../../data-science/modules/06-causal-inference/README.md),
  [DS 03: A/B testing](../../../data-science/modules/03-ab-testing/README.md),
  [DA 13: Business và phân tích tài chính](../../../data-analyst/modules/13-business-financial-analytics/README.md).
- Track này: module 12 (ước lượng và change request), `setup/fde/SOFT-SKILLS.md` (cách judge chấm).
