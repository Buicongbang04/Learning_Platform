# Trình soạn thảo: Vim và Nano

Khi vào một máy chủ qua SSH, bạn không có VS Code. Cấu hình phải sửa ngay trong terminal. Nano dễ dùng ngay, còn Vim cần học, nhưng đổi lại máy nào cũng có và khi quen tay thì sửa rất nhanh.

Module này dạy Vim là chính. Mở phòng tự do bằng `uv run python -m linuxkit play` rồi thử từng phím theo bài. Tệp để tập: `vim webshop/sach.csv`. Hỏng thì `:q!`.

Sau module này bạn làm được:

- Mở, sửa, lưu, thoát Vim mà không phải tra mạng.
- Tới đúng chỗ cần sửa bằng vài phím.
- Sửa theo kiểu "đổi phần trong ngoặc", "xoá đoạn này" thay vì xoá từng ký tự.
- Sửa hàng chục dòng một lượt bằng `:s`, `:g`, khối và macro.

## 1. Vim có nhiều chế độ

Trong trình soạn thảo thường, bấm phím là gõ chữ. Trong Vim, phần lớn thời gian phím là **lệnh**, vì ta đọc và sửa nhiều hơn là viết mới.

```mermaid
stateDiagram-v2
    [*] --> Normal: vim tệp
    Normal --> Insert: i a o A I O c
    Insert --> Normal: Esc
    Normal --> Visual: v V Ctrl-V
    Visual --> Normal: Esc, hoặc sau một lệnh
    Normal --> Command: phím hai chấm
    Command --> Normal: Enter, Esc
    Command --> [*]: q, wq
```

| Chế độ | Để làm gì | Nhận ra bằng |
| --- | --- | --- |
| Normal | Di chuyển, xoá, chép, dán | Không có chữ gì ở góc dưới |
| Insert | Gõ chữ | `-- INSERT --` |
| Visual | Chọn một vùng | `-- VISUAL --`, `-- VISUAL LINE --`, `-- VISUAL BLOCK --` |
| Command | Lệnh bắt đầu bằng `:` | Con trỏ ở dòng cuối |

**Lạc thì bấm Esc.** Bấm thừa cũng không sao. Từ Normal bạn luôn biết mình đang ở đâu.

**Bộ gõ tiếng Việt** chỉ nên bật khi đang gõ chữ. Ở Normal, kiểu gõ Telex biến `dd` thành `đ`, `:wq` thành `:ưq`, và Vim không hiểu. Bấm Esc xong thì tắt bộ gõ.

| Gõ | Việc |
| --- | --- |
| `:w` | Lưu |
| `:q` | Thoát, từ chối nếu chưa lưu |
| `:wq`, `:x`, `ZZ` | Lưu rồi thoát |
| `:q!` | Thoát, bỏ mọi thay đổi |

## 2. Những phím sửa đầu tiên

| Phím | Việc |
| --- | --- |
| `i`, `a` | Gõ trước, sau con trỏ |
| `I`, `A` | Gõ ở đầu dòng, cuối dòng |
| `o`, `O` | Mở dòng mới bên dưới, bên trên |
| `x`, `r` | Xoá một ký tự; thay một ký tự |
| `dd`, `yy`, `p`, `P` | Cắt dòng, chép dòng, dán dưới, dán trên |
| `u`, Ctrl-R | Hoàn tác, làm lại |
| `J` | Nối dòng dưới lên dòng này |

Số đứng trước là số lần: `3dd` cắt ba dòng, `5p` dán năm lần. `dd` không vứt đi mà cất vào bộ nhớ, nên `ddp` đổi chỗ hai dòng.

## 3. Di chuyển

| Phím | Tới |
| --- | --- |
| `h j k l` | Trái, xuống, lên, phải |
| `w`, `b`, `e` | Đầu từ kế, đầu từ trước, cuối từ. `W B E` chỉ tính theo khoảng trắng |
| `0`, `^`, `$` | Đầu dòng, ký tự đầu tiên, cuối dòng |
| `gg`, `G`, `42G` | Đầu tệp, cuối tệp, dòng 42 |
| `f,`, `t,`, `;` | Tới dấu phẩy kế trên dòng, tới ngay trước nó, lặp lại |
| `%` | Ngoặc tương ứng |
| `{`, `}` | Đoạn trước, đoạn sau |
| Ctrl-D, Ctrl-U | Xuống, lên nửa màn hình |
| `/chữ`, `n`, `N` | Tìm, chỗ kế, chỗ trước |
| `*` | Tìm chính từ dưới con trỏ |
| Ctrl-O, Ctrl-I | Về chỗ vừa rời đi, đi tới lại |

