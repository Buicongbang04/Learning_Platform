---
title: "Bảng chi phí cho cả lab C1"
level: basic
services: []
files:
  - path: starter/COST.md
    note: Bảng chi phí bạn điền
  - path: tests/test_lab_cost.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/c1-aws-byoc/exercises/basic/02-lab-cost -q
---

## Mục tiêu

Khách BYOC luôn hỏi "chạy cái này trong account của chúng tôi tốn bao nhiêu?" trước khi cho vào. Câu trả lời phải là một
bảng có đơn giá, nguồn, ngày lấy giá và một dòng dự phòng, không phải "vài đô". Bài này viết bảng đó cho chính lab C1, theo
mẫu `setup/fde/CLOUD.md` mục "Bảng chi phí".

## Đề bài

Điền `starter/COST.md` cho một lần chạy intermediate 01 và 02 (VPC private, EC2 `t3.large`, bốn interface endpoint trên
hai AZ, S3 gateway endpoint, bucket chứa bundle, ổ gp3 30 GiB; không tạo khoá KMS riêng):

- dòng `Ngày lấy giá: YYYY-MM-DD` và ít nhất một dòng `Nguồn:` kèm URL trang giá;
- bảng `| Tài nguyên | Đơn giá | Thời gian | Thành tiền |`, mỗi tài nguyên tính phí một dòng: `t3.large`, interface
  endpoint, EBS, S3 (tên phải có trong ô); một dòng **dự phòng** cho trường hợp quên destroy; dòng `Tổng` bằng tổng
  cột `Thành tiền`, ≤ 5 USD;
- nêu vì sao lab **không** dùng NAT gateway và Elastic IP;
- mục `## Dọn dẹp` có `tofu destroy` và `leftovers`.

Số viết bằng USD, dấu thập phân `,` hoặc `.`, không dùng dấu phân cách hàng nghìn.

## Tiêu chí đạt

`tests/test_lab_cost.py`:

- `test_cost_table`: `fdecloud.cost_problems(COST.md, cap_usd=5)` rỗng (cột, ≥3 dòng, Tổng khớp và ≤ trần, ngày, nguồn,
  mục Dọn dẹp).
- `test_cost_covers_lab_resources`: bảng có dòng cho `t3.large`, `interface endpoint`, `EBS`, `S3` và một dòng dự
  phòng; bài nhắc `NAT` và `Elastic IP`.

## Gợi ý

### Gợi ý 1

Interface endpoint tính theo **mỗi ENI mỗi AZ**: bốn endpoint trên hai AZ là tám đơn vị giờ. Đó thường là dòng đắt thứ
hai của lab, sau máy.

### Gợi ý 2

Dòng dự phòng biến câu "nếu quên destroy thì sao" thành một con số. Chọn số giờ bạn thật sự có thể quên (một đêm).
