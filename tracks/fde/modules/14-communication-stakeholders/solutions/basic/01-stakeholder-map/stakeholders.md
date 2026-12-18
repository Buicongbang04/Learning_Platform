---
project: Trợ lý tra cứu hợp đồng, Bệnh viện Đa khoa An Phước (hư cấu)
source: tests/fixtures/ho-so-du-an.md
stakeholders:
  - {id: S01, influence: high, interest: high, approach: manage_closely}
  - {id: S02, influence: high, interest: high, approach: manage_closely}
  - {id: S03, influence: low, interest: high, approach: keep_informed}
  - {id: S04, influence: high, interest: low, approach: keep_satisfied}
  - {id: S05, influence: low, interest: high, approach: keep_informed}
  - {id: S06, influence: high, interest: low, approach: keep_satisfied}
  - {id: S07, influence: low, interest: low, approach: monitor}
  - {id: S08, influence: high, interest: low, approach: keep_satisfied}
  - {id: S09, influence: high, interest: low, approach: keep_satisfied}
  - {id: S10, influence: low, interest: high, approach: keep_informed}
raci:
  - {decision: D1, R: [S05], A: S04, C: [S02], I: [S01, S03]}
  - {decision: D2, R: [S05], A: S06, C: [S04], I: [S01]}
  - {decision: D3, R: [S03], A: S02, C: [], I: [S01]}
  - {decision: D4, R: [S02], A: S01, C: [S07, S08, S10], I: [S09]}
  - {decision: D5, R: [S08], A: S01, C: [S06], I: [S09]}
  - {decision: D6, R: [S02, S04], A: S01, C: [S06], I: [S03, S05]}
---

# Bản đồ stakeholder và RACI

Hai người cần gặp đều đặn: bà Hạnh (S01) và ông Đức (S02) quyết định phần lớn việc của dự án và theo sát nó. Chị Trang
(S03) không quyết định gì nhưng là người cho biết trợ lý có dùng được không, nên được cập nhật đều và hỏi ý kiến.

Bốn người có quyền chặn mà ít theo dõi: anh Tuấn (S04, CAB), chị Lan (S06, an toàn thông tin), bà Mai (S08, pháp chế) và
ông Long (S09). Với họ, nhóm gửi đúng thứ họ cần duyệt, sớm, và không kéo họ vào họp tiến độ. Phụ lục xử lý dữ liệu
(D5) cần ít nhất hai tuần ở pháp chế, nên phải gửi trước ngày go-live dự kiến ít nhất ba tuần.

D4 (350 triệu) dưới ngưỡng 500 triệu nên bà Hạnh duyệt theo uỷ quyền Q01; ông Sơn được hỏi ý kiến trước (C), không duyệt.
D6 do Ban chỉ đạo quyết nhưng bà Hạnh chốt (Q02), nên chỉ bà là A.
