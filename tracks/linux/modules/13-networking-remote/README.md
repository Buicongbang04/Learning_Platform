# Mạng và làm việc từ xa

Máy chủ gần như luôn ở xa bạn. Module này dạy ba việc: hiểu gói tin đi đường nào, làm việc trên máy khác như trên máy mình, và khi mạng hỏng thì tìm ra chỗ hỏng thay vì đoán.

Mở phòng tự do bằng `uv run python -m linuxkit play --vm`. Các "máy khác" trong bài đều được giả lập trong cùng máy ảo bằng **network namespace**: mỗi namespace có card mạng, địa chỉ, bảng đường đi và tường lửa riêng, y như một máy riêng. Chúng biến mất khi máy ảo khởi động lại, nên trong module này đừng `reboot`: bộ chấm tự thử việc đó. Dán các dòng này để có một máy tên `kho` nối với bạn (dòng đầu chỉ để kernel bớt in thông báo ra màn hình):

```console
$ sudo dmesg -n 1
$ sudo ip netns add kho
$ sudo ip link add lan0 type veth peer name eth0 netns kho
$ sudo ip addr add 10.20.0.5/24 dev lan0; sudo ip link set lan0 up
$ sudo ip -n kho addr add 10.20.0.20/24 dev eth0; sudo ip -n kho link set eth0 up; sudo ip -n kho link set lo up
```

`sudo ip netns exec kho LỆNH` chạy một lệnh "trên máy kho". Máy thật không cần bước này. Dấu … trong kết quả là phần sẽ khác trên máy bạn.

Sau module này bạn làm được:

- Đọc và đặt địa chỉ, đường đi, tên máy.
- Vào máy khác bằng khoá, chép tệp, mở đường hầm.
- Giữ việc chạy tiếp khi mất kết nối.
- Mở đúng cổng cần mở.
- Tìm chỗ hỏng theo từng tầng.

## 1. Địa chỉ và đường đi

### Các tầng

Bộ giao thức TCP/IP chia việc gửi dữ liệu thành bốn tầng. Mỗi tầng chỉ lo việc của mình và gói dữ liệu của tầng trên vào bên trong. Tìm lỗi mạng là đi từ dưới lên:

| Tầng | Lo việc | Địa chỉ | Xem bằng |
| --- | --- | --- | --- |
| Ứng dụng: HTTP, SSH, DNS | Nội dung | Tên máy, URL | `curl`, `dig` |
| Vận chuyển: TCP, UDP | Tới đúng chương trình | Cổng | `ss`, `nc` |
| Mạng: IP, ICMP | Tới đúng máy, qua nhiều mạng | IP | `ip route`, `ping`, `traceroute` |
| Liên kết: Ethernet, Wi-Fi | Tới máy kế bên | MAC | `ip link`, `ip neigh` |

**TCP** mở kết nối trước, đánh số từng phần, gửi lại phần mất: web, SSH, cơ sở dữ liệu. **UDP** gửi đi rồi thôi, không báo mất: DNS, DHCP, gọi video. Vì vậy thử cổng UDP từ xa không chắc chắn: `nc -vzu` in `succeeded!` cả khi cổng mở lẫn khi gói bị chặn, chỉ cổng đóng mới lộ ra. Muốn chắc thì xem `ss -uln` trên chính máy đó.

### Địa chỉ

Một **card mạng** (interface) có hai loại địa chỉ:

- **MAC** (`52:54:00:ab:…`) gắn với card, chỉ dùng trong cùng một mạng.
- **IP** (`10.20.0.5`) do người đặt, dùng để đi khắp nơi.

**ARP** hỏi cả mạng "ai giữ IP này?" để lấy MAC, và `ip neigh` là bảng ghi lại. Chiều ngược lại, từ MAC xin IP, ngày trước là RARP, nay là DHCP.

```console
$ ip -br addr
lo               UNKNOWN        127.0.0.1/8 ::1/128 
lan0@if2         UP             10.20.0.5/24 fe80::…/64 
$ ping -c 1 10.20.0.20 | head -2
PING 10.20.0.20 (10.20.0.20) 56(84) bytes of data.
64 bytes from 10.20.0.20: icmp_seq=1 ttl=64 time=… ms
$ ip neigh
10.20.0.20 dev lan0 lladdr … REACHABLE 
```

