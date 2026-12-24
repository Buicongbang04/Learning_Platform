# Track Linux Phase 1: `linuxkit` container + module 00–05 + capstone m01 — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task (dự án này không dùng subagent-driven-development: mỗi lúc tối đa một subagent). Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Người học mở được phòng tập Linux trong terminal thật, học trọn module 00–05 và làm milestone m01 trên máy bình thường.

**Architecture:** `linuxkit.py` trên máy thật mở một container cho **mỗi nhiệm vụ**, nối terminal của người học vào Bash trong đó.
Lệnh `check`, `hint`… là hàm Bash ghi yêu cầu vào FIFO; tiến trình ngoài đọc, chấm bằng code Python của bộ bài rồi trả lời.
Đáp án sinh theo seed chỉ nằm ở tiến trình ngoài. Lời giải mẫu được gõ qua pty vào đúng đường `play` để tự kiểm.

**Tech Stack:** Python 3.12 (thư viện chuẩn + PyYAML có sẵn), Docker, Debian 12, Bash, pytest.

**Spec:** `docs/superpowers/specs/2026-12-23-linux-track-design.md`

## Global Constraints

- Track `linux`, `status: "active"`, `order: 7`. Nội dung tiếng Việt, giữ thuật ngữ tiếng Anh, đúng `CONTENT_SPEC.md`.
- Không so chuỗi lệnh người học gõ; chấm trạng thái và kết quả. Chậm không bao giờ là trượt.
- Phòng tập không đọc hay ghi thư mục nhà, dịch vụ, đĩa của máy thật; không mount gì từ máy thật; `--network none`; không `--privileged`.
- Bài không cần `sudo` trên máy thật, không cloud, không mạng lúc làm.
- Mỗi module: 5–8 phần `## `, ≥2 mermaid, một bảng tra nhanh, `interview.md` ≥12 câu, 4–6 bộ bài (2–3 Basic, 1–2 Intermediate, 1 Advanced), mỗi bộ 5–8 nhiệm vụ.
- Nhiệm vụ chỉ cần lệnh đã dạy tới module đó. Gợi ý 2–3 mức, mức cuối là lời giải. Báo trượt nói sai ở đâu, không nói cách sửa.
- Không trùng tình huống và sản phẩm nộp với DevOps 01, 02, 04 và FDE 01–04.
- Không sửa `testkit.py`, `mlopskit.py`, `llmkit.py`, `fdekit.py`, `setup/docker-compose.yml`, `app/`, track khác. Không thêm dependency.
- Code không có comment inline. Commit không có Co-Authored-By; chỉ commit, push khi người học cho phép.
- Chỉ dùng Opus. Lệnh nặng chạy với `nice -n 15`. Sau mỗi task: `uv run python -m linuxkit leftovers` phải trống.
- **Bước cuối của mọi task là kiểm duyệt** (yêu cầu của người học ngày 2026-12-23): một subagent Opus chỉ đọc soi phần vừa làm theo spec, plan và Review Focus; kiểm chứng từng ý, sửa ý đúng kèm test, ghi lý do bỏ ý sai. Kiểm duyệt xong thì làm tiếp task sau, không chờ.

## Review Focus

1. Đóng cửa sổ, Ctrl-D hay `kill -9` giữa nhiệm vụ: không còn container, nhiệm vụ đã đạt trước đó vẫn còn, lần sau vào đúng chỗ. (Task 1, 2)
2. Người học `rm -rf ~`, đứng trong thư mục đã xoá, hoặc đổi `PS1`/`PROMPT_COMMAND`: `check`, `redo`, `quit` vẫn chạy. (Task 2)
3. Tệp kết quả của người học thiếu dòng trống cuối, rỗng, là thư mục hay chứa byte lạ: báo sai rõ ràng, không traceback. (Task 2)
4. `results.json` hỏng, hoặc hai phòng tập mở cùng lúc: không mất kết quả đã có. (Task 2)
5. Tên tệp có dấu cách, dấu tiếng Việt, hay bắt đầu bằng `-`: dựng cảnh và chấm vẫn đúng. (Task 1 cho `put`/`read`; Task 9 đưa vào bài)

