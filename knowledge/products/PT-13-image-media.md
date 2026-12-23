# PT-13 — Công cụ Tạo ảnh / Chỉnh sửa ảnh & Xử lý đa phương tiện (Image & Media Tool)

**Từ khóa gợi ý nhận diện:** tạo ảnh, sinh ảnh, vẽ ảnh, ghép ảnh, chỉnh ảnh, chỉnh sửa ảnh, sửa ảnh, xóa phông, xóa nền, nén ảnh, đổi đuôi ảnh, chèn chữ, tạo banner, tạo poster, thumbnail, ảnh ai

**Nền tảng mặc định:** Ứng dụng web chạy trên trình duyệt máy tính và điện thoại, hỗ trợ xem trước và tải ảnh trực tiếp.

## Quy tắc nghiệp vụ cốt lõi

- Hiển thị khung xem trước (preview) ảnh trực quan trước khi xuất và cho phép tải tệp ảnh kết quả về máy.
- Kiểm tra định dạng/dung lượng tệp tải lên hoặc câu mô tả không được để trống và báo trạng thái đang xử lý rõ ràng.

## Gợi ý câu hỏi làm rõ (tham khảo, không phải giới hạn — có thể hỏi thêm câu khác phù hợp)

### image_generation_mode — Bạn muốn ứng dụng tạo hoặc xử lý ảnh theo hình thức nào?
- Nhập câu mô tả văn bản (prompt) để gọi mô hình AI sinh ảnh mới.
- Tải ảnh có sẵn lên để cắt ghép khung, chỉnh màu, chèn chữ hoặc đổi kích thước ngay trên trình duyệt.
- Điền thông tin vào biểu mẫu để tự động xuất ảnh banner / thẻ / chứng chỉ theo mẫu có sẵn.

*Nếu người dùng bỏ qua:* Chưa chốt cơ chế tạo ảnh (dùng AI sinh ảnh từ chữ hay xử lý/ghép ảnh trên trình duyệt).

### image_output_spec — Ảnh đầu ra cần hỗ trợ chọn tỷ lệ khung hình và định dạng tải về như thế nào?
- Cho chọn tỷ lệ phổ biến (Vuông 1:1, Ngang 16:9, Dọc 9:16) và tải về tệp PNG/JPG chất lượng cao.
- Chỉ cần xuất 1 kích thước chuẩn mặc định dạng PNG cho gọn nhẹ.

*Nếu người dùng bỏ qua:* Chưa chốt tùy chọn tỷ lệ khung hình ảnh đầu ra; đề xuất mặc định PNG tỷ lệ 1:1.

### image_gallery_history — Người dùng có cần xem lại danh sách các ảnh vừa tạo trong phiên làm việc không?
- Có, hiển thị bộ sưu tập các ảnh vừa tạo bên dưới để so sánh và tải lại khi cần.
- Chưa cần lưu bộ sưu tập, chỉ cần xem và tải ảnh hiện tại.

*Nếu người dùng bỏ qua:* Chưa xác nhận tính năng lưu bộ sưu tập ảnh vừa tạo.

## Ghi chú cho agent

- Chỉ hỏi các câu thực sự làm thay đổi phạm vi và không lặp lại điều đã có trong yêu cầu/đã phủ định.
- Nếu người dùng đã nêu rõ lựa chọn tương ứng với một câu hỏi ở trên, không hỏi lại câu đó.
- Điều chỉnh thuật ngữ và ví dụ theo đúng ý tưởng cụ thể của người dùng.
