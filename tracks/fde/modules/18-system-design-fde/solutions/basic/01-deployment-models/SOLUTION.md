# Lời giải: chọn mô hình triển khai

Bài mẫu: `deployment.md`. Tập chấp nhận: `key.yaml`. Bản đối chứng: `controls/deployment-vague.md`.

| Khách | Tập chấp nhận | Ràng buộc quyết định |
| --- | --- | --- |
| Ánh Dương | `saas`, `single-tenant-hosted` | Không có IT, cần dùng ngay; không có quy định dữ liệu đặc biệt. Bản riêng cũng bảo vệ được nếu khách trả thêm cho cô lập |
| Phương Nam | `on-prem` | Dữ liệu không rời trung tâm dữ liệu của ngân hàng (loại mọi phương án đặt dữ liệu ngoài); có proxy danh sách trắng nên không cần air-gapped; có đội vận hành |
| Viện nghiên cứu | `air-gapped` | Không có đường mạng nào ra ngoài |
| Sao Việt | `byoc` | Dữ liệu trong tài khoản AWS của khách, và không muốn tự vận hành |
| An Phước | `single-tenant-hosted` | Không chung hạ tầng (loại SaaS), không có cloud (loại BYOC), IT 3 người (loại on-prem tự vận hành) |
| Thép Bắc Bộ | `on-prem`, `air-gapped` | Phải chạy khi mất 4G; cập nhật kéo qua 4G khi có mạng (on-prem) hay luôn bằng bundle (air-gapped) đều bảo vệ được |

## Rubric (đăng ở README)

Mỗi khách một mục, ngưỡng 3. Bài mẫu đạt 5–6/6 với `qwen2.5:3b`; bản đối chứng (chỉ có "phù hợp", "an toàn nhất") dưới 3.
Bản rubric đầu ("Đoạn về <khách> nêu ràng buộc cụ thể của khách này và vì sao nó loại các mô hình khác") làm bài mẫu chỉ
được 4/6: sáu tiêu chí gần giống hệt nhau nên model nhỏ viết lại lời tiêu chí làm bằng chứng và bị ép trượt. Tiêu chí hiện tại
ngắn hơn và đòi hai thứ trích được nguyên văn (một điều kiện, một mô hình bị loại).

## Lỗi hay gặp

- Chọn air-gapped cho ngân hàng "vì an toàn nhất": đúng ràng buộc dữ liệu nhưng bỏ qua cái giá vận hành và việc khách đã
  có đường cập nhật được duyệt.
- Chọn on-prem cho An Phước: dữ liệu đúng chỗ nhưng không ai vận hành.
- Chọn SaaS cho Sao Việt vì "họ đã dùng cloud": dữ liệu ra khỏi tài khoản của họ.