## Đã thử trước khi viết plan (Docker 29.10.2, máy này)

- Debian 12 với kho `snapshot.debian.org` chốt ngày: dựng 58 giây, image 267 MB (chưa có đủ công cụ), mở phòng 0,18 giây.
- `docker run -i --rm --init` với tiến trình chính là `cat` chờ stdin: khi tiến trình ngoài bị SIGHUP, SIGKILL, hay cả nhóm bị kill -9, container tự biến mất trong 2 giây.
- `docker exec -it` chạy được trong pty; FIFO chuyển được `pwd`, `alias -p`, `declare -p`. Dấu `ESC ]133;A BEL` trong `PROMPT_COMMAND` báo dấu nhắc đã hiện mà người dùng không thấy.
- tmpfs của Docker mặc định cấm chạy tệp, phải ghi rõ `exec`. `sudo` cần dòng hosts cho tên máy. `docker cp` không dùng cho tmpfs; chép tệp bằng `tar` qua `docker exec`.

## Bổ sung nhỏ so với spec

- `linuxkit play` không kèm tên bài mở phòng tự do có dữ liệu mẫu, dùng cho các lệnh "gõ thử" trong lý thuyết.
- Kho `apt` nhỏ trong image để lại Phase 3, vì chỉ module 11 dùng.

## Cấu trúc tệp

| Tệp | Trách nhiệm |
| --- | --- |
| `linuxkit.py` | Phòng tập, vòng chơi, kết quả, ôn lại, tự kiểm lời giải, CLI |
| `setup/linux/Dockerfile`, `agent.sh`, `lab.bashrc` | Image; tiến trình chính của container; lệnh trong phòng tập |
| `tests/test_linuxkit.py` | Test `linuxkit` |
| `tests/test_linux_track.py` | Validator nội dung track |
| `tracks/linux/track.json`, `README.md` | Khai báo và tổng quan; chỉ liệt kê module đã có |
| `tracks/linux/modules/<id>/exercises/<level>/<slug>/` | `README.md`, `missions.yaml`, `scene.py`, `tests/test_missions.py` |
| `tracks/linux/modules/<id>/solutions/<level>/<slug>/` | `solution.yaml`, `SOLUTION.md` |
| `tracks/linux/capstone/` | `README.md`, `milestones/m01-*.md`, `missions/m01/`, `solutions/m01/` |

---

### Task 1: Phòng tập container

**Files:** Create `linuxkit.py`, `setup/linux/{Dockerfile,agent.sh,lab.bashrc}`, `tests/test_linuxkit.py`. Modify `.gitignore` (thêm `.linux-lab/`).

**Interfaces — Produces:**

```python
class LabError(Exception): ...
class Shell:                       # trạng thái Bash lúc gõ lệnh trong phòng
    cwd: str
    env: dict[str, str]            # biến đã export
    vars: dict[str, str]
    aliases: dict[str, str]
    functions: set[str]
class Room:                        # context manager
    def __init__(self, sudo: bool = False): ...
    def run(self, script: str, user: str = "root", check: bool = True) -> str
    def put(self, files: dict[str, str | bytes], owner: str = "hoc", mode: int = 0o644) -> None
    def read(self, path: str) -> str        # LabError nếu thiếu, là thư mục, hay không phải UTF-8
    def exists(self, path: str) -> bool
    def shell_argv(self) -> list[str]       # lệnh docker exec -it để nối terminal
    def request(self) -> tuple[str, Shell]  # chờ một lệnh trong phòng: task|check|hint|redo|skip|quit
    def reply(self, text: str) -> None
    def close(self) -> None
def image_tag() -> str             # linuxkit:<12 ký tự hash nội dung setup/linux>
def ensure_image() -> None
def leftovers() -> list[str]       # container nhãn linuxkit.pid có tiến trình chủ đã chết
def clean() -> list[str]
```

Đường dẫn tương đối trong `put`/`read`/`exists` tính từ `/home/hoc`. Đường dẫn luôn truyền làm tham số, không ghép vào chuỗi shell.

