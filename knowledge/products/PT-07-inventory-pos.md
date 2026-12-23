# PT-07 — Phần mềm quản lý kho / bán hàng nội bộ cửa hàng nhỏ (Inventory / Mini POS)

**Từ khóa gợi ý nhận diện:** tồn kho, nhập xuất kho, quản lý kho, thu ngân, pos, tính tiền tại quầy, in hóa đơn, kiểm kho, tạp hóa

**Nền tảng mặc định:** Website màn hình máy tính/máy tính bảng tại quầy thu ngân hoặc kho.

## Quy tắc nghiệp vụ cốt lõi

- Cập nhật chính xác số lượng tồn kho sau mỗi phiếu nhập hoặc đơn bán xuất ra.
- Cảnh báo hoặc chặn xuất bán khi số lượng yêu cầu vượt quá tồn kho hiện có.

## Gợi ý câu hỏi làm rõ (tham khảo, không phải giới hạn — có thể hỏi thêm câu khác phù hợp)

### stock_workflow — Trọng tâm bản đầu là quản lý nhập - xuất tồn kho hay màn hình tính tiền nhanh tại quầy?
- Quản lý danh mục mặt hàng, nhập kho, xuất kho và cảnh báo sắp hết hàng.
- Màn hình thu ngân chọn hàng nhanh, tính tiền thừa cho khách và trừ tồn kho.
- Cả hai luồng cơ bản trên cùng một ứng dụng nội bộ.

*Nếu người dùng bỏ qua:* Chưa chốt ưu tiên giữa nghiệp vụ kiểm kho hay màn hình tính tiền POS.

### auth_roles_inv — Có cần phân quyền đăng nhập riêng giữa Chủ cửa hàng và Nhân viên không?
- Chưa cần đăng nhập phân quyền, dùng nội bộ trên 1 máy của cửa hàng.
- Có phân 2 quyền: Nhân viên chỉ bán/xuất hàng, Chủ shop mới sửa được giá và tồn.

*Nếu người dùng bỏ qua:* Chưa xác nhận phân quyền nhiều tài khoản nội bộ.

### persist_db_inv — Dữ liệu hàng hóa và hóa đơn cần lưu trữ và sao lưu ra sao?
- Lưu SQLite / tệp JSON cục bộ trên máy và cho xuất báo cáo CSV.
- Chỉ dùng dữ liệu tạm trên trình duyệt để trình diễn giao diện.

*Nếu người dùng bỏ qua:* Chưa chốt định dạng lưu trữ lâu dài cho số liệu tồn kho.

## Ghi chú cho agent

- Chỉ hỏi các câu thực sự làm thay đổi phạm vi và không lặp lại điều đã có trong yêu cầu/đã phủ định.
- Nếu người dùng đã nêu rõ lựa chọn tương ứng với một câu hỏi ở trên, không hỏi lại câu đó.
- Điều chỉnh thuật ngữ và ví dụ theo đúng ý tưởng cụ thể của người dùng.
