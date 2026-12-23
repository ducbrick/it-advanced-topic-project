# PT-01 — Website cửa hàng thương mại điện tử (E-commerce)

**Từ khóa gợi ý nhận diện:** bán quần áo, bán áo, bán giày, bán hàng, shop, cửa hàng, giỏ hàng, bán mỹ phẩm, bán sách, bán phụ kiện, bán đồ, mua hàng

**Nền tảng mặc định:** Website ưu tiên trình duyệt trên điện thoại và tương thích máy tính.

## Quy tắc nghiệp vụ cốt lõi

- Hiển thị danh sách sản phẩm gồm ảnh, tên, giá và màn hình xem chi tiết sản phẩm.
- Giỏ hàng cần hỗ trợ thêm sản phẩm, tăng/giảm số lượng, xóa mặt hàng và tính tổng tiền tạm tính.
- Không tự động ép tích hợp cổng thanh toán trực tuyến nếu chủ shop chưa xác nhận.

## Gợi ý câu hỏi làm rõ (tham khảo, không phải giới hạn — có thể hỏi thêm câu khác phù hợp)

### payment_flow — Khách có cần thanh toán trực tuyến ngay trên web không?
- Chưa cần. Bản đầu chỉ cho xem sản phẩm và dùng giỏ hàng.
- Chỉ cần gửi form đặt hàng (tên, SĐT, địa chỉ) để shop gọi xác nhận / COD.
- Có, cần mô phỏng bước chọn chuyển khoản QR hoặc thanh toán trực tuyến.

*Nếu người dùng bỏ qua:* Chưa chốt luồng thanh toán trực tuyến; bản đầu chưa đưa cổng thanh toán vào danh sách bắt buộc.

### admin_catalog — Shop có cần màn hình riêng để tự thêm, sửa sản phẩm không?
- Chưa. Dùng danh sách sản phẩm mẫu có sẵn.
- Có, cần trang quản trị đơn giản để thêm/sửa/xóa sản phẩm.

*Nếu người dùng bỏ qua:* Chưa chốt trang quản trị sản phẩm; đề xuất dùng dữ liệu sản phẩm mẫu JSON để chạy bản đầu.

### cart_persistence — Sau khi tải lại trang trên cùng trình duyệt, khách có cần thấy lại giỏ hàng không?
- Có, giữ cả sản phẩm và số lượng đã chọn.
- Không cần, chỉ cần lưu tạm trong phiên mở trang hiện tại.

*Nếu người dùng bỏ qua:* Chưa xác nhận việc giữ giỏ hàng sau khi tải lại trang; cần hỏi chủ shop trước khi chốt nghiệm thu.

## Ghi chú cho agent

- Chỉ hỏi các câu thực sự làm thay đổi phạm vi và không lặp lại điều đã có trong yêu cầu/đã phủ định.
- Nếu người dùng đã nêu rõ lựa chọn tương ứng với một câu hỏi ở trên, không hỏi lại câu đó.
- Điều chỉnh thuật ngữ và ví dụ theo đúng ý tưởng cụ thể của người dùng.
