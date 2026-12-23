# Track Linux Phase 2: module 06–10 + capstone m02 — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task (dự án này không dùng subagent-driven-development: mỗi lúc tối đa một subagent). Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Người học xử lý được văn bản và log bằng dòng lệnh, sửa tệp bằng Vim, hiểu quyền và user, điều khiển được tiến trình; làm milestone m02.

**Architecture:** Dùng nguyên `linuxkit` và định dạng bộ bài của Phase 1. Thêm hai thứ nhỏ: bộ bài được gỡ bớt công cụ khỏi phòng (cho bài Vim, Nano), và
trạng thái shell có thêm danh sách job (cho bài foreground, background).

**Tech Stack:** như Phase 1. Không thêm gói vào image: `awk` là `mawk`, `vim` 9.0, `jq` 1.6, `htop` không có.

**Spec:** `docs/superpowers/specs/2026-12-23-linux-track-design.md`. Quy ước: `CONTENT_SPEC.md` mục "Track Linux".

## Global Constraints

- Mọi điều trong Global Constraints của `2026-12-23-linux-phase1.md` vẫn áp dụng.
- Nhánh `linux-phase2`, tách từ `linux-track`. PR riêng, mở sau khi PR Phase 1 được merge.
- Khác tình huống với DevOps 01: không làm script kiểm quyền cả cây thư mục, script dừng tiến trình có hạn giờ, hay báo cáo access log Nginx nhiều lệnh con.
- Mỗi nhiệm vụ có nhiều cách làm phải có `also`; mỗi bẫy ghi trong `SOLUTION.md` phải có `wrong` tương ứng.
- Bài Vim, Nano: chỉ chấm nội dung tệp. Không kiểm phím.
- Regex trong bài phải chạy được với `mawk` (không có `{n}`) hoặc đề nói rõ dùng `grep -E`, `sed -E`.

## Review Focus

1. Tên người, tên tệp tiếng Việt: `cut -c`, `tr`, `awk length`, `sort` làm việc theo byte ở vài lệnh; kết quả mong đợi phải đúng với công cụ trong phòng. (06, 07)
2. Người học sửa tệp bằng cách khác vẫn đúng nội dung nhưng thiếu dòng trống cuối, hoặc để lại tệp `.swp`, `.viminfo`: không bị trượt oan. (08)
3. Tiến trình của cảnh tự chết, hay PID bị dùng lại, trước khi người học `check`. (10)
4. `sudo` làm hỏng phòng: xoá user `hoc`, khoá chính mình, sửa hỏng `sudoers`: `redo` và `quit` vẫn chạy, báo lỗi rõ. (09)
5. Bấm Ctrl-Z rồi gõ `check`; thoát phòng khi còn job chạy: không treo, không còn container. (10)

---

### Task 11: `linuxkit` cho bài Vim và tiến trình

**Files:** Modify `linuxkit.py`, `setup/linux/lab.bashrc`, `tests/test_linuxkit.py`, `tests/test_linux_track.py`, `CONTENT_SPEC.md`.

**Interfaces — Produces:** `missions.yaml` nhận `without: [nano, perl]` ở mức bộ bài: các lệnh này bị gỡ khỏi phòng sau khi dựng cảnh.
`Shell.jobs: dict[int, str]` là PID -> `Running`, `Stopped`, `Done`.

- [ ] Test: `test_without_removes_tools` (lệnh báo `command not found`, `check` vẫn chạy), `test_without_unknown_tool_is_reported`, `test_shell_reports_jobs`
  (một job chạy nền, một job bị Ctrl-Z), `test_quit_with_running_jobs_leaves_nothing`. Chạy → FAIL, cài đặt → PASS.
- [ ] Commit, kiểm duyệt.

### Task 12–16: Nội dung module

Mỗi module theo đúng các bước của "Task 4–9" trong plan Phase 1, kể cả kiểm duyệt cuối task.

**Task 12: `06-text-processing`**

| Bộ | Nhiệm vụ xoay quanh |
| --- | --- |
| basic/01-cot-va-dong | `cut -d -f -c`, `head`, `tail`, `wc`, `nl`; lấy đoạn giữa tệp |
| basic/02-sort-uniq | `sort -t -k -n -r -u -h`, `uniq -c -d -u`; xếp theo nhiều cột |
| basic/03-tr-paste | `tr` đổi, xoá, nén ký tự; CRLF; `paste` ghép cột, ghép dòng; `expand`, `unexpand` |
| intermediate/01-join-split | `join` hai bảng theo khoá, tìm khoá lệch; `split` theo dòng và theo cỡ rồi ghép lại |
| advanced/01-so-sach-cua-hang | Trả lời câu hỏi về sổ bán hàng, đề không nêu lệnh |