Tham số `docker run`: `-i --rm --init --hostname lab --add-host lab:127.0.1.1 --network none --memory 512m --pids-limit 256
--tmpfs /home/hoc:rw,exec,nosuid,nodev,size=64m,uid=1000,gid=1000,mode=755`, nhãn `linuxkit.pid=<pid>`.

Image: `FROM debian:12` ghim digest, kho `snapshot.debian.org` chốt `20261201T000000Z`, bỏ luật dpkg chặn trang `man` rồi cài lại
gói gốc. Gói: `man-db manpages less sudo vim nano tmux bash-completion jq strace lsof tree file procps psmisc xz-utils zip unzip bzip2`.

- [ ] **Step 1: Viết test**, đánh dấu skip kèm lệnh cài khi không có Docker:

```python
def test_room_basics(room):
    assert room.run("id -un", user="hoc").strip() == "hoc"
    room.put({"a b/-dấu.txt": "x\n"})
    assert room.read("a b/-dấu.txt") == "x\n"
    assert room.exists("a b") and not room.exists("khong-co")
    assert room.run("man ls | head -3", user="hoc").startswith("LS(1)")

def test_room_isolated(room):      # không mount từ máy thật, chỉ có lo, không privileged
def test_home_is_limited(room):    # ghi 80 MB vào ~ thì "No space left on device"
def test_sudo_only_when_enabled(): # Room() từ chối sudo -n; Room(sudo=True) trả "root", stderr trống
def test_lab_commands_are_free():  # task check hint redo skip quit không trùng lệnh nào trong image
def test_request_carries_shell_state(room):  # qua pty: export X=5; alias gg='ls -l'; cd /tmp; check
def test_read_rejects_directory_and_binary(room):  # LabError, thông điệp có tên tệp
@pytest.mark.parametrize("sig", [signal.SIGHUP, signal.SIGKILL])
def test_room_dies_with_owner(sig):  # tiến trình con mở Room rồi bị kill; sau ≤5 s container biến mất
def test_leftovers_ignores_live_rooms(room):
```

- [ ] **Step 2:** `uv run pytest tests/test_linuxkit.py -q` → FAIL vì chưa có `linuxkit`.
- [ ] **Step 3:** Viết image và `Room`. `lab.bashrc` nối vào `/etc/bash.bashrc` để shell con và `sudo -i` cũng có lệnh phòng tập.
- [ ] **Step 4:** Chạy lại → PASS. `docker ps -a --filter label=linuxkit.pid` trống.
- [ ] **Step 5:** Commit "Linux: phòng tập container".

### Task 2: Vòng chơi và bộ bài mẫu `01/basic/01`

**Files:** Modify `linuxkit.py`, `tests/test_linuxkit.py`. Create bộ `tracks/linux/modules/01-files-navigation/{exercises,solutions}/basic/01-tao-va-don-thu-muc/`.

**Interfaces — Produces:**

```python
class Miss(Exception): ...         # scene ném khi chưa đạt; nội dung là câu báo cho người học
@dataclass
class Mission:
    id: str; task: str; hints: list[str]; solution: list[str | dict]; setup: Callable; check: Callable; sudo: bool
@dataclass
class MissionSet:
    key: str; title: str; missions: list[Mission]      # key "01/basic/01" hoặc "m01"
def load_set(key: str) -> MissionSet                   # nhận "01/basic/01" và "m01"; sai thì LabError kèm bài gần đúng
def play(missions: list[tuple[str, Mission]], results: Results, start: int = 0, seed: int | None = None) -> None
class Results:                                         # .linux-lab/results.json, đổi chỗ bằng LINUXKIT_HOME
    def record(self, set_key: str, mission_id: str, outcome: str, seconds: float) -> None
    def passed(self, set_key: str) -> set[str]
def expect_text(room: Room, path: str, expected: str) -> None   # ném Miss: thiếu tệp, là thư mục, rỗng, hay dòng N khác
def verify_set(key: str, seeds: Iterable[int] = (1, 2, 3)) -> list[str]   # lỗi; rỗng là đạt
```