Mở lại một tệp thì Vim đặt con trỏ ở chỗ lần trước. Muốn bắt đầu từ đầu tệp thì `gg`.

Quy tắc: biết số dòng thì `42G`, biết chữ thì `/chữ`, trên cùng dòng thì `f`. Giữ phím `j` là dấu hiệu có cách nhanh hơn.

## 4. Động từ và danh từ

Đây là ý tưởng làm Vim khác hẳn. Một lần sửa là một câu: **động từ + phạm vi**.

```mermaid
flowchart LR
    V["Động từ<br/>d xoá, c đổi, y chép<br/>&gt; thụt vào"] --> P["Phạm vi"]
    P --> M["Di chuyển<br/>w $ G t, /chữ"]
    P --> O["Vật thể<br/>iw i&quot; i( it ip"]
    M --> R["dw, d$, dG, ct,"]
    O --> S["ciw, ci&quot;, di(, dap"]
```

| Vật thể | Là |
| --- | --- |
| `iw`, `aw` | Từ; từ kèm khoảng trắng |
| `i"`, `a"` | Phần trong nháy; kèm cả nháy. Cũng có `i'` và `` i` `` |
| `i(`, `i[`, `i{`, `i<` | Phần trong ngoặc |
| `it` | Phần giữa thẻ mở và thẻ đóng |
| `ip`, `ap` | Đoạn; đoạn kèm dòng trống |

`i` là *inner* (bên trong), `a` là *around* (gồm cả viền). Con trỏ đứng đâu bên trong vật thể cũng được, không cần tới đầu.

Học thêm một động từ là dùng được với mọi phạm vi đã biết: `ci"` đổi chuỗi, `yi(` chép tham số, `>ip` thụt cả đoạn. Động từ gõ đôi áp cho cả dòng: `dd`, `cc`, `yy`, `>>`. Chữ hoa áp tới cuối dòng: `D`, `C`.

**Dấu chấm `.`** lặp lại lần sửa cuối. Sửa một chỗ bằng `ciw`, rồi `n.` `n.` cho các chỗ khớp kế tiếp. Muốn dùng được dấu chấm thì gói mỗi lần sửa thành **một** thao tác.

## 5. Sửa hàng loạt

```vim
:s/cũ/mới/g          " dòng hiện tại
:10,20s/cũ/mới/g     " dòng 10 tới 20
:%s/cũ/mới/gc        " cả tệp, hỏi từng chỗ
:g/mẫu/d             " xoá mọi dòng khớp
:v/mẫu/d             " xoá mọi dòng không khớp
:10,20sort           " xếp một khoảng dòng
:%!jq .              " đưa cả tệp qua một lệnh ngoài
:r tệp               " chèn nội dung tệp khác
```

Khoảng dòng còn nhận `.` (dòng này), `$` (dòng cuối), `/mẫu/` (dòng khớp kế tiếp): `:.,$d` xoá từ đây tới hết. Regex của Vim gần với `sed`: `\(` `\)` để bắt nhóm, `\<` `\>` là ranh giới từ.

**Khối chữ nhật.** Ctrl-V (terminal chiếm phím này để dán thì dùng Ctrl-Q), di chuyển để chọn, rồi `I` gõ chữ trước khối, `A` gõ sau khối, `d` xoá khối. Chữ hiện ra ở mọi dòng sau khi bấm Esc. Đây là cách chú thích một loạt dòng.

**Macro** ghi lại phím đã bấm:

1. `qa` bắt đầu ghi vào ngăn `a`.
2. Sửa một dòng, rồi `j0` để đứng sẵn ở đầu dòng kế.
3. `q` dừng ghi.
4. `@a` phát lại, `@@` phát lại lần nữa, `50@a` phát 50 lần. Macro tự dừng khi một bước thất bại.

Chọn công cụ nào:

| Tình huống | Dùng |
| --- | --- |
| Cùng một chữ, thay bằng một chữ | `:s` |
| Cả dòng thoả điều kiện | `:g` |
| Vài chỗ, cần nhìn từng chỗ | `n` và `.` |
| Mỗi dòng cần nhiều bước | Macro |

## 6. Nano

Nano hiện sẵn phím tắt ở hai dòng cuối. `^` là Ctrl, `M-` là Alt.

| Phím | Việc |
| --- | --- |
| Ctrl-O Enter, Ctrl-X | Lưu, thoát |
| Ctrl-W, Alt-W | Tìm, tìm tiếp |
| Ctrl-\\ | Thay thế; `A` để thay tất cả |
| Ctrl-K, Ctrl-U | Cắt dòng (bấm liên tiếp để gom nhiều dòng), dán |
| Alt-U, Alt-E | Hoàn tác, làm lại |
| Alt-G | Tới dòng số |
| Alt-\\, Alt-/ | Đầu tệp, cuối tệp |

`nano +42 tệp` mở ở dòng 42, `nano -l` hiện số dòng.

Chương trình khác (`git commit`, `crontab -e`, `visudo`) mở trình soạn thảo theo biến `EDITOR`. Đặt trong `~/.bashrc`: `export EDITOR=vim`, hoặc `nano`.

### Vài điều cứu bạn trong Vim

- **"E325: ATTENTION … swap file"**: tệp đang mở ở nơi khác, hoặc lần trước Vim bị ngắt. `R` để cứu bản chưa lưu, `Q` để thoát ra. Cứu xong thì xoá tệp `.swp`.
- **Vim biến mất**: bạn vừa bấm Ctrl-Z. Gõ `fg`.
- **Sửa xong mới biết cần root**: `:w !sudo tee % > /dev/null`, hoặc lưu ra `/tmp` rồi `sudo cp`. Lần sau dùng `sudoedit tệp`.
- **Dán vào bị thụt dòng bậc thang**: `:set paste` trước khi dán, `:set nopaste` sau đó.

Cấu hình tối thiểu cho `~/.vimrc`:

```vim
set number
set ignorecase smartcase
set incsearch hlsearch
set expandtab shiftwidth=4 tabstop=4
```

Có tệp này thì Vim trên Debian không nạp `defaults.vim` nữa. Thêm `source $VIMRUNTIME/defaults.vim` ở dòng đầu để giữ tô màu cú pháp và các mặc định khác.

## 7. Bảng tra nhanh

| Muốn | Gõ |
| --- | --- |
| Lưu và thoát, bỏ và thoát | `:wq`, `:q!` |
| Hoàn tác, làm lại | `u`, Ctrl-R |
| Viết tiếp cuối dòng | `A` |
| Dòng mới bên dưới | `o` |
| Tới dòng 42, cuối tệp | `42G`, `G` |
| Tìm, chỗ kế | `/chữ`, `n` |
| Đổi một từ | `ciw` |
| Đổi phần trong nháy, trong ngoặc | `ci"`, `ci(` |
| Xoá tới cuối dòng, tới cuối tệp | `D`, `dG` |
| Xoá một đoạn | `dap` |
| Đổi chỗ hai dòng | `ddp` |
| Nhân đôi dòng | `yyp` |
| Lặp lại lần sửa vừa rồi | `.` |
| Thay cả tệp, hỏi từng chỗ | `:%s/cũ/mới/gc` |
| Xoá mọi dòng khớp | `:g/mẫu/d` |
| Chú thích nhiều dòng | Ctrl-V, chọn, `I# `, Esc |
| Ghi và phát macro | `qa … q`, `@a`, `50@a` |
| Mở ở dòng 42 | `vim +42 t`, `nano +42 t` |

## 8. Tài liệu tham khảo

- `vimtutor vi` hoặc `vimtutor`: bài tập 30 phút ngay trong Vim, có bản tiếng Việt; phòng tập có sẵn.
- [Vim documentation](https://vimhelp.org/), nhất là [motion.txt](https://vimhelp.org/motion.txt.html) và [text-objects](https://vimhelp.org/motion.txt.html#text-objects).
- [Practical Vim](https://pragprog.com/titles/dnvim2/practical-vim-second-edition/) của Drew Neil.
- [GNU nano](https://www.nano-editor.org/dist/latest/nano.html).
- Trong Vim: `:help iquote`, `:help :g`, `:help registers`.