**Task 13: `07-grep-sed-awk`**

| Bộ | Nhiệm vụ xoay quanh |
| --- | --- |
| basic/01-grep | `-i -v -c -n -o -w -r -A -B`; neo `^ $`, lớp ký tự, `-E` với `\|`, `+`, `{n}` |
| basic/02-sed | Thay, thay tất cả, xoá dòng, in khoảng dòng, nhóm bắt `\1`, `-i.bak`, dấu phân cách khác `/` |
| basic/03-awk | Cột, `-F`, điều kiện, `NR`, `NF`, cộng dồn, trung bình, `printf` |
| intermediate/01-awk-gom-nhom | Mảng, gom nhóm, `BEGIN`/`END`, nối hai tệp bằng `NR==FNR` |
| intermediate/02-jq | Lấy trường, `select`, `map`, `length`, ra CSV; tệp JSON mỗi dòng một đối tượng |
| advanced/01-log-la | Log định dạng lạ của một hệ thống giao hàng, chỉ nêu câu hỏi |

**Task 14: `08-editors`** (`without` gỡ `nano`/`vim` theo bộ, cùng `sed`, `awk`, `perl`)

| Bộ | Nhiệm vụ xoay quanh |
| --- | --- |
| basic/01-vim-song-sot | Mở, chèn, lưu, thoát không lưu, `dd`, `u`, `p` |
| basic/02-vim-di-chuyen | `w b e 0 $ gg G f t %`, số đếm, `/`, `*` trên tệp dài |
| basic/03-nano | Sửa cấu hình, tìm, thay, cắt dòng, lưu |
| intermediate/01-operator-text-object | `d c y` với motion và text object `iw i" it ip`, `.` |
| intermediate/02-tim-thay-macro | `:%s`, `:g`, visual block, macro `qa … @a` |
| advanced/01-don-cau-hinh | Một tệp cấu hình 200 dòng cần nhiều kiểu sửa |

**Task 15: `09-permissions-users`** (`sudo: true` ở bộ cần)

| Bộ | Nhiệm vụ xoay quanh |
| --- | --- |
| basic/01-doc-va-dat-quyen | Đọc `ls -l`, `chmod` số và chữ, quyền `x` của thư mục, `umask` |
| basic/02-user-group | `useradd`, `usermod -aG`, `groupadd`, khoá tài khoản, `id`, `/etc/passwd` |
| basic/03-chu-so-huu | `chown`, `chgrp`, đọc được hay không theo user, group, other |
| intermediate/01-thu-muc-chung | setgid, sticky, umask cho nhóm cùng làm; setuid nghĩa là gì |
| advanced/01-sudoers | Cấp đúng một lệnh cho một user qua `/etc/sudoers.d`, kiểm bằng `visudo -c` |

**Task 16: `10-processes`**

| Bộ | Nhiệm vụ xoay quanh |
| --- | --- |
| basic/01-tim-tien-trinh | `ps`, `pgrep`, cây tiến trình, cột CPU/RAM, `/proc/PID` |
| basic/02-tin-hieu | `kill`, `pkill`, TERM, KILL, HUP, STOP/CONT; tiến trình bắt tín hiệu |
| basic/03-nen-va-truoc | `&`, `jobs`, `fg`, `bg`, Ctrl-Z, `nohup`, `disown` |
| intermediate/01-uu-tien-va-fork | `nice`, `renice`, tiến trình con, mồ côi, zombie |
| advanced/01-may-cham | Tìm thủ phạm trong nhiều tiến trình cùng tên, xử lý mà không giết nhầm |

### Task 17: Capstone m02 và chốt phase

m02 "Điều tra log và sửa cấu hình" (`after: 08-editors`): cửa hàng bị một máy cào giá sản phẩm. 6 việc: tìm địa chỉ gọi nhiều nhất trong một khung giờ; liệt kê sản phẩm bị cào;
đếm đơn hàng bị lỗi vì quá tải; tách log theo ngày; sửa tệp cấu hình giới hạn truy cập (chỉ có Vim); viết danh sách chặn đúng định dạng.

- [ ] Các bước như Task 10 của Phase 1: khai báo, viết, `verify_set("m02")`, chạy đủ mọi bộ Phase 2 với ≥4 seed, bộ kiểm track khác, app, review cả nhánh, followups.