`outcome`: `clean` (đạt không gợi ý), `hinted`, `revealed` (đã xem lời giải), `failed`, `skipped`.
Chỉ `clean` và `hinted` tính là đạt. `failed` ghi mỗi lần `check` trượt.

**Định dạng bộ bài.** `<<tên>>` lấy từ facts mà `setup` trả về; dùng ngoặc này để không đụng `{a,b}` và `$x` của Bash:

```yaml
title: Tạo và dọn thư mục
sudo: false
missions:
  - id: cay-du-an
    task: "Tạo thư mục <<du_an>>/src và <<du_an>>/docs."
    hints: ["mkdir có tuỳ chọn tạo luôn thư mục cha.", "Đọc `man mkdir`, tìm tuỳ chọn -p."]
```

```python
def setup_cay_du_an(room, rng) -> dict: ...
def check_cay_du_an(room, facts, shell) -> None: ...
```

```yaml
cay-du-an:
  type: ["mkdir -p <<du_an>>/{src,docs}"]
  note: "-p tạo cả thư mục cha."
```

Mỗi mục trong `type` là một dòng kèm Enter; `{raw: "..."}` gửi phím thô. `check` của scene chỉ đọc, không đổi trạng thái phòng.
Mức gợi ý cuối do `linuxkit` tự lấy từ `solution.yaml`. Capstone không có `hints`, `hint` trả "Milestone không có gợi ý".

**Hành vi vòng chơi:** đạt hoặc `skip` thì đóng phòng, in kết quả, mở nhiệm vụ sau trong phòng mới; `redo` mở phòng mới với
seed mới; `quit`, `exit`, Ctrl-D đều lưu và thoát. Vào lại bộ đang dở thì bắt đầu ở nhiệm vụ đầu tiên chưa đạt; bộ đã đạt hết thì chơi từ
đầu. Scene lỗi thì báo "Lỗi của bộ bài", không tính trượt.

**Bộ mẫu:** 6 nhiệm vụ: tạo cây nhiều tầng; tạo loạt tệp bằng brace; chép cả thư mục; đổi tên tệp có dấu cách; xoá
đúng nhóm tệp, giữ nhóm còn lại; `cd` tới một thư mục sâu (chấm bằng `shell.cwd`).

- [ ] **Step 1: Viết test** (dùng một bộ bài nhỏ trong `tmp_path`, và chạy CLI thật qua pty):

```python
def test_same_seed_same_scene():
def test_play_pass_fail_redo_skip_quit():      # chuỗi đủ sáu lệnh; kết quả lưu đúng outcome
def test_resume_at_first_unpassed():
def test_ctrl_d_saves_and_leaves_no_container():
def test_kill_mid_mission_keeps_earlier_passes():
def test_check_survives_deleted_home_and_custom_prompt():  # rm -rf ~/* ; cd vào thư mục rồi xoá; PS1= ; unset PROMPT_COMMAND
def test_expect_text_messages():               # thiếu tệp, thư mục, rỗng, byte lạ, thiếu newline cuối (vẫn đạt), dòng đảo
def test_revealed_is_not_passed():
def test_broken_results_file_is_set_aside():   # đổi tên thành results.json.hong-<thời điểm>, báo, chạy tiếp
def test_two_writers_keep_both_results():      # khoá fcntl quanh đọc–sửa–ghi, ghi bằng os.replace
def test_verify_set_catches_bad_set():         # bộ đạt sẵn khi chưa làm gì, và bộ có lời giải sai, đều bị báo
def test_sample_set(): assert linuxkit.verify_set("01/basic/01") == []
```

- [ ] **Step 2:** Chạy → FAIL.
- [ ] **Step 3:** Viết phần chơi. `verify_set` chạy chính `play` trong pty, với mỗi nhiệm vụ: chờ dấu nhắc, gõ `check` (phải trượt), gõ
  lời giải, gõ `check` (phải đạt). CLI: `doctor`, `prepare`, `play [bài]`, `leftovers`, `clean`. `doctor` báo Docker, RAM, đĩa trống; KVM ghi
  "cần từ module 11", thiếu cũng không lỗi. `play` tự dựng image nếu chưa có.
