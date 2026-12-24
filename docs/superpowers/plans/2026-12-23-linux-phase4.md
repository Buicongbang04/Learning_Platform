# Track Linux Phase 4: module 14–16 + capstone m05–m06 — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task (mỗi lúc tối đa một subagent). Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Người học viết được script đáng tin, khám và chữa một máy chủ lạ, hiểu container từ bên trong, và qua bài thi cuối. Track hoàn chỉnh 17 module, 6 milestone.

**Architecture:** Không thêm hạ tầng. Module 14 dùng phòng container; 15, 16, m05, m06 dùng phòng máy ảo của Phase 3. Máy khác và container trong bài dựng bằng namespace, overlay và cgroup có sẵn trong máy ảo.

**Spec:** `docs/superpowers/specs/2026-12-23-linux-track-design.md`

## Global Constraints

- Mọi điều trong Global Constraints của plan Phase 1–3 vẫn áp dụng. Nhánh `linux-phase4`, tách từ `linux-phase3` sau khi review cả nhánh đó xong.
- Không cài Docker vào máy ảo. Phần Docker là lý thuyết; phòng tập làm đúng những việc Docker làm, bằng lệnh.
- Chỉ thêm `shellcheck` vào image container (máy ảo đã có).
- Khác tình huống với DevOps 01, 02 (script production), 06 (container) và FDE.

## Review Focus

1. Script của người học được chấm bằng cách chạy với nhiều đầu vào: tên tệp có dấu cách, dấu `*`, dấu `-` ở đầu, đầu vào rỗng, tệp không có dấu xuống dòng cuối. Mọi cách viết cho đúng kết quả đều phải đạt.
2. Script lỗi (lặp vô tận, chờ bàn phím) không làm `check` treo: luôn có giới hạn thời gian.
3. Bài ngẫu nhiên nhiều nguyên nhân: mọi nguyên nhân đều tìm được chỉ bằng những gì đã học, và mọi tổ hợp đều chữa được.
4. Bài thi cuối: thi lại ra sự cố khác; sửa đúng nhưng khác cách vẫn đạt; sự cố này không che sự cố kia tới mức không thể thấy.

---

### Task 23: `14-shell-programming` (container)

| Bộ | Nhiệm vụ xoay quanh |
| --- | --- |
| basic/01-script-dau-tien | Shebang, tham số, mã thoát, giá trị mặc định, tách tên tệp |
| basic/02-dieu-kien | `test`, `[[ ]]`, so sánh số và chữ, `case`, dùng mã thoát của lệnh |
| basic/03-vong-lap | `for`, `while read`, thử lại tới khi được |
| intermediate/01-ham-va-mang | Hàm với `local`, mảng, mảng kết hợp, `getopts`, `trap` |
| intermediate/02-go-loi | Đọc lỗi cú pháp, `bash -x`, `shellcheck`, `set -euo pipefail`, lỗi giấu trong pipe |
| advanced/01-script-dang-tin | Chạy song song có giới hạn, chỉ một bản chạy, thay tệp nguyên khối, đọc cấu hình an toàn |

### Task 24: `15-server-review-troubleshooting` (máy ảo)

| Bộ | Nhiệm vụ xoay quanh |
| --- | --- |
| basic/01-kham-may | Load so với số CPU, RAM còn dùng được, đĩa, dịch vụ hỏng, lần khởi động |
| basic/02-nhat-ky-dang-nhap | Ai dò mật khẩu, ai vào được, ai dùng sudo làm gì |
| intermediate/01-may-cham | CPU, RAM và OOM, đĩa bận, hết số tệp được mở |
| advanced/01-su-co | Sự cố nhiều tầng, seed chọn nguyên nhân |

### Task 25: `16-containers-inside` (máy ảo)

| Bộ | Nhiệm vụ xoay quanh |
| --- | --- |
| basic/01-namespace | Xem và tạo namespace, vào namespace của tiến trình khác |
| basic/02-gioi-han | `ulimit`, cgroup v2, `systemd-run`, đọc vì sao tiến trình bị giết |
| intermediate/01-tu-dung-container | Rootfs, overlay, `chroot`, PID và tên máy riêng, mạng riêng |
| advanced/01-container-hong | Container giả lập bị hỏng: hết RAM, không ra mạng, cổng không mở, tệp mất sau khi chạy lại |

### Task 26: Capstone m05, m06 và chốt track

- m05 "Sao lưu và khám máy" (`after: 14-shell-programming`), m06 "Bài thi cuối" (`after: 16-containers-inside`): một máy hỏng năm chỗ, chọn ngẫu nhiên theo seed từ một danh sách dài hơn; `check` báo còn mấy chỗ, không nói chỗ nào.
- [ ] README của track, của capstone và của repo ghi track đã đầy đủ.
- [ ] Chạy nhiều seed cho cả track, bộ kiểm track khác, app; review cả nhánh; followups.
