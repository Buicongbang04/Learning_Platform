---
customer: Tổng công ty Bảo hiểm Sao Mai (hư cấu)
source: tests/fixtures/facts.yaml
inputs:
  hours_saved_per_year:
  hourly_cost:
  errors_avoided_per_year:
  cost_per_error:
  hardware_cost:
  hardware_life_years:
  operations_per_year:
  support_per_year:
  discount_rate:
  years:
outputs: {annual_benefit:, annual_cost:, annual_net:, payback_months:, npv:}
downside: {hours_saved_per_year:, errors_avoided_per_year:, npv:, payback_months:}
decision: {owner:, due:, amount:}
---

# Tờ trình: máy chủ cho trợ lý rà soát hợp đồng