- [ ] **Step 4:** Chạy → PASS; `leftovers` trống.
- [ ] **Step 5:** Commit "Linux: vòng chơi và bộ bài mẫu".
- [ ] **Step 6: Người học chơi thử khi tiện** (không chặn các task sau) `uv run python -m linuxkit play 01/basic/01` và cho nhận xét về cách ra đề, câu báo, gợi ý, độ khó.
  Mọi thay đổi định dạng `missions.yaml` phải chốt ở đây.

### Task 3: Nối với app, ôn lại, thống kê, validator

**Files:** Modify `linuxkit.py`, `tests/test_linuxkit.py`, `CONTENT_SPEC.md` (thêm `## Track Linux`). Create `tests/test_linux_track.py`,
`tracks/linux/track.json`, `tracks/linux/README.md`, và `README.md` + `tests/test_missions.py` + `SOLUTION.md` của bộ mẫu.

**Interfaces — Produces:**

```python
def check_set(test_file: str) -> None        # gọi trong tests/test_missions.py của mọi bộ bài
def next_due(outcome: str, interval: int | None, today: date) -> tuple[int, date | None]
def review_queue(results: Results, today: date, limit: int = 10) -> list[tuple[str, Mission]]
```

`tests/test_missions.py` của mọi bộ giống hệt nhau:

```python
from linuxkit import check_set


def test_missions():
    check_set(__file__)
```

- [ ] **Step 1: Viết test**

```python
@pytest.mark.parametrize("outcome,interval,expected", [
    ("clean", None, 1), ("clean", 1, 3), ("clean", 3, 7), ("clean", 7, 21), ("clean", 21, None),
    ("hinted", 7, 7), ("hinted", None, 1), ("failed", 21, 1), ("revealed", 7, 1),
])
def test_next_due(outcome, interval, expected): ...
def test_review_queue_order_and_limit():       # hay sai trước, rồi quá hạn lâu nhất, tối đa 10, chỉ bài đã làm
def test_failed_review_keeps_set_passed():
def test_check_set_lists_missing_missions():   # in id còn thiếu và lệnh play để làm tiếp
def test_check_set_never_starts_docker():      # khi không có SOLUTION=1
def test_stats_output():                       # bộ đã đạt, 5 nhiệm vụ hay sai nhất, thời gian lần đầu và lần gần nhất
```

- [ ] **Step 2:** Chạy → FAIL. **Step 3:** Cài đặt; thêm CLI `review`, `stats`. `SOLUTION=1` thì `check_set` gọi `verify_set`.
  Trong một lượt chơi, nhiều lần `check` trượt rồi đạt được tính lịch ôn là `failed`, nhưng bộ bài vẫn ghi nhận đã đạt.
- [ ] **Step 4: Validator** `tests/test_linux_track.py`, nhập các hàm dùng chung từ `tests/test_fde_track.py` (`h2_titles`,
  `split_frontmatter`, `check_module_readme`, `check_interview`, `check_exercise`, `check_milestone_doc`), thêm kiểm riêng:
  số bộ bài theo mức; 5–8 nhiệm vụ; mỗi id có `setup_`, `check_`, lời giải, 1–2 gợi ý (cộng lời giải là 2–3 mức); id không trùng; mọi `<<tên>>` có trong facts;
  `test_missions.py` đúng nguyên mẫu; frontmatter `run` có đúng lệnh `play` của bộ; README module có phần chứa "Bảng tra nhanh"; không còn module chưa khai báo.
  Mỗi luật có một test với ví dụ sai.
- [ ] **Step 5:** `uv run pytest tests/test_linuxkit.py tests/test_linux_track.py tests/test_fde_track.py -q` → PASS (module 01 chưa đủ bộ bài thì
  để ngoài `READY_MODULES`; mỗi task sau thêm một module vào danh sách này). Mở app, xem bộ mẫu hiện đúng, bấm Run tests khi chưa đạt và đã đạt.