`/24` nghĩa là 24 bit đầu là phần mạng, phần còn lại là số máy. Hai địa chỉ có cùng phần mạng thì gửi thẳng cho nhau được.

| Viết | Các địa chỉ cùng mạng với `10.20.0.5` | Số địa chỉ |
| --- | --- | --- |
| `/24` | `10.20.0.0` – `10.20.0.255` | 256 |
| `/26` | `10.20.0.0` – `10.20.0.63` | 64 |
| `/22` | `10.20.0.0` – `10.20.3.255` | 1024 |
| `/32` | Chỉ mình nó | 1 |

Địa chỉ đầu là tên của mạng, địa chỉ cuối để gửi cho mọi máy (broadcast): không đặt cho máy nào.

| Dải | Dùng cho |
| --- | --- |
| `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16` | Mạng riêng, không đi ra Internet |
| `127.0.0.0/8` | Chính máy này |
| `169.254.0.0/16` | Máy có thể tự đặt khi không xin được địa chỉ |

**IPv6** dài hơn (`2001:db8::20`), viết `::` thay cho một dãy số 0. `fe80::…` là địa chỉ chỉ dùng trong một mạng, card nào cũng tự có. `ping -6`, `ip -6 route` làm việc với nó.

### Gói tin đi đường nào

```mermaid
flowchart LR
    A["Gói tin tới<br/>10.30.0.80"] --> B{"Cùng mạng với<br/>card nào không?"}
    B -->|có| C["Hỏi MAC,<br/>gửi thẳng"]
    B -->|không| D{"Có đường riêng<br/>cho mạng đó?"}
    D -->|có| E["Gửi cho router<br/>của đường đó"]
    D -->|không| F["Gửi cho gateway<br/>mặc định"]
```

```console
$ sudo ip route add default via 10.20.0.20
$ ip route
default via 10.20.0.20 dev lan0 
10.20.0.0/24 dev lan0 proto kernel scope link src 10.20.0.5 
$ ip route get 10.20.0.20 | head -1
10.20.0.20 dev lan0 src 10.20.0.5 uid 1000 
$ ip route get 8.8.8.8 | head -1
8.8.8.8 via 10.20.0.20 dev lan0 src 10.20.0.5 uid 1000 
```

Có chữ `via` là đi qua router. Nhiều dòng cùng khớp thì **mạng hẹp nhất thắng**: `/24` hơn `/16`, và đường mặc định (`/0`) luôn sau cùng.

| Muốn | Gõ |
| --- | --- |
| Đặt, bỏ địa chỉ | `sudo ip addr add 10.20.0.5/24 dev lan0`, `ip addr del …` |
| Bật, tắt card | `sudo ip link set lan0 up`, `down` |
| Thêm, bỏ đường | `sudo ip route add 10.30.0.0/24 via 10.20.0.1`, `ip route del …` |
| Đổi gateway | `sudo ip route replace default via 10.20.0.1` |

Tắt card thì các đường đi qua nó mất theo. Bật lại phải thêm lại.

Mọi thứ gõ bằng `ip` đều mất khi khởi động lại. Cấu hình lâu dài nằm ở một trong các nơi sau, tuỳ bản Linux:

| Nơi | Ở đâu gặp |
| --- | --- |
| `/etc/systemd/network/*.network` | systemd-networkd: máy chủ gọn, phòng tập này |
| `/etc/netplan/*.yaml` | Ubuntu Server; `sudo netplan try` tự quay lại nếu bạn mất liên lạc |
| `/etc/network/interfaces` | Debian cài kiểu truyền thống |
| `nmcli`, `nmtui` | NetworkManager: máy để bàn, RHEL, Fedora |

### DHCP: xin địa chỉ thay vì tự đặt

Máy để bàn, điện thoại và phần lớn máy trên cloud không có địa chỉ đặt tay. Lúc bật lên, máy gọi cả mạng để tìm máy chủ **DHCP** và được cho **mượn** một địa chỉ có thời hạn (lease), kèm mặt nạ, gateway và máy chủ DNS. Máy tự xin gia hạn khi hết nửa thời hạn.

| Việc | Cách |
| --- | --- |
| Bật DHCP với systemd-networkd | `DHCP=yes` trong phần `[Network]` |
| Xem địa chỉ có phải do DHCP cấp | `ip addr`: có chữ `dynamic` và `valid_lft` đếm lùi |
| Xin lại | `sudo networkctl renew lan0` |

