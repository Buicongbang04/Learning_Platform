---
site: insurer
phases:
  - {phase: survey, start: 2026-12-14, end: 2026-12-14}
  - {phase: install, start: 2026-12-15, end: 2026-12-15}
  - {phase: incident, start: 2026-12-21, end: 2026-12-21}
  - {phase: handover, start: 2026-12-22, end: 2026-12-23}
---

# Dòng thời gian M16: công ty bảo hiểm

| Pha | Ngày | Việc chính | Kết quả |
| --- | --- | --- | --- |
| Survey | 14/12 | `site_survey.sh` + kiểm tay `/tmp`, `nofile`, `podman.socket`, proxy | 7 điểm khác thường, không blocker ([báo cáo](site-survey-insurer.md)) |
| Cài | 15/12 | `make bundle SITE=insurer`, chép bundle, `make install SITE=insurer` | `/healthz` 200 sau khoảng 60 s cài, cài lại không đụng database |
| Sự cố | 21/12 | Ticket #882 sau bảo trì cuối tuần, chẩn đoán qua support bundle | Nguyên nhân thuộc môi trường khách, báo cáo `incident-m16-*.md` |
| Bàn giao | 22–23/12 | Runbook backup/restore chạy thử cùng IT, tài liệu bàn giao | [`docs/m16/handover.md`](../docs/m16/handover.md) |
