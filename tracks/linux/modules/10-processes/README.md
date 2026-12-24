# Tiến trình

Mỗi chương trình đang chạy là một **tiến trình** (process). Khi máy chậm, một dịch vụ treo hay một lệnh không chịu dừng, câu trả lời luôn bắt đầu bằng: cái gì đang chạy, ai gọi nó, nó đang chờ gì.

Mở phòng tự do bằng `uv run python -m linuxkit play` và gõ theo các ví dụ. Dấu … trong kết quả là phần sẽ khác trên máy bạn: PID, hoặc thông báo của Bash khi một việc nền kết thúc.

Sau module này bạn làm được:

- Tìm đúng tiến trình theo tên, theo mức CPU hay RAM, theo tệp hoặc cổng nó đang giữ.
- Dừng, tạm dừng, nạp lại một chương trình bằng tín hiệu phù hợp.
- Chạy việc dài ở nền và giữ nó sống sau khi đóng terminal.
- Giải thích zombie và tiến trình mồ côi là gì, khi nào đáng lo.

## 1. Một tiến trình gồm những gì

| Thông tin | Nghĩa |
| --- | --- |
| PID | Số của tiến trình |
| PPID | PID của tiến trình cha, thứ đã tạo ra nó |
| User | Quyết định nó được đọc, ghi, gửi tín hiệu cho ai |
| Trạng thái | Đang chạy, đang ngủ, bị dừng… |
| Tệp đang mở | Gồm cả ba đường 0, 1, 2 và kết nối mạng |
| Môi trường, thư mục hiện tại | Nhận từ cha lúc được tạo |

Mọi tiến trình đều sinh ra từ một tiến trình khác. Shell chạy lệnh bằng hai bước: **fork** tạo một bản sao của chính nó, rồi bản sao **exec** để biến thành chương trình cần chạy.

```mermaid
sequenceDiagram
    participant S as bash (PID 100)
    participant C as con (PID 101)
    S->>C: fork: tạo bản sao
    C->>C: exec ls: thành ls
    S->>S: wait: chờ con
    C-->>S: kết thúc, exit code 0
    S->>S: in dấu nhắc
```

Đó là lý do `cd` hay `export` chạy trong script không ảnh hưởng shell của bạn: chúng chỉ đổi tiến trình con.

Cột `STAT` của `ps`:

| Chữ | Trạng thái |
| --- | --- |
| `R` | Đang chạy hoặc chờ tới lượt CPU |
| `S` | Ngủ, chờ một việc nào đó (bình thường) |
| `D` | Chờ đĩa hoặc thiết bị, không ngắt được |
| `T` | Bị tạm dừng |
| `Z` | Zombie: đã chết, cha chưa đọc exit code |

Mọi thông tin này nằm ở `/proc/PID/`, dạng tệp đọc được bằng `cat`:

```console
$ sleep 500 &
[1] …
$ cat /proc/$!/comm
sleep
$ grep State /proc/$!/status
State:	S (sleeping)
$ tr '\0' ' ' < /proc/$!/cmdline; echo
sleep 500 
$ kill $!
…
```

`$!` là PID của việc nền vừa chạy, `$$` là PID của chính shell.

## 2. Tìm tiến trình

| Muốn | Gõ |
| --- | --- |
| Mọi tiến trình | `ps aux` hoặc `ps -ef` |
| Dạng cây | `pstree -p`, `ps -ef --forest` |
| PID theo tên | `pgrep -x nginx` |
| Kèm dòng lệnh | `pgrep -a nginx` |
| So với cả dòng lệnh | `pgrep -f 'app.py --port 80'` |
| Chọn cột, chọn cách xếp | `ps -eo pid,ppid,%cpu,rss,comm --sort=-rss` |
| Xem trực tiếp | `top` (`P` theo CPU, `M` theo RAM, `k` gửi tín hiệu, `q` thoát) |

```console
$ sleep 600 & sleep 700 &
[…] …
[…] …
$ pgrep -a sleep
… sleep 600
… sleep 700
$ pgrep -f 'sleep 7'
…
$ ps -C sleep -o stat,ni,comm
STAT  NI COMMAND
S      0 sleep
S      0 sleep
$ pkill -x sleep
…
```

- `pgrep` không có `-x` khớp cả một phần của tên: `pgrep ssh` trúng cả `sshd` và `ssh-agent`.
- `%CPU` của `ps` là trung bình từ lúc tiến trình bắt đầu. Muốn biết **ngay lúc này** thì nhìn `top`.
- `RSS` là RAM đang chiếm thật (KB). `VSZ` là vùng nhớ đã xin, thường lớn hơn nhiều và ít ý nghĩa.