Máy chỉ có địa chỉ `169.254.…` là đã xin mà không ai trả lời: xem dây, VLAN, máy chủ DHCP. Nhiều máy chủ Linux, kể cả máy ảo của phòng tập, không tự đặt địa chỉ này: khi đó card chỉ đơn giản là không có IPv4. Máy chủ thì nên có địa chỉ cố định, hoặc đặt sẵn địa chỉ cho MAC của nó trên máy chủ DHCP.

## 2. Tên và cổng

### Từ tên tới địa chỉ

```mermaid
sequenceDiagram
    participant P as curl, ssh, trình duyệt
    participant H as /etc/hosts
    participant R as systemd-resolved
    participant D as Máy chủ DNS
    P->>H: kho.quan.lab ở đâu?
    H-->>P: có thì trả lời luôn
    P->>R: không có thì hỏi tiếp
    R->>D: hỏi máy chủ ghi trong cấu hình
    D-->>P: 10.20.0.20
```

Thứ tự này ghi ở dòng `hosts:` của `/etc/nsswitch.conf`.

```console
$ echo '10.20.0.20 kho.quan.lab kho' | sudo tee -a /etc/hosts > /dev/null
$ getent hosts kho
10.20.0.20      kho.quan.lab kho
$ ping -c 1 kho | head -1
PING kho.quan.lab (10.20.0.20) 56(84) bytes of data.
```

| Lệnh | Cho biết |
| --- | --- |
| `getent hosts TÊN` | Kết quả mà mọi chương trình thấy, kể cả từ `/etc/hosts` |
| `dig +short TÊN` | Chỉ DNS nói gì |
| `dig @8.8.8.8 TÊN` | Một máy chủ DNS cụ thể nói gì |
| `resolvectl status` | Máy đang hỏi máy chủ nào |

`getent` và `dig` khác nhau thì xem `/etc/hosts` trước. Nếu `/etc/resolv.conf` ghi `nameserver 127.0.0.53` (mặc định trên Ubuntu) thì `dig` hỏi systemd-resolved, và nó trả lời cả từ `/etc/hosts`: khi đó dùng `dig @MÁY-CHỦ` để biết DNS thật nói gì.

| Loại bản ghi | Nội dung |
| --- | --- |
| `A`, `AAAA` | Tên ra IPv4, IPv6 |
| `CNAME` | Tên này là biệt danh của tên kia |
| `MX` | Máy nhận thư của tên miền |
| `TXT` | Chữ tuỳ ý, hay dùng để xác minh chủ tên miền |

Mỗi bản ghi có **TTL**: số giây người khác được nhớ. Đổi địa chỉ xong, chỗ khác còn thấy địa chỉ cũ tới hết TTL.

### Cổng

Một máy có 65535 cổng TCP và chừng đó cổng UDP. Chương trình **nghe** ở một cổng, máy khác kết nối tới đúng cổng đó. Cổng dưới 1024 cần quyền root để mở.

```console
$ sudo ip netns exec kho python3 -m http.server 8000 > /dev/null 2>&1 &
[1] …
$ ss -tln 'src 127.0.0.53'
State      Recv-Q     Send-Q         Local Address:Port           Peer Address:Port     Process     
LISTEN     0          4096           127.0.0.53%lo:53                  0.0.0.0:*                    
$ nc -vz -w 2 kho 8000
Connection to kho (10.20.0.20) 8000 port [tcp/*] succeeded!
$ nc -vz -w 2 kho 8001
nc: connect to kho (10.20.0.20) port 8001 (tcp) failed: Connection refused
$ curl -s -o /dev/null -w '%{http_code}\n' http://kho:8000
200
```

| Nghe ở | Ai vào được |
| --- | --- |
| `0.0.0.0:80`, `*:80`, `[::]:80` | Mọi máy tới được máy này |
| `10.20.0.5:80` | Máy gọi tới đúng địa chỉ đó |
| `127.0.0.1:80`, `[::1]:80` | Chỉ chương trình trên chính máy này |

| Kết quả của `nc` với TCP | Nghĩa |
| --- | --- |
| `succeeded` | Có chương trình nghe |
| `Connection refused` | Tới được máy, không ai nghe ở cổng đó |
| `timed out` | Gói bị bỏ: tường lửa, hoặc không có máy nào ở đó |

