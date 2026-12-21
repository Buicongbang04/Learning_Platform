# Lời giải: chọn mô hình triển khai

Bài mẫu: `deployment.md`. Tập chấp nhận: `key.yaml`. Bản đối chứng: `controls/deployment-vague.md`.

| Khách | Tập chấp nhận | Ràng buộc quyết định |
| --- | --- | --- |
| Ánh Dương | `saas`, `single-tenant-hosted` | Không có IT, cần dùng ngay; không có quy định dữ liệu đặc biệt. Bản riêng cũng bảo vệ được nếu khách trả thêm cho cô lập |
| Phương Nam | `on-prem`, `air-gapped` | Dữ liệu không rời trung tâm dữ liệu của ngân hàng (loại mọi phương án đặt dữ liệu ngoài). Air-gapped không vi phạm ràng buộc nào trong hồ sơ nên được chấp nhận; on-prem là lựa chọn tốt hơn vì proxy danh sách trắng đã cho một đường cập nhật được duyệt và air-gapped nhân chi phí chuyển gói tay. Lập luận chi phí này thuộc phần judge, không phải phần chấm xác định |
| Viện nghiên cứu | `air-gapped` | Không có đường mạng nào ra ngoài |
| Sao Việt | `byoc` | Dữ liệu trong tài khoản AWS của khách, và không muốn tự vận hành |
| An Phước | `single-tenant-hosted` | Không chung hạ tầng (loại SaaS), không có cloud (loại BYOC), IT 3 người (loại on-prem tự vận hành) |
| Thép Bắc Bộ | `on-prem`, `air-gapped` | Phải chạy khi mất 4G; cập nhật kéo qua 4G khi có mạng (on-prem) hay luôn bằng bundle (air-gapped) đều bảo vệ được |

## Rubric (đăng ở README)

Mỗi khách một mục, ngưỡng 3. Bài mẫu đạt 6/6 với `qwen2.5:3b` (số đo bên dưới); bản đối chứng (chỉ có "phù hợp", "an toàn nhất") dưới 3.
Bản rubric đầu ("Đoạn về <khách> nêu ràng buộc cụ thể của khách này và vì sao nó loại các mô hình khác") làm bài mẫu chỉ
được 4/6: sáu tiêu chí gần giống hệt nhau nên model nhỏ viết lại lời tiêu chí làm bằng chứng và bị ép trượt. Tiêu chí hiện tại
ngắn hơn và đòi hai thứ trích được nguyên văn (một điều kiện, một mô hình bị loại).


Đo ngày 21/12/2026, Ollama trên GPU, `qwen2.5:3b`, `fdesoft.judge` (cùng prompt và kiểm bằng chứng như `advise`), 3 lần chấm độc lập mỗi bản: bài mẫu **6/6, 6/6, 6/6**; bản đối chứng 0/6, 0/6, 0/6.
## Lỗi hay gặp

- Chọn air-gapped cho ngân hàng "vì an toàn nhất": bộ chấm xác định chấp nhận, nhưng phần lập luận nên nói cái giá vận hành
  và việc khách đã có đường cập nhật được duyệt.
- Chọn on-prem cho An Phước: dữ liệu đúng chỗ nhưng không ai vận hành.
- Chọn SaaS cho Sao Việt vì "họ đã dùng cloud": dữ liệu ra khỏi tài khoản của họ.
