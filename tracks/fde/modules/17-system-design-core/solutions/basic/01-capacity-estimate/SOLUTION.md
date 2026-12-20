# Lời giải: ước lượng back-of-envelope

## Hướng làm

- `_validate`: kiểm theo thứ tự mapping, khoá thiếu và khoá lạ (cùng một thông báo), số hữu hạn không âm (loại `bool`
  trước), `peak_factor ≥ 1`, hai khoá nguyên. Trả bản sao.
- `estimate`: viết thẳng 5 công thức. `writes_per_day` dùng chung cho QPS ghi và lưu trữ.

Lời giải: `estimate.py`.

## Ước lượng bằng tay (ví dụ đề bài)

10⁶ × 10 = 10⁷ ghi/ngày ≈ 10⁷ / 10⁵ = 100 ghi/s (đúng là 116). Đọc gấp 5: ≈ 580/s. Cao điểm ×3 trên tổng ≈ 2.100/s.
Lưu trữ: 10⁷ × 1 KB = 10 GB/ngày × 365 × 3 ≈ 11 TB. Băng thông: 580 × 3 × 4 KB ≈ 7 MB/s ≈ 56 Mbit/s.

Những gì ước lượng nói ra: 2.100 request/s là một cụm nhỏ (vài node ứng dụng); 11 TB sau một năm cần tính chuyện chia
nhỏ hay lưu trữ lạnh; 56 Mbit/s không đáng lo, trừ khi site của khách chỉ có đường truyền 50 Mbit/s.

## Lỗi hay gặp

- Nhân `peak_factor` vào lưu trữ: cao điểm không làm tăng tổng dữ liệu một ngày.
- Quên ×8 khi đổi byte sang bit, hoặc ×8 hai lần.
- Quên replication, hay nhân replication vào băng thông đọc.
- Nhận `retention_days = 30.0` từ YAML: `range` hay so sánh nguyên về sau lỗi.
