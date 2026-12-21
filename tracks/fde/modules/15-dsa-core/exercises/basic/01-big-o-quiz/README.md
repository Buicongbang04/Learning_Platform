---
title: "Đọc đoạn mã, nói độ phức tạp"
level: basic
services: []
files: []
run: []
---

## Mục tiêu

Câu đầu tiên của nhiều vòng DSA không phải viết mã mà là "đoạn này chạy bao lâu khi dữ liệu của khách lớn gấp 100 lần?".
Bài này luyện phản xạ đó trên những đoạn Python hay gặp trong công cụ hiện trường: khử trùng, tìm kiếm, hàng đợi, cắt
chuỗi, stack. Mỗi câu có một cái bẫy về hằng số hoặc chi phí ẩn của thao tác dựng sẵn.

## Đề bài

Bài này không có code. Làm 8 câu trắc nghiệm trong app (card **Trắc nghiệm** bên dưới). Mỗi câu cho một đoạn mã nhỏ và
hỏi độ phức tạp **thời gian** theo `n` (số phần tử đầu vào), trường hợp trung bình với `dict`/`set`, trừ khi câu hỏi nói
khác. Làm trên giấy trước, rồi mới bấm.

## Tiêu chí đạt

- Trả lời đúng ít nhất 6/8 câu. App chấm khi bạn nộp và hiện đáp án kèm giải thích trong `SOLUTION.md` của bài.
- Với mỗi câu sai, viết lại một dòng: thao tác nào trong đoạn mã có chi phí bạn đã bỏ sót.

## Gợi ý

### Gợi ý 1

Chi phí của thao tác dựng sẵn: `x in list` là O(n), `x in set` trung bình O(1), `list.pop(0)` và `list.insert(0, x)` là
O(n), slice `xs[i:]` chép O(n − i) phần tử, `sorted` là O(n log n).

### Gợi ý 2

Vòng lặp lồng nhau chưa chắc là O(n²): đếm tổng số lần thân vòng trong chạy, không đếm số tầng vòng.