Các cờ của `ss`: `t` TCP, `u` UDP, `l` đang nghe, `n` in số, `p` chương trình nào (cần `sudo`). Tài liệu cũ dùng `netstat -tlnp`: cùng các cờ đó, nay `ss` thay thế.

## 3. SSH

SSH cho bạn một shell trên máy khác qua đường mã hoá. Đăng nhập bằng **cặp khoá**: khoá riêng nằm ở máy bạn, khoá công khai đặt ở máy kia.

```mermaid
sequenceDiagram
    participant B as Máy bạn<br/>~/.ssh/id_ed25519
    participant K as Máy kho<br/>~/.ssh/authorized_keys
    B->>K: nối tới cổng 22
    K-->>B: khoá của máy chủ (so với known_hosts)
    B->>K: tôi có khoá này
    K-->>B: ký thử đoạn này đi
    B->>K: chữ ký, làm bằng khoá riêng
    K-->>B: khớp với authorized_keys, mời vào
```

Trong phòng tự do, máy bạn đóng luôn vai máy kia:

```console
$ sudo systemctl start ssh
$ ssh-keygen -q -t ed25519 -N '' -f ~/.ssh/id_ed25519
$ cat ~/.ssh/id_ed25519.pub >> ~/.ssh/authorized_keys; chmod 600 ~/.ssh/authorized_keys
$ ssh -o StrictHostKeyChecking=accept-new localhost 'hostname; whoami'
Warning: Permanently added 'localhost' (ED25519) to the list of known hosts.
lab
hoc
$ ls -l ~/.ssh | tail -n +2 | cut -c1-10
-rw-------
-rw-------
-rw-r--r--
-rw-r--r--
```

Với máy thật thì `ssh-copy-id kho` làm bước chép khoá.

**Quyền của tệp.** SSH bỏ qua khoá khi người khác đọc hoặc sửa được: khoá riêng phải là 600, `~/.ssh` là 700, `authorized_keys` là 600, và thư mục nhà không được cho mọi người ghi. Điều này đúng ở cả hai đầu.

**Tên ngắn.** `~/.ssh/config`:

```text
Host quan
    HostName 203.0.113.10
    Port 2222
    User giao
    IdentityFile ~/.ssh/khoa-quan

Host trong
    HostName 10.0.0.5
    ProxyJump quan
```

`ssh quan` là đủ. `ProxyJump` đi qua máy `quan` để tới máy nằm phía trong.

**Khoá máy chủ.** Lần đầu nối, ssh hỏi dấu vân tay rồi nhớ vào `known_hosts`. Lần sau khoá khác đi thì nó chặn lại. Có người vừa cài lại máy thì `ssh-keygen -R kho`, nối lại, và **so dấu vân tay**. Không ai báo gì thì hỏi trước đã.

| Muốn | Gõ |
| --- | --- |
| Chạy một lệnh ở xa | `ssh kho 'df -h'` |
| Kết quả về máy mình | `ssh kho 'cat /var/log/a.log' > a.log` |
| Chép một tệp | `scp a.txt kho:`, `scp kho:a.txt .` |
| Giữ hai thư mục giống nhau | `rsync -a --delete anh/ kho:anh/` |
| Xem trước khi đồng bộ | `rsync -avn --delete anh/ kho:anh/` |
| Đường hầm tới cổng ở xa | `ssh -fN -L 9000:127.0.0.1:8000 kho` |
| Khoá có passphrase, gõ một lần | `eval "$(ssh-agent)"; ssh-add` |
| Shell ở xa bị treo | Enter, rồi `~.` |

Dấu `/` cuối nguồn của `rsync` nghĩa là "những thứ bên trong". Thiếu nó, bạn được `anh/anh`.

`-L 9000:127.0.0.1:8000`: cổng 9000 ở máy bạn nối tới 127.0.0.1:8000 **nhìn từ máy kho**.

**Phía máy chủ**, trong `/etc/ssh/sshd_config.d/`: `PasswordAuthentication no` và `PermitRootLogin no`. sshd lấy giá trị **gặp đầu tiên**, và các tệp này được đọc theo thứ tự tên, nên một tệp cũ đứng trước sẽ thắng: `sudo sshd -T` in cấu hình thật. Kiểm bằng `sudo sshd -t`, `systemctl reload ssh`, rồi thử vào bằng một cửa sổ **khác** trước khi đóng cửa sổ đang mở.

