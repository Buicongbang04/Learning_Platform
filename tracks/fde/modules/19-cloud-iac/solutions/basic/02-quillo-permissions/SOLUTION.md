# Lời giải: quyền tối thiểu cho quillo

Lời giải: `permission.json`, bốn statement có `Sid`: liệt kê bucket, đọc ghi dưới `quillo/*`, dùng đúng một khoá KMS, đọc
tham số dưới `/quillo/acme/*`.

## Ghi chú

- Ở thực tế, `s3:ListBucket` nên kèm điều kiện `s3:prefix` = `quillo/*` để không liệt kê được tên tệp phòng khác; bộ đánh
  giá tập con của bài không đọc `Condition` nên bài bỏ qua phần này. Nêu nó khi trình bày với ban an ninh.
- KMS: `kms:Decrypt` và `kms:GenerateDataKey` là đủ cho SSE-KMS đọc và ghi. Khoá do khách sở hữu; key policy của khách cũng
  phải cho role này (module README mục 4).
- SSM: `GetParametersByPath` được xét trên ARN của chính đường dẫn (`…parameter/quillo/acme`), nên policy liệt kê cả ARN đó
  lẫn `…/quillo/acme/*`; `ssm:GetParameter` trên tham số `SecureString` còn cần `kms:Decrypt` trên khoá
  của tham số.

## Lỗi hay gặp

- `Resource: "arn:aws:s3:::acme-quillo-docs/*"`: đọc được cả `finance/`.
- `kms:*` "cho tiện": cho cả xoá khoá.
- `ssm:*` trên `/quillo/*`: đọc được tham số của khách khác khi chung account (và ghi đè).
