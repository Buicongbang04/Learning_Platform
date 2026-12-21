# Lời giải: truy hồi có phân quyền

## Hướng làm

Chuẩn hoá vector tài liệu một lần lúc dựng index (cosine thành tích vô hướng); khi tìm, **bỏ** tài liệu không có nhóm chung
với người hỏi ngay trong lúc chấm điểm, rồi lấy k phần tử tốt nhất bằng `heapq.nsmallest` với khoá `(−điểm, id)`.

Lời giải: `acl_retrieval.py`. Hai bản sai để bộ chấm tự kiểm: `controls/post_filter.py` (top-k rồi lọc) và
`controls/over_fetch.py` (lấy dư 10 × k rồi lọc: "vá" phổ biến, vẫn hỏng khi hàng trăm tài liệu gần nhất thuộc nhóm khác).

## Ở hệ thống thật

- pgvector: `WHERE acl && $groups ORDER BY embedding <=> $q LIMIT k`. Với index HNSW/IVFFlat, bộ lọc có độ chọn lọc cao làm
  index trả ít hơn k (index tìm gần nhất trước rồi lọc); cần tăng `ef_search`/`probes`, dùng iterative scan (pgvector ≥0.8),
  hoặc partition theo nhóm quyền.
- Quyền phải lấy từ nguồn sự thật (AD/LDAP, hệ thống tài liệu) và có hạn cache; người bị chuyển phòng mất quyền trong bao
  lâu là câu khách sẽ hỏi.
- Trích dẫn, đoạn văn đưa vào prompt, và cả **số lượng** kết quả đều có thể lộ thông tin ("có 3 tài liệu về vụ sáp nhập");
  lọc trước khi bất kỳ thứ gì rời khỏi bước truy hồi.

## Lỗi hay gặp

- Lọc sau top-k: recall rơi, và nếu lọc đặt sau LLM thì lộ trích dẫn.
- So `acl == groups` thay vì giao khác rỗng.
- Không chuẩn hoá vector: xếp theo tích vô hướng thay vì cosine.