## 4. tmux

Mất kết nối thì shell ở máy xa chết, và việc đang chạy chết theo. tmux chạy trên máy xa, giữ các shell hộ bạn.

| Tầng | Là |
| --- | --- |
| Phiên (session) | Một bàn làm việc, sống tới khi bạn đóng |
| Cửa sổ (window) | Như một tab |
| Khung (pane) | Một phần của cửa sổ |

```console
$ tmux new -d -s viec 'sleep 1000'
$ tmux ls
viec: 1 windows (created …)
$ tmux kill-session -t viec
```

| Từ shell | Trong tmux, sau Ctrl-B |
| --- | --- |
| `tmux new -s TÊN` mở phiên | `d` tách ra, việc chạy tiếp |
| `tmux a -t TÊN` vào lại | `c` cửa sổ mới, `,` đổi tên, `0`–`9` chuyển |
| `tmux ls` liệt kê | `%` chia trái phải, `"` chia trên dưới, mũi tên để sang |
| `tmux kill-session -t TÊN` đóng | `[` cuộn lại, `q` thoát |

Bấm Ctrl-B, **thả ra**, rồi bấm phím tiếp. Cấu hình ở `~/.tmux.conf`, ví dụ:

```text
set -g prefix C-a
bind C-a send-prefix
set -g mouse on
set -g history-limit 50000
```

## 5. Tường lửa

Trong kernel, phần lọc gói tên là **Netfilter**; `nft` là lệnh để nạp luật cho nó. nftables xét mỗi gói tin theo các luật trong một **chain**, từ trên xuống, dừng ở `accept`, `drop` hoặc `reject` đầu tiên khớp. Không luật nào khớp thì theo `policy`.

```console
$ sudo nft add table inet loc
$ sudo nft 'add chain inet loc vao { type filter hook input priority 0; policy accept; }'
$ sudo nft add rule inet loc vao tcp dport 5432 drop
$ sudo nft list ruleset
table inet loc {
	chain vao {
		type filter hook input priority filter; policy accept;
		tcp dport 5432 drop
	}
}
$ sudo nft flush ruleset
```

| Thành phần | Ví dụ |
| --- | --- |
| Từ đâu tới | `ip saddr 10.20.0.0/24`, `iifname "wan0"` |
| Tới cổng nào | `tcp dport 80`, `tcp dport { 80, 443 }` |
| Trả lời cho kết nối đã có | `ct state established,related` |
| Làm gì | `accept`, `drop` (im lặng), `reject` (báo từ chối), `counter`, `log` |

Bộ luật cho máy chủ luôn có bốn dòng đầu: cho qua kết nối đã có, cho qua `lo`, cho qua ICMP, cho qua SSH. Rồi mới tới cổng của dịch vụ, và `policy drop` cho phần còn lại.

- `accept` chỉ xong chain này: chain khác cùng hook, ở table khác, vẫn xét tiếp. `drop` thì hết hẳn.
- `add rule` thêm vào **cuối**, `insert rule` thêm vào **đầu**.
- Lưu: `/etc/nftables.conf`, bắt đầu bằng `flush ruleset`, và `sudo systemctl enable nftables`.
- Đang ngồi qua SSH: hẹn giờ gỡ luật trước khi thử, `sudo systemd-run --on-active=2min nft flush ruleset`. Ổn thì dừng timer đó.

`iptables` là công cụ cũ, trên Debian hiện nay nó ghi vào cùng nftables. `ufw` (Ubuntu) và `firewalld` (RHEL) là lớp dễ dùng hơn đặt lên trên: `sudo ufw allow 80/tcp`. Dùng một công cụ thôi, đừng trộn. Docker tự thêm luật của nó: cổng mở bằng `-p` đi qua chain khác, nên `ufw` không chặn được.

## 6. Khi mạng hỏng