- [ ] **Step 6:** Commit "Linux: nối app, ôn lại, validator".

### Task 4–9: Nội dung module

Mỗi module là một task, cùng các bước:

- [ ] **Step 1:** Thêm id vào `READY_MODULES` và `track.json`; validator → FAIL.
- [ ] **Step 2:** Viết `README.md`, `interview.md`. Mỗi phần lý thuyết kết bằng vài lệnh gõ thử trong phòng tự do; mọi lệnh và kết quả in trong bài đều phải chạy thật trong phòng.
- [ ] **Step 3:** Viết từng bộ bài theo bảng dưới, mỗi bộ chạy `SOLUTION=1 uv run pytest <bộ> -q` → PASS.
- [ ] **Step 4:** Thử tay ít nhất một cách giải khác lời giải mẫu cho mỗi bộ, để chắc không chấm sai người làm đúng. Ghi cách đã thử vào `SOLUTION.md`.
- [ ] **Step 5:** `SOLUTION=1 nice -n 15 uv run pytest tracks/linux/modules/<id> tests/test_linux_track.py -q` → PASS; `leftovers` trống.
- [ ] **Step 6:** Commit "Linux: module NN …", rồi kiểm duyệt.

**Task 4: `01-files-navigation`** (đã có bộ basic/01)

| Bộ | Nhiệm vụ xoay quanh |
| --- | --- |
| basic/02-tim-duong | Đường dẫn tuyệt đối, tương đối, `..`, `-`, `~`; đọc `ls -la`, sắp theo giờ và cỡ; tệp ẩn |
| basic/03-glob-va-brace | `*`, `?`, `[...]`, brace; chọn đúng nhóm tệp để chép, chuyển, xoá |
| intermediate/01-lien-ket | Soft link, hard link, link gãy, link tương đối, đổi đích link, inode chung |
| advanced/01-don-kho-anh | Kho ảnh lẫn lộn tên có dấu cách, tên bắt đầu bằng `-`; chỉ nêu cấu trúc cuối cần có |

**Task 5: `00-introduction`**

| Bộ | Nhiệm vụ xoay quanh |
| --- | --- |
| basic/01-buoc-dau | `pwd`, `ls`, `cat`, `echo`, ghi một kết quả ra tệp; dùng `check`, `hint`, `redo` |
| basic/02-may-nay-la-gi | Đọc `/etc/os-release`, `uname`, `whoami`, `hostname`, shell đang dùng; ghi câu trả lời vào tệp |
| intermediate/01-doc-loi | Lệnh gõ sai được đặt sẵn: command not found, permission denied, no such file; sửa cho chạy được |
| advanced/01-tu-xoay-so | Chỉ nêu kết quả; phải tự tra `--help` cho lệnh chưa gặp |

**Task 6: `02-shell-essentials`** (bộ dùng `sudo` bật `sudo: true`)

| Bộ | Nhiệm vụ xoay quanh |
| --- | --- |
| basic/01-bien-va-quoting | `export`, biến shell và biến môi trường, nháy đơn/kép, `$(...)`, thoát ký tự |
| basic/02-tu-tra-cuu | `man`, `help`, `apropos`, `type`, `--help`; tìm tuỳ chọn đúng cho việc được giao |
| basic/03-path | Chương trình không chạy vì `PATH`; hai bản cùng tên; thứ tự tìm |
| intermediate/01-bashrc | `.bashrc`, `.profile`, `source`; chấm bằng cách mở shell mới |
| intermediate/02-sudo | `sudo`, `sudo -u`, sửa tệp của root, vì sao `sudo echo > tệp` hỏng |
| advanced/01-moi-truong-hong | Môi trường shell người cũ để lại bị hỏng nhiều chỗ, seed chọn chỗ hỏng |

**Task 7: `03-keyboard-speed`**

