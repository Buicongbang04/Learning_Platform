# Lời giải: Số node GPU ít nhất đạt công suất yêu cầu

## Hướng làm

`best[0] = 0`; `best[t] = 1 + min(best[max(0, t − c)])` với mọi loại `c`. Vì là "≥ target", phần còn thiếu âm coi như 0.
O(T·k) thời gian, O(T) bộ nhớ.

Lời giải: `solution.py`; lời giải bị chặn: `naive.py`.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 21/12/2026)

- 1 đơn vị máy ≈ 0,065 s; giới hạn = 15 đơn vị ≈ 1,0 s.
- Lời giải tham chiếu ở T = 200.000, 8 loại (97–241): 0,12 s, tức 0,11 × giới hạn.
- `naive.py` (mở rộng tập tổng công suất theo từng số node, O(T·k × số node)): đo trực tiếp ở đúng input: 19,4 s, khoảng 19
  × giới hạn. Công suất các loại được chọn nhỏ (≤ 241) để số node, và do đó số vòng của lời giải này, đủ lớn.

## Lỗi hay gặp

- Tham lam loại lớn nhất trước: ca `tham-lam-sai` (`[1, 3, 4]`, cần 6).
- Coi là "đúng bằng" thay vì "ít nhất": ca `mot-loai-du-thua` trả -1.
