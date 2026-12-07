---
customer: Khối Pháp chế, Ngân hàng TMCP Phương Nam (hư cấu)
source: tests/fixtures/plan.yaml
request:
  by: Trần Thu Hà
  date: 2027-01-13
  summary: Nạp thêm khoảng 400 văn bản scan bằng OCR ngay trong pilot
deadline_days: 12
baseline: {p50: 10.63, p80: 11.54, p90: 12.04}
options:
  - name: OCR đầy đủ trong pilot
    tasks:
      - {id: acl-mat, o: 1, m: 1, p: 2, deps: []}
      - {id: nap-con-lai, o: 1, m: 2, p: 3, deps: []}
      - {id: eval, o: 1, m: 2, p: 4, deps: [nap-con-lai]}
      - {id: sua-trich-dan, o: 1, m: 2, p: 4, deps: [eval]}
      - {id: dao-tao, o: 1, m: 1, p: 2, deps: [acl-mat]}
      - {id: dung-thu, o: 3, m: 4, p: 5, deps: [dao-tao, sua-trich-dan, ocr-eval]}
      - {id: dien-tap-restore, o: 0.5, m: 1, p: 2, deps: []}
      - {id: ocr-spike, o: 1, m: 2, p: 4, deps: []}
      - {id: ocr-pipeline, o: 2, m: 4, p: 8, deps: [ocr-spike]}
      - {id: ocr-nap, o: 1, m: 2, p: 3, deps: [ocr-pipeline]}
      - {id: ocr-eval, o: 1, m: 1, p: 2, deps: [ocr-nap, eval]}
    p50: 14.23
    p80: 15.64
    p90: 16.35
    meets_deadline: false
  - name: Dời OCR sang giai đoạn production
    tasks:
      - {id: acl-mat, o: 1, m: 1, p: 2, deps: []}
      - {id: nap-con-lai, o: 1, m: 2, p: 3, deps: []}
      - {id: eval, o: 1, m: 2, p: 4, deps: [nap-con-lai]}
      - {id: sua-trich-dan, o: 1, m: 2, p: 4, deps: [eval]}
      - {id: dao-tao, o: 1, m: 1, p: 2, deps: [acl-mat]}
      - {id: dung-thu, o: 3, m: 4, p: 5, deps: [dao-tao, sua-trich-dan]}
      - {id: dien-tap-restore, o: 0.5, m: 1, p: 2, deps: []}
    p50: 10.63
    p80: 11.54
    p90: 12.04
    meets_deadline: true
  - name: OCR 60 văn bản hỏi nhiều nhất
    tasks:
      - {id: acl-mat, o: 1, m: 1, p: 2, deps: []}
      - {id: nap-con-lai, o: 1, m: 2, p: 3, deps: []}
      - {id: eval, o: 1, m: 2, p: 4, deps: [nap-con-lai]}
      - {id: sua-trich-dan, o: 1, m: 2, p: 4, deps: [eval]}
      - {id: dao-tao, o: 1, m: 1, p: 2, deps: [acl-mat]}
      - {id: dung-thu, o: 3, m: 4, p: 5, deps: [dao-tao, sua-trich-dan, ocr-60-van-ban]}
      - {id: dien-tap-restore, o: 0.5, m: 1, p: 2, deps: []}
      - {id: ocr-spike, o: 1, m: 2, p: 4, deps: []}
      - {id: ocr-60-van-ban, o: 1, m: 2, p: 4, deps: [ocr-spike]}
    p50: 10.65
    p80: 11.54
    p90: 12.04
    meets_deadline: true
recommended: OCR 60 văn bản hỏi nhiều nhất
decision:
  owner: Trần Thu Hà
  due: 2027-01-15
---

# Change request: thêm OCR cho văn bản scan giữa pilot

Gửi chị Trần Thu Hà, Giám đốc Khối Pháp chế.

## Yêu cầu

Yêu cầu mới: chị Hà gửi email ngày 13/01/2027 đề nghị hệ thống đọc thêm khoảng 400 văn bản scan ngay trong pilot.

Quy mô: chị Vân đếm được 11 trên 50 câu hỏi của chuyên viên rơi vào văn bản scan, hệ thống trả lời "không tìm thấy".

## Tác động lên lịch

Lịch hiện tại: kế hoạch còn lại có P80 là 11,54 ngày làm việc, vừa trong 12 ngày tới buổi nghiệm thu 29/01/2027.

Thêm OCR cho cả 400 văn bản đẩy P80 lên 15,64 ngày làm việc, vì chuỗi chọn engine, dựng bước OCR, nạp và kiểm trích dẫn nằm ngay trước đợt dùng thử.

Lỡ mốc: phương án OCR đầy đủ trễ khoảng 3,6 ngày làm việc so với ngày 29/01/2027, nên buổi nghiệm thu phải dời sang đầu tháng 2.

## Ba phương án

OCR đầy đủ trong pilot: buổi nghiệm thu có đủ 400 văn bản scan, đổi lại phải dời ngày và báo Ban Giám đốc trước 5 ngày làm việc.

Cái mất khi giữ mốc: dời OCR sang giai đoạn production thì buổi nghiệm thu ngày 29/01/2027 vẫn có khoảng 1 trên 5 câu hỏi trả lời "không tìm thấy".

OCR 60 văn bản hỏi nhiều nhất: giữ ngày 29/01/2027, P80 vẫn 11,54 ngày vì việc này chạy song song với sửa trích dẫn; khách mất 340 văn bản scan còn lại cho tới giai đoạn production.

## Giới hạn của con số

Giới hạn: mô phỏng coi mọi việc không phụ thuộc nhau là chạy song song, không tính rằng nhóm chỉ có hai kỹ sư.

Vì vậy phương án 60 văn bản lấy người từ việc sửa trích dẫn; nhóm giữ nó trong giới hạn 3 ngày công và dừng OCR nếu sửa trích dẫn trễ quá 1 ngày.

## Đề xuất

Đề xuất: chọn OCR 60 văn bản hỏi nhiều nhất, vì nó phủ phần lớn 11 câu hỏi hỏng mà không đổi P80 của mốc 29/01/2027.

## Cần chị quyết định

Người quyết định: chị Trần Thu Hà, trước 17 giờ ngày 15/01/2027, để kịp báo Ban Giám đốc nếu chọn dời ngày.

Quá hạn đó chưa có quyết định thì nhóm làm theo phương án dời OCR, giữ nguyên kế hoạch và ngày nghiệm thu.