| Bộ | Nhiệm vụ xoay quanh |
| --- | --- |
| basic/01-sua-dong-lenh | Dòng lệnh dài sai một chỗ nằm sẵn trong lịch sử; Ctrl-A/E/W/U/K/Y, Alt-B/F |
| basic/02-lich-su | Ctrl-R, `!!`, `!$`, `^a^b`, `history`; lịch sử mẫu 200 dòng theo seed |
| basic/03-completion | Tên tệp dài khó gõ, `Tab`, `Tab Tab`, completion cho lệnh |
| intermediate/01-alias-function | Alias, function có tham số, lưu vào `.bashrc`; chấm bằng shell mới |
| advanced/01-bo-do-nghe | Tự dựng bộ alias, function cho một ngày làm việc; chấm bằng việc chúng làm được |

Lời giải mẫu gửi phím thô thật. `SOLUTION.md` ghi số phím của lời giải để so, không dùng để chấm.

**Task 8: `04-redirects-pipes`**

| Bộ | Nhiệm vụ xoay quanh |
| --- | --- |
| basic/01-chuyen-huong | `>`, `>>`, `<`, `2>`, `2>&1`, `/dev/null`; thứ tự redirect |
| basic/02-pipe | Nối `sort`, `uniq`, `head`, `wc` ở mức cơ bản; exit code, `pipefail` |
| basic/03-tee-heredoc | `tee`, `tee -a`, here-doc có và không nội suy, here-string |
| intermediate/01-process-substitution | `diff <(...) <(...)`, `comm`, tách stdout và stderr thành hai luồng xử lý |
| advanced/01-chuong-trinh-on-ao | Chương trình in lẫn dữ liệu, cảnh báo, lỗi; lấy đúng từng phần trong một lần chạy |

**Task 9: `05-find-archive`**

| Bộ | Nhiệm vụ xoay quanh |
| --- | --- |
| basic/01-find | Theo tên, loại, cỡ, thời gian; `-maxdepth`, `!`, `-o` |
| basic/02-tar-gzip | Tạo, liệt kê, giải nén một phần; `gzip`, `xz`, `zip`; `-C` |
| basic/03-xargs | `-exec … +`, `xargs -0`, tên có dấu cách, xuống dòng, bắt đầu bằng `-` |
| intermediate/01-doi-ten-hang-loat | Đổi tên hàng trăm tệp theo quy luật, không đè tệp trùng tên |
| advanced/01-luu-tru-ban-ghi | Gom bản ghi cũ theo tháng, nén, kiểm gói mở được rồi mới xoá bản gốc |

### Task 10: Capstone m01 và chốt phase

**Files:** Create `tracks/linux/capstone/README.md`, `milestones/m01-don-du-an.md`, `missions/m01/{missions.yaml,scene.py}`,
`solutions/m01/{solution.yaml,SOLUTION.md}`. Modify `track.json`, `README.md` gốc (bảng track, mục `linuxkit`).

- [ ] **Step 1:** Thêm m01 (`after: 05-find-archive`) vào `track.json`; validator → FAIL.
- [ ] **Step 2:** Viết m01: thư mục dự án web shop người cũ để lại, 6 việc: dựng lại cây thư mục; đổi tên hàng loạt; gỡ bản trùng; sửa link
  gãy; lưu trữ log cũ; đóng gói bàn giao kèm danh sách tệp. Không gợi ý. Đạt thì in lời nhắc tự đánh dấu trong app.
- [ ] **Step 3:** `test_m01` gọi `verify_set("m01")` → PASS.
- [ ] **Step 4: Chạy đủ:** `SOLUTION=1 nice -n 15 uv run pytest tests/test_linuxkit.py tests/test_linux_track.py tracks/linux -q`; không có `SOLUTION`,
  với `LINUXKIT_HOME` trống, mọi bộ phải FAIL và không ERROR; các validator track khác; test và build của app.
- [ ] **Step 5:** Một subagent Opus chỉ đọc review cả nhánh theo spec và Review Focus; kiểm chứng từng ý rồi sửa.
- [ ] **Step 6:** Ghi việc còn lại vào `docs/superpowers/plans/2026-12-23-linux-phase1-followups.md`. Báo và hỏi quyền push, mở PR.
