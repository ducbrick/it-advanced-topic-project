# OOC-04 — Hệ thống Giám sát Cảm biến / IoT / Điều khiển thiết bị (IoT & Monitoring)

**Từ khóa gợi ý nhận diện:** iot, cảm biến, nhiệt độ, độ ẩm, tưới cây, nhà kính, esp32, arduino, mqtt, giám sát thiết bị

**Nền tảng mặc định:** Bảng điều khiển Web theo dõi thông số thời gian thực kết hợp bộ tạo dữ liệu mô phỏng (Simulator) để kiểm thử khi chưa cắm mạch thật.

## Quy tắc nghiệp vụ cốt lõi

- Luôn kèm chế độ giả lập dữ liệu cảm biến (Mock Sensor Mode) để chạy thử toàn bộ giao diện và cảnh báo ngay trên máy tính khi chưa nối phần cứng thật.

## Gợi ý câu hỏi làm rõ (tham khảo, không phải giới hạn — có thể hỏi thêm câu khác phù hợp)

### iot_control_or_view — Giao diện chỉ hiển thị thông số/cảnh báo hay có cả nút bấm điều khiển bật-tắt thiết bị?
- Có cả hai: hiển thị biểu đồ thông số, cảnh báo vượt ngưỡng và nút bật/tắt (thủ công hoặc tự động).
- Chỉ theo dõi số liệu cảm biến và lịch sử đo theo thời gian.

*Nếu người dùng bỏ qua:* Chưa chốt chiều điều khiển ngược xuống thiết bị.

### iot_hardware_sim — Ở bản đầu tiên, dữ liệu cảm biến kết nối phần cứng thật qua giao thức nào hay dùng bộ giả lập?
- Tích hợp sẵn bộ sinh dữ liệu giả lập + cổng HTTP/MQTT cấu hình được để dễ test trên máy tính.
- Đọc trực tiếp qua cổng nối tiếp (Serial/COM) hoặc tệp nhật ký đo.

*Nếu người dùng bỏ qua:* Chưa chốt giao thức phần cứng; đề xuất kèm sẵn chế độ giả lập cảm biến.

## Ghi chú cho agent

- Chỉ hỏi các câu thực sự làm thay đổi phạm vi và không lặp lại điều đã có trong yêu cầu/đã phủ định.
- Nếu người dùng đã nêu rõ lựa chọn tương ứng với một câu hỏi ở trên, không hỏi lại câu đó.
- Điều chỉnh thuật ngữ và ví dụ theo đúng ý tưởng cụ thể của người dùng.
