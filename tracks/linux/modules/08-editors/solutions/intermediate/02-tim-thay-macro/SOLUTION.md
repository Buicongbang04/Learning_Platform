# Lời giải: Vim: thay hàng loạt, cột và macro

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Khoảng dòng | `:10,20s/cũ/mới/g` | `V` chọn rồi `:s` |
| Xoá khớp | `:g/\\<DEBUG\\>/d` | `:%!grep -vw DEBUG` |
| Chú thích | Ctrl-V, `8j`, `I# `, Esc | `:10,18s/^/# /` |
| Macro | `qa … j0q`, `30@a` | `:%s` với nhóm bắt |
| Xếp khoảng | `:10,20sort` | `:10,20!sort` |
| Đánh số | `VG`, `g` Ctrl-A | `:let i=1` với `:g` |

## Chỗ hay sai

- **Bấm `v` hay `V` thay cho Ctrl-V.** `I` sau `V` không chèn vào mọi dòng theo cột như bạn mong.
- **Chữ chỉ hiện ở dòng đầu khi chèn theo khối.** Đó là bình thường: các dòng khác được điền sau khi bấm Esc.
- **Macro không về đầu dòng.** Lần phát sau bắt đầu giữa dòng và mọi thứ lệch. Bắt đầu macro bằng `0` hoặc `I`, kết thúc bằng `j`.
