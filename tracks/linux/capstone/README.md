# Tiếp quản máy chủ của người cũ

Bạn nhận lại hệ thống của một cửa hàng sách trực tuyến. Người quản lý trước đã nghỉ, tài liệu gần như không có, và mọi thứ được để theo cách của riêng họ. Không có giao diện đồ hoạ, chỉ có terminal.

Mỗi milestone là một buổi làm việc. Đề nói kết quả cần có, không nhắc tên lệnh và không có gợi ý, giống như khi sếp giao việc.

## Các milestone

```mermaid
flowchart LR
    M1["M01<br/>Dọn thư mục dự án"] --> M2["M02<br/>Điều tra log, sửa cấu hình"]
    M2 --> M3["M03<br/>User, quyền, dịch vụ"]
    M3 --> M4["M04<br/>Đĩa, mạng, SSH"]
    M4 --> M5["M05<br/>Script backup, kiểm tra máy"]
    M5 --> M6["M06<br/>Thi cuối: máy hỏng ngẫu nhiên"]
```

| Milestone | Sau module |
| --- | --- |
| [M01: Dọn thư mục dự án](milestones/m01-don-du-an.md) | 05 |
| [M02: Điều tra log và sửa cấu hình](milestones/m02-dieu-tra-log.md) | 08 |
| [M03: User, quyền và dịch vụ](milestones/m03-user-quyen-dich-vu.md) | 11 |
| [M04: Đĩa, mạng và SSH](milestones/m04-dia-mang-ssh.md) | 13 |
| [M05: Sao lưu và khám máy bằng script](milestones/m05-sao-luu-kham-may.md) | 14 |
| [M06: Bài thi cuối](milestones/m06-bai-thi-cuoi.md) | 16 |

## Cách làm

1. Gõ `uv run python -m linuxkit play m01` (hoặc `m02`, `m03`…) ở thư mục gốc của repo. Phòng tập của M03, M04 và M06 là máy ảo nên cần KVM.
2. Làm từng việc, gõ `check` để chấm. Bỏ dở lúc nào cũng được, lần sau làm tiếp.
3. Đạt hết thì mở app và tự đánh dấu hoàn thành milestone.

Mỗi việc bắt đầu từ một máy dựng sẵn, nên làm hỏng việc này không ảnh hưởng việc sau. Dữ liệu đổi mỗi lần chơi: chơi lại sau vài tuần là một cách ôn tốt.

Lời giải mẫu nằm ở `capstone/solutions/`. Hãy làm xong rồi mới xem, để so cách của bạn với cách khác.
