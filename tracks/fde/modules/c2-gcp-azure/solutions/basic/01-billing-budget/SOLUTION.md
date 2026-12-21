# Lời giải: budget GCP

Lời giải: `budget/main.tf`, `budget/variables.tf`.

- Budget thuộc billing account. Người học cần quyền Billing Account Costs Manager (hay Administrator) trên billing account;
  trong nhiều công ty, đó là người khác, nên đây thường là bước phải xin trước.
- Email đi qua notification channel; ngoài ra Billing gửi email mặc định cho admin của billing account (giữ nguyên).
- Tên budget chứa `run_id`, filter chỉ project lab, để budget không đếm chi tiêu của project khác trên cùng billing account.

Phần offline đã kiểm (21/12/2026). **Phần live chưa kiểm trên cloud thật.**
