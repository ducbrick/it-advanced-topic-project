# PT-02 — Website đặt món ăn uống / Quán cà phê - trà sữa (F&B Ordering)

**Từ khóa gợi ý nhận diện:** quán cà phê, trà sữa, nước ép, đồ uống, sinh tố, quán nước, đặt món, gọi món, gọi phở, thực đơn, quán ăn, nhà hàng, menu, bán đồ ăn, topping

**Nền tảng mặc định:** Website di động quét mã tại bàn hoặc đặt mang đi trên trình duyệt điện thoại.

## Quy tắc nghiệp vụ cốt lõi

- Phân nhóm thực đơn theo danh mục (Cà phê, Trà, Bánh...) kèm giá rõ ràng.
- Hỗ trợ ghi chú khẩu vị (ít đá, ít đường) hoặc chọn kích cỡ khi thêm món.

## Gợi ý câu hỏi làm rõ (tham khảo, không phải giới hạn — có thể hỏi thêm câu khác phù hợp)

### dining_mode — Khách đặt món để phục vụ tại bàn hay giao mang đi?
- Ngồi tại quán: khách nhập số bàn và gửi danh sách món cho quầy.
- Giao mang đi: khách nhập tên, số điện thoại và địa chỉ nhận.
- Chỉ làm thực đơn điện tử xem giá, chưa cần nút gửi đơn.

*Nếu người dùng bỏ qua:* Chưa chốt hình thức phục vụ tại bàn hay giao đi.

### item_options — Mỗi món có cần chọn size, mức đường/đá hoặc topping cộng thêm tiền không?
- Có, cho chọn size (S/M/L), mức đá/đường và tính cộng giá tự động.
- Chưa cần cấu hình phức tạp, chỉ cần 1 ô ghi chú tự do cho từng món.

*Nếu người dùng bỏ qua:* Chưa chốt cấu hình biến thể size/topping; tạm đề xuất ô ghi chú món.

### staff_screen — Quán có cần màn hình riêng cho nhân viên xem và đổi trạng thái đơn vừa đặt không?
- Có, cần màn hình quầy pha chế xem đơn mới và đánh dấu Hoàn thành.
- Chưa cần, bản đầu chỉ làm giao diện phía khách đặt món.

*Nếu người dùng bỏ qua:* Chưa xác nhận màn hình xử lý đơn cho nhân viên quầy.

## Ghi chú cho agent

- Chỉ hỏi các câu thực sự làm thay đổi phạm vi và không lặp lại điều đã có trong yêu cầu/đã phủ định.
- Nếu người dùng đã nêu rõ lựa chọn tương ứng với một câu hỏi ở trên, không hỏi lại câu đó.
- Điều chỉnh thuật ngữ và ví dụ theo đúng ý tưởng cụ thể của người dùng.
