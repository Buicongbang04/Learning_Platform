# Câu hỏi phỏng vấn: Container nhìn từ bên trong

## Container khác máy ảo ở điểm nào? Khi nào bạn vẫn chọn máy ảo?

Máy ảo có kernel riêng chạy trên phần cứng giả lập. Container là tiến trình của chính máy, dùng chung kernel, được tách bằng namespace và giới hạn bằng cgroup. Vì vậy nó nhẹ và khởi động nhanh, nhưng cách ly yếu hơn. Tôi chọn máy ảo khi chạy mã của người lạ, khi cần kernel hoặc hệ điều hành khác, hoặc khi yêu cầu pháp lý đòi tách cứng. Có loại đứng giữa: Kata, Firecracker, gVisor.

## Namespace và cgroup khác nhau thế nào?

Namespace quyết định tiến trình thấy gì: tiến trình nào, mạng nào, điểm gắn nào. cgroup quyết định nó dùng được bao nhiêu: RAM, CPU, số tiến trình. Chỉ có namespace thì container vẫn ăn hết RAM của máy. Chỉ có cgroup thì nó vẫn thấy và đụng được mọi thứ.

## Container dừng với mã 137. Bạn tìm nguyên nhân thế nào?

137 là 128 + 9, tức bị SIGKILL. Có ba khả năng: chạm trần RAM của container, máy hết RAM nên kernel chọn nó, hoặc `docker stop` chờ hết 10 giây. `docker inspect` cho `OOMKilled`, `journalctl -k` cho dòng oom-kill kèm tên cgroup. Nếu do RAM: xem nó thật sự cần bao nhiêu trước khi nới, và với Java hay Node thì kiểm chương trình có biết trần của container không.

## Vì sao `docker stop` luôn mất đúng 10 giây?

SIGTERM chỉ gửi cho PID 1. Nếu số 1 là một shell chạy script, shell không chuyển tín hiệu cho con, và kernel bỏ qua tín hiệu mà PID 1 không đăng ký. Hết 10 giây thì SIGKILL. Sửa bằng `exec` ở cuối script, và dùng `CMD` dạng danh sách. `--init` chỉ giúp khi ứng dụng là con trực tiếp của nó. Ứng dụng cũng phải tự bắt SIGTERM để đóng cho gọn.

## Ứng dụng trong container chạy tốt, `-p 8080:80` đã có, mà bên ngoài không vào được. Vì sao?

Hay gặp nhất: ứng dụng nghe ở `127.0.0.1` của container, trong khi gói tới từ card `eth0`. Kiểm bằng `nsenter -t PID -n ss -tln`, vì image có thể không có `ss`. Tiếp theo là sai số cổng bên trong, rồi tường lửa của nhà cung cấp, rồi `ip_forward`.

## Image có nhiều lớp. Điều đó ảnh hưởng gì tới cách bạn viết Dockerfile?

Mỗi `RUN`, `COPY`, `ADD` tạo một lớp, và lớp dưới không bao giờ nhỏ đi. Nên tải, dùng và xoá phải nằm trong cùng một `RUN`. Thứ ít đổi (cài thư viện) đặt trên, thứ hay đổi (mã nguồn) đặt dưới, để dùng lại bộ nhớ đệm. Bí mật không được chạm vào lớp nào, kể cả khi xoá ngay sau đó: dùng `--mount=type=secret`. Build nhiều giai đoạn thì chỉ chép sản phẩm sang image cuối.

## Chạy root trong container có nguy hiểm không?

Có. Không có user namespace thì UID 0 bên trong chính là UID 0 của máy. Docker đã bỏ bớt capability và lọc lời gọi hệ thống, nên chưa phải toàn quyền, nhưng một lỗ hổng kernel hay một thư mục gắn nhầm là đủ. Nên có `USER` trong Dockerfile, hệ thống tệp chỉ đọc, bỏ hết capability rồi thêm lại thứ cần, và không bao giờ gắn `docker.sock` vào container không tin được.

## Container không có shell, không có `ps`. Bạn gỡ lỗi bằng cách nào?

Từ bên ngoài: `nsenter -t PID -n` chạy công cụ của máy trong mạng của container, `/proc/PID/root` để đọc tệp, `strace -p` và `/proc/PID/fd` để xem nó đang làm gì. Trong Kubernetes có `kubectl debug` để gắn thêm một container có đủ công cụ, dùng chung namespace. Vì vậy image tối giản vẫn vận hành được.

## Trong container, `free` báo 64 GB trong khi trần là 512 MB. Hệ quả là gì?

`free` đọc `/proc/meminfo`, vốn không biết cgroup. Chương trình tự chọn cỡ heap, số luồng hay số worker theo máy sẽ chọn quá lớn rồi bị giết. JVM đời mới đọc được trần RAM; Go chỉ đọc trần CPU, còn RAM phải tự đặt `GOMEMLIMIT`; nhiều thứ khác không đọc gì. Số thật nằm ở `/sys/fs/cgroup/memory.max` bên trong container.

## Dịch vụ trong container chậm bất thường nhưng CPU của máy còn rảnh. Bạn xem gì?

Trần CPU. `cpu.max` cho phần được dùng trong mỗi chu kỳ 100 ms; dùng hết sớm thì cả nhóm phải đứng chờ tới chu kỳ sau. `nr_throttled` và `throttled_usec` trong `cpu.stat` tăng là đúng chuyện này. Hay gặp ở chương trình nhiều luồng với trần thấp: trung bình dùng ít mà độ trễ đuôi rất cao. Nới trần hoặc giảm số luồng.

## Tự tay dựng một container cần những bước nào?

Chuẩn bị rootfs, phủ lớp ghi bằng overlay. Tạo cgroup và ghi các trần. Gọi `unshare` với mount, PID, UTS, IPC, network. Bên trong: gắn `/proc`, đặt tên máy, đổi gốc bằng `pivot_root`, bỏ capability, rồi `exec` ứng dụng. Bên ngoài: tạo cặp veth, cắm vào bridge, thêm luật NAT. Đó cũng là những gì `runc` cùng phần mạng của Docker làm.

## Dữ liệu trong container biến mất sau khi cập nhật phiên bản. Chuyện gì đã xảy ra?

Cập nhật là xoá container cũ, tạo container mới từ image mới. Lớp ghi đi theo container cũ. Dữ liệu phải nằm ở volume hoặc ở dịch vụ bên ngoài. Trước khi cập nhật, `docker diff` cho biết container đã ghi gì vào lớp của nó. Nếu còn container cũ đã dừng thì `docker cp` vẫn lấy lại được.
