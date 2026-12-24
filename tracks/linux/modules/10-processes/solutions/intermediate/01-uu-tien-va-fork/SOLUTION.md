# Lời giải: Độ ưu tiên và cây tiến trình

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Chạy nhường | `nice -n 15 nen-anh &` | `renice` ngay sau khi chạy |
| Hạ ưu tiên | `renice -n 10 -p CHA CON…` | `renice -g PGID` |
| Cả nhóm | `kill -- -PGID` | `pkill -g`, hoặc giết con rồi cha |
| Mồ côi | `pgrep -P 1 -x lac-loai` | `ps -eo pid,ppid,comm` rồi lọc |
| Zombie | tìm PPID, dừng cha |  |

## Chỗ hay sai

- **Tưởng dừng cha là con chết theo.** Con được tiến trình số 1 nhận nuôi và chạy tiếp.
- **`kill -9` vào zombie.** Nó đã chết. Phải xử lý cha.
- **Quên `--` hoặc dấu trừ.** `kill 1234` là một tiến trình, `kill -- -1234` là cả nhóm 1234.