Hỏi theo tài nguyên:

| Câu hỏi | Gõ |
| --- | --- |
| Tiến trình này mở những tệp nào | `ls -l /proc/PID/fd`, `lsof -p PID` |
| Ai đang mở tệp này | `lsof tệp`, `fuser tệp` |
| Ai đang giữ cổng này | `lsof -nP -i :8080` |

Muốn thấy tệp và cổng của tiến trình người khác thì thêm `sudo`.

## 3. Tín hiệu

`kill` không có nghĩa là giết. Nó **gửi tín hiệu**, và chương trình quyết định làm gì.

| Tín hiệu | Số | Nghĩa thường dùng | Chặn được? |
| --- | --- | --- | --- |
| TERM | 15 | Hãy dừng. Mặc định của `kill` | Có |
| INT | 2 | Ctrl-C | Có |
| HUP | 1 | Terminal đã đóng; với dịch vụ: nạp lại cấu hình | Có |
| KILL | 9 | Kernel xoá ngay | **Không** |
| STOP, CONT | 19, 18 | Tạm dừng, chạy tiếp | STOP: **không** |
| TSTP | 20 | Ctrl-Z | Có |

```console
$ sleep 800 &
[…] …
$ kill -STOP $!
$ ps -o stat= -p $!
T
…
$ kill -CONT $!; ps -o stat= -p $!
S
$ kill $!; sleep 0.2; ps -o stat= -p $! || echo đã dừng
…
đã dừng
```

Thứ tự đúng khi cần dừng một chương trình:

1. `kill PID`. Chương trình lưu dữ liệu, xoá tệp tạm, đóng kết nối.
2. Chờ vài giây, kiểm bằng `ps -p PID`.
3. Vẫn còn thì `kill -9 PID`. Chấp nhận mất phần chưa lưu.

Bạn chỉ gửi được tín hiệu cho tiến trình của mình. Của người khác thì cần `sudo`.

`pkill` gửi theo tên, dùng cùng tuỳ chọn với `pgrep`. Luôn chạy `pgrep -a` với đúng mẫu đó trước.

## 4. Chạy nền và chạy trước

Terminal có một chỗ cho việc **chạy trước** (foreground): nó nhận phím bấm và Ctrl-C. Còn lại là việc **chạy nền** (background).

```mermaid
stateDiagram-v2
    [*] --> Truoc: lệnh
    [*] --> Nen: lệnh &
    Truoc: Chạy trước
    Nen: Chạy nền
    Dung: Đang dừng
    Truoc --> Dung: Ctrl-Z
    Dung --> Nen: bg
    Dung --> Truoc: fg
    Nen --> Truoc: fg
    Truoc --> [*]: xong, hoặc Ctrl-C
```

```console
$ sleep 900 &
[…] …
$ jobs
[1]+  Running                 sleep 900 &
$ kill %sleep
…
```

- `%1` là việc số 1, `%%` là việc gần nhất, `%chữ` là việc có lệnh bắt đầu bằng chữ đó.
- Việc nền vẫn in ra màn hình. Chuyển hướng nó: `lệnh > log 2>&1 &`.
- Việc nền mà đọc bàn phím thì bị dừng lại (`Stopped (tty input)`). Đưa lên trước bằng `fg`.
- `wait` chờ mọi việc nền xong, dùng để chạy song song trong script: `a & b & c & wait`.

**Sống sau khi đóng terminal.** Khi terminal đóng, tiến trình trong đó nhận HUP và thường chết theo. Ba cách tránh:

| Cách | Khi nào |
| --- | --- |
| `nohup lệnh > log 2>&1 &` | Biết trước là việc sẽ dài |
| Ctrl-Z, `bg`, `disown` | Lỡ chạy rồi mới nhớ ra |
| tmux (module 13) | Muốn quay lại xem và gõ tiếp |

Thứ gì cần chạy mãi, tự lên lại khi hỏng hay khi khởi động máy, thì là việc của systemd (module 11), không phải `nohup`.

## 5. Độ ưu tiên, mồ côi, zombie

**nice** từ -20 (giành CPU) tới 19 (nhường). Mặc định 0. Nó chỉ có tác dụng khi nhiều tiến trình tranh nhau CPU.

```console
$ nice -n 15 sleep 950 &
[…] …
$ ps -o ni=,comm= -p $!
 15 sleep
$ renice -n 19 -p $! | cut -d' ' -f4-
old priority 15, new priority 19
$ kill $!
…
```

