---
title: "Bảng chi phí cho cả lab C2"
level: basic
services: []
files:
  - path: starter/COST.md
    note: Bảng chi phí bạn điền
  - path: tests/test_lab_cost.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/c2-gcp-azure/exercises/basic/02-lab-cost -q
---

## Mục tiêu

Cùng bảng chi phí như C1 basic 02, trên GCP. Đơn vị tính khác (VM tính theo giây sau phút đầu, disk theo GB-tháng, IAP miễn
phí), và những thứ đắt "ngầm" khác: external IP và Cloud NAT tính theo giờ dù không dùng.

## Đề bài

Điền `starter/COST.md` cho một lần chạy intermediate 01 và 02 (VM `e2-standard-2` không external IP, persistent disk 30 GB,
bucket Cloud Storage chứa bundle, IAP cho quản trị, budget), theo mẫu `setup/fde/CLOUD.md`:

- ngày lấy giá và ít nhất một dòng `Nguồn:` có URL;
- dòng cho `e2-standard-2`, `persistent disk`, `Cloud Storage`, `IAP` (tên phải có trong ô), một dòng **dự phòng** khi quên
  destroy, dòng `Tổng` khớp và ≤ 5 USD;
- nêu vì sao không dùng `Cloud NAT` và `external IP`;
- mục `## Dọn dẹp` có `tofu destroy` và `leftovers`.

## Tiêu chí đạt

`tests/test_lab_cost.py`:

- `test_cost_table`: `fdecloud.cost_problems(COST.md, cap_usd=5)` rỗng.
- `test_cost_covers_lab_resources`: bảng có các dòng ở trên và dòng dự phòng; bài nhắc `Cloud NAT` và `external IP`.

## Gợi ý

### Gợi ý 1

Dòng 0 USD vẫn nên có (IAP, Private Google Access): người đọc bảng biết bạn đã xét nó, không phải quên.

### Gợi ý 2

So với C1, lab GCP không có interface endpoint: Private Google Access là cờ của subnet, miễn phí. Đó là một khác biệt chi
phí đáng nêu với khách.
