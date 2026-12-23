# PT-12 — Tiện ích xử lý văn bản / công cụ tính toán chuyên biệt (Utility / Mini Tool)

**Từ khóa gợi ý nhận diện:** công cụ tính, quy đổi, tạo mã qr, đếm chữ, chuyển đổi, chia tiền nhóm, tính lương, tính bmi, bấm giờ, pomodoro

**Nền tảng mặc định:** Website một màn hình phản hồi tức thì trên mọi trình duyệt.

## Quy tắc nghiệp vụ cốt lõi

- Kiểm tra dữ liệu đầu vào hợp lệ (chặn số âm/ký tự sai), hiển thị ngay công thức hoặc kết quả tính và nút Đặt lại / Sao chép.

## Gợi ý câu hỏi làm rõ (tham khảo, không phải giới hạn — có thể hỏi thêm câu khác phù hợp)

### formula_rules — Công thức hoặc quy tắc làm tròn kết quả có yêu cầu chuẩn riêng nào không?
- Dùng công thức phổ thông chuẩn, làm tròn đến hàng đơn vị hoặc 2 chữ số thập phân và ghi rõ cách tính.
- Cho phép người dùng tự chỉnh các hệ số / mức phần trăm ngay trên giao diện.

*Nếu người dùng bỏ qua:* Chưa xác nhận tham số tùy biến của công thức tính.

### history_share_util — Sau khi có kết quả, người dùng có cần lưu lịch sử các lần tính hoặc sao chép tóm tắt để gửi nhóm không?
- Có nút Sao chép tóm tắt kết quả dạng văn bản gọn và lưu 10 lần tính gần nhất.
- Chỉ cần hiển thị kết quả trực tiếp trên màn hình là đủ.

*Nếu người dùng bỏ qua:* Chưa chốt tính năng lưu lịch sử và sao chép kết quả.

## Ghi chú cho agent

- Chỉ hỏi các câu thực sự làm thay đổi phạm vi và không lặp lại điều đã có trong yêu cầu/đã phủ định.
- Nếu người dùng đã nêu rõ lựa chọn tương ứng với một câu hỏi ở trên, không hỏi lại câu đó.
- Điều chỉnh thuật ngữ và ví dụ theo đúng ý tưởng cụ thể của người dùng.