```mermaid
flowchart TD
    A["ip -br addr<br/>card bật, địa chỉ đúng?"] -->|đúng| B["ping gateway"]
    B -->|được| C["ip route get ĐÍCH<br/>ping, traceroute máy xa"]
    C -->|được| D["getent hosts TÊN<br/>dig +short TÊN"]
    D -->|đúng| E["nc -vz ĐÍCH CỔNG"]
    E -->|refused| F["Dịch vụ: ss -tlnp, systemctl"]
    E -->|timed out| G["Tường lửa: nft list ruleset"]
    A -->|sai| H["Sửa ngay ở đây,<br/>đừng đi tiếp"]
    B -->|không| H
```

Đi từ dưới lên, dừng ở bước đầu tiên hỏng, sửa một thứ rồi thử lại.

`traceroute` gửi gói có giới hạn số chặng tăng dần, nên mỗi router trên đường lần lượt báo tên mình. Dấu `*` là chặng không trả lời.

`tcpdump` in chính các gói tin đi qua card:

```console
$ (sleep 1; curl -s http://kho:8000 > /dev/null) & sudo tcpdump -nli lan0 -c 3 tcp port 8000 2> /dev/null | cut -d' ' -f2-7
[2] …
IP 10.20.0.5.… > 10.20.0.20.8000: Flags [S],
IP 10.20.0.20.8000 > 10.20.0.5.…: Flags [S.],
IP 10.20.0.5.… > 10.20.0.20.8000: Flags [.],
[2]+  Done                    ( sleep 1; curl -s http://kho:8000 > /dev/null )
```

| Cờ | Nghĩa |
| --- | --- |
| `[S]` | Xin mở kết nối |
| `[S.]` | Đồng ý mở |
| `[.]`, `[P.]` | Đã nhận; có dữ liệu |
| `[F.]` | Đóng |
| `[R]`, `[R.]` | Từ chối, cắt |

Chỉ thấy `[S]` lặp lại mà không có gì về: gói bị bỏ ở phía kia hoặc trên đường.

Kết nối mở được, lệnh ngắn chạy được, mà chép tệp lớn thì đứng: nghĩ tới **MTU**, cỡ gói lớn nhất. Hay gặp qua VPN. Thử `ping -M do -s 1472 ĐÍCH`.

## 7. Bảng tra nhanh

| Muốn | Gõ |
| --- | --- |
| Địa chỉ của máy | `ip -br addr` |
| Bảng đường đi, đường tới một nơi | `ip route`, `ip route get ĐÍCH` |
| Đặt địa chỉ, bật card | `sudo ip addr add A/24 dev lan0`, `sudo ip link set lan0 up` |
| Tên ra địa chỉ nào | `getent hosts TÊN`, `dig +short TÊN` |
| Ai đang nghe cổng nào | `sudo ss -tlnp` |
| Cổng ở máy kia có mở không | `nc -vz -w 2 MÁY CỔNG` |
| Tạo khoá, cài khoá | `ssh-keygen -t ed25519`, `ssh-copy-id MÁY` |
| Vì sao khoá bị từ chối | `ssh -v MÁY`, và quyền của tệp ở cả hai đầu |
| Quên khoá cũ của một máy | `ssh-keygen -R MÁY` |
| Đồng bộ thư mục | `rsync -a --delete NGUỒN/ MÁY:ĐÍCH/` |
| Đường hầm | `ssh -fN -L 9000:127.0.0.1:8000 MÁY` |
| Phiên không chết khi mất mạng | `tmux new -s TÊN`, Ctrl-B d, `tmux a -t TÊN` |
| Xem, lưu tường lửa | `sudo nft list ruleset`, `/etc/nftables.conf` |
| Gói tin mất ở đâu | `traceroute -n ĐÍCH` |
| Xem gói tin | `sudo tcpdump -ni lan0 host ĐÍCH` |

## 8. Tài liệu tham khảo

- [OpenSSH manual pages](https://www.openssh.com/manual.html): `ssh_config`, `sshd_config`.
- [nftables wiki](https://wiki.nftables.org/wiki-nftables/index.php/Main_Page), bắt đầu từ "Simple ruleset for a server".
- [tmux: Getting Started](https://github.com/tmux/tmux/wiki/Getting-Started).
- [Julia Evans: How DNS works](https://jvns.ca/categories/dns/) và loạt bài về mạng.
- [systemd.network(5)](https://www.freedesktop.org/software/systemd/man/latest/systemd.network.html).
- Trong phòng tập: `man ip-route`, `man ss`, `man ssh_config`, `man nft`, `man tcpdump`.
