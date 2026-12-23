# PT-04 — Ứng dụng quản lý công việc / nhắc việc cá nhân & nhóm (To-do / Kanban)

**Từ khóa gợi ý nhận diện:** quản lý công việc, nhắc việc, việc cần làm, todo, to-do, kanban, task, kế hoạch ngày, deadline

**Nền tảng mặc định:** Ứng dụng web chạy trên trình duyệt máy tính và điện thoại.

## Quy tắc nghiệp vụ cốt lõi

- Cho phép thêm công việc mới, đánh dấu hoàn thành, chỉnh sửa tiêu đề và xóa việc.
- Làm nổi bật các đầu việc quá hạn hoặc đến hạn trong ngày.

## Gợi ý câu hỏi làm rõ (tham khảo, không phải giới hạn — có thể hỏi thêm câu khác phù hợp)

### team_or_personal — Công cụ này phục vụ 1 người dùng cá nhân hay chia việc cho nhiều thành viên trong nhóm?
- Cá nhân 1 người dùng, mở lên dùng ngay không cần đăng nhập.
- Làm việc nhóm, cần gắn tên người phụ trách cho từng đầu việc.

*Nếu người dùng bỏ qua:* Chưa xác nhận phạm vi cá nhân hay đa thành viên; ưu tiên đề xuất dùng cá nhân không đăng nhập.

### view_layout — Bạn muốn quản lý theo danh sách kiểm (checklist) hay bảng kéo thả trạng thái (Kanban)?
- Danh sách gọn có lọc theo Tất cả / Đang làm / Đã xong và mức ưu tiên.
- Bảng 3 cột (Cần làm - Đang làm - Hoàn thành) chuyển trạng thái trực quan.

*Nếu người dùng bỏ qua:* Chưa chốt dạng hiển thị danh sách hay bảng cột.

### data_storage_todo — Dữ liệu công việc cần lưu lại như thế nào khi đóng trình duyệt?
- Lưu ngay trên trình duyệt (localStorage) hoặc tệp JSON cục bộ trên máy.
- Lưu vào cơ sở dữ liệu SQLite cục bộ để xuất báo cáo khi cần.

*Nếu người dùng bỏ qua:* Chưa chốt cơ chế lưu trữ; đề xuất lưu localStorage để giữ việc sau khi đóng/mở lại trang.

## Ghi chú cho agent

- Chỉ hỏi các câu thực sự làm thay đổi phạm vi và không lặp lại điều đã có trong yêu cầu/đã phủ định.
- Nếu người dùng đã nêu rõ lựa chọn tương ứng với một câu hỏi ở trên, không hỏi lại câu đó.
- Điều chỉnh thuật ngữ và ví dụ theo đúng ý tưởng cụ thể của người dùng.
