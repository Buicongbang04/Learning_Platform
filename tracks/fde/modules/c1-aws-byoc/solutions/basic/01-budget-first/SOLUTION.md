# Lời giải: budget trước mọi thứ

Lời giải: `budget/` (`main.tf`, `variables.tf`).

- `limit_amount` của provider là chuỗi, nên `tostring(var.limit_usd)`; grader so lại bằng `tonumber`.
- Email chỉ đi qua biến môi trường `TF_VAR_alert_email`. Ghi vào `terraform.tfvars` cũng sai: `.gitignore` chặn được tệp,
  nhưng tệp vẫn nằm trên máy, vào ảnh chụp và bản sao lưu.
- Tên budget chứa `run_id`: hai lần chạy song song (hai người học, hay một lần chạy dở) không ghi đè budget của nhau.
- Budget ở account customer, nơi chi tiêu xảy ra; budget ở account vendor sẽ không thấy đồng nào của máy lab.
- AWS Budgets theo dõi không gắn action thì không tính phí theo bảng giá công bố, và chỉ gửi email: số chi tiêu trễ nhiều giờ,
  không dừng gì.

Phần offline đã kiểm (21/12/2026). **Phần live chưa kiểm trên cloud thật**: builder không chạy live khi người học chưa
trả lời các câu hỏi ở cuối plan Phase 4.
