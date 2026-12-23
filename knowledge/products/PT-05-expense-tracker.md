# PT-05 — Ứng dụng quản lý chi tiêu / sổ thu chi cá nhân & hộ kinh doanh

**Từ khóa gợi ý nhận diện:** chi tiêu, thu chi, quản lý tiền, sổ thu chi, ngân sách, tiết kiệm, ghi chép chi tiêu, ví cá nhân

**Nền tảng mặc định:** Website ưu tiên giao diện điện thoại để nhập khoản thu/chi nhanh.

## Quy tắc nghiệp vụ cốt lõi

- Ghi nhận khoản Thu hoặc Chi kèm số tiền, danh mục, ngày phát sinh và ghi chú.
- Tự động tính Tổng thu, Tổng chi và Số dư còn lại theo tháng hoặc khoảng ngày đang chọn.

## Gợi ý câu hỏi làm rõ (tham khảo, không phải giới hạn — có thể hỏi thêm câu khác phù hợp)

### budget_alert — Có cần đặt hạn mức chi tiêu tháng và cảnh báo khi vượt ngân sách không?
- Có, cho nhập hạn mức tháng và đổi màu cảnh báo khi chi vượt ngưỡng.
- Chưa cần, chỉ cần ghi chép thu chi và xem tổng kết số tiền.

*Nếu người dùng bỏ qua:* Chưa xác nhận tính năng cảnh báo hạn mức ngân sách.

### chart_export — Bạn có cần biểu đồ tỷ lệ chi tiêu theo danh mục hoặc xuất file Excel/CSV không?
- Có cả biểu đồ tròn theo danh mục và nút tải file CSV.
- Chỉ cần biểu đồ trực quan ngay trên web, chưa cần xuất file.
- Không cần biểu đồ, chỉ cần bảng lịch sử giao dịch rõ ràng.

*Nếu người dùng bỏ qua:* Chưa chốt yêu cầu biểu đồ và xuất tệp báo cáo.

### multi_wallet — Có cần tách nhiều ví (Tiền mặt, Ngân hàng, Ví điện tử) hay gộp chung 1 sổ?
- Gộp chung 1 sổ thu chi duy nhất cho đơn giản.
- Có tách riêng số dư từng nguồn tiền (Tiền mặt / Tài khoản ngân hàng).

*Nếu người dùng bỏ qua:* Chưa chốt quản lý đa ví; mặc định đề xuất 1 sổ chung.

## Ghi chú cho agent

- Chỉ hỏi các câu thực sự làm thay đổi phạm vi và không lặp lại điều đã có trong yêu cầu/đã phủ định.
- Nếu người dùng đã nêu rõ lựa chọn tương ứng với một câu hỏi ở trên, không hỏi lại câu đó.
- Điều chỉnh thuật ngữ và ví dụ theo đúng ý tưởng cụ thể của người dùng.
