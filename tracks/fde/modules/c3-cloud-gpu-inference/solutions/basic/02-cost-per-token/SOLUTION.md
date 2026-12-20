# Lời giải: chi phí mỗi triệu token

Lời giải: `cost_per_token.py`.

- Ví dụ với số M13: on-prem 110 triệu đồng mỗi năm (50 triệu khấu hao, 60 triệu vận hành), tức 4.400 USD; ở 47 tokens/s và tải
  10% ra 29,69 USD mỗi triệu token. Cloud spot 0,25 USD/giờ, 40 tokens/s, tải đầy ra 1,74 USD mỗi triệu token; điểm hoà vốn
  khoảng 211 triệu token mỗi tháng.
- So sánh này bỏ qua chất lượng: 47 tokens/s của M13 là `llm-small` trên CPU, còn GPU chạy được `llm-medium`. Nói điều đó với
  khách cùng với con số.
- Giá cloud trong ví dụ là giả định cho bài; số thật đo ở intermediate 01.