User thường chỉ tăng được số nice, không giảm lại được. Ổ đĩa có lệnh tương tự là `ionice`.

**Cha chết, con sống.** Dừng cha không tự dừng con. Con thành **mồ côi** và được tiến trình số 1 nhận nuôi. Muốn dừng cả nhà thì gửi cho cả nhóm: `kill -- -PGID`, với PGID lấy từ `ps -o pgid=`.

**Con chết, cha không đọc.** Exit code của con được giữ lại tới khi cha đọc. Trong lúc đó con là **zombie**: không tốn CPU hay RAM, chỉ chiếm một dòng trong bảng tiến trình, và không giết được vì đã chết. Vài zombie thì vô hại. Số lượng tăng dần thì chương trình cha có lỗi: sửa hoặc khởi động lại cha.

## 6. Quy trình khi máy có chuyện

```mermaid
flowchart TD
    A["Triệu chứng"] --> B{"Tài nguyên nào?"}
    B -->|CPU| C["top, ps --sort=-%cpu"]
    B -->|RAM| D["ps --sort=-rss, free -h"]
    B -->|"Tệp, đĩa"| E["lsof tệp, fuser tệp"]
    B -->|Cổng| F["lsof -nP -i :cổng"]
    C & D & E & F --> G["PID: nó là gì, ai gọi nó?<br/>ps -o pid,ppid,etime,args -p PID"]
    G --> H{"Dừng được không?"}
    H -->|có| I["TERM, chờ, rồi mới KILL"]
    H -->|không| J["renice, STOP, hoặc nạp lại"]
```

Hai thói quen:

- **Ghi lại trước khi dừng**: dòng lệnh, tiến trình cha, tệp đang mở, vài dòng log cuối. Dừng xong là mất hết dấu vết.
- **Tìm kẻ khởi động lại.** Dừng mà cứ sống lại thì có thứ đang trông nó: systemd, một script, cron. Dừng thứ đó trước.

`strace -p PID` cho thấy một tiến trình đang gọi gì xuống kernel, tức là đang chờ ở đâu. Dùng khi đã xem log mà vẫn không hiểu.

## 7. Bảng tra nhanh

| Muốn | Gõ |
| --- | --- |
| PID theo đúng tên | `pgrep -x tên` |
| Dòng lệnh, cha, chạy bao lâu | `ps -o pid,ppid,etime,args -p PID` |
| Tốn CPU, tốn RAM nhất | `ps aux --sort=-%cpu \| head`, `--sort=-rss` |
| Cây tiến trình | `pstree -p` |
| Các con của một tiến trình | `pgrep -P PID` |
| Dừng tử tế, dừng hẳn | `kill PID`, `kill -9 PID` |
| Nạp lại cấu hình | `kill -HUP PID` |
| Tạm dừng, chạy tiếp | `kill -STOP PID`, `kill -CONT PID` |
| Dừng theo dòng lệnh | `pgrep -af mẫu`, rồi `pkill -f mẫu` |
| Dừng cả nhóm | `kill -- -PGID` |
| Chạy nền, xem, kéo lên trước | `lệnh &`, `jobs -l`, `fg %1` |
| Lỡ chạy trước | Ctrl-Z, `bg` |
| Sống sau khi đóng terminal | `nohup lệnh > log 2>&1 &` |
| Chờ mọi việc nền | `wait` |
| Nhường CPU | `nice -n 15 lệnh`, `renice -n 15 -p PID` |
| Ai mở tệp, ai giữ cổng | `lsof tệp`, `lsof -nP -i :8080` |
| Tệp một tiến trình đang mở | `ls -l /proc/PID/fd` |

## 8. Tài liệu tham khảo

- [Bash Reference Manual: Job Control](https://www.gnu.org/software/bash/manual/html_node/Job-Control.html).
- [Linux man-pages: signal(7)](https://man7.org/linux/man-pages/man7/signal.7.html), [proc(5)](https://man7.org/linux/man-pages/man5/proc.5.html), [credentials(7)](https://man7.org/linux/man-pages/man7/credentials.7.html).
- [Greg's Wiki: ProcessManagement](https://mywiki.wooledge.org/ProcessManagement).
- Trong phòng tập: `man ps`, `man pgrep`, `man 7 signal`, `man lsof`.
- Dừng dịch vụ có hạn giờ và đọc số liệu hiệu năng trên máy chủ: [DevOps module 01](../../../devops/modules/01-linux-terminal/README.md).
