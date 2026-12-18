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

# Change request: thêm OCR

Gửi chị và Ban Pháp chế.

## Yêu cầu

Phía khách có thêm một số mong muốn mới trong quá trình làm. Đây là điều bình thường.

## Tác động

Thay đổi nào cũng có ảnh hưởng nhất định, tuỳ vào cách triển khai.

## Phương án

Nhóm có một vài phương án khác nhau, mỗi phương án có ưu điểm và nhược điểm riêng cần cân nhắc.

## Đề xuất

Nhóm nghiêng về một hướng cân bằng, phù hợp với mục tiêu chung.

## Bước tiếp

Mong chị xem xét và phản hồi sớm để nhóm chủ động sắp xếp công việc trong thời gian tới.
