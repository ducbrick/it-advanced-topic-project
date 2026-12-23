# PT-11 — Hệ thống quản lý lớp học / điểm danh / câu lạc bộ sinh viên

**Từ khóa gợi ý nhận diện:** điểm danh, lớp học, quản lý lớp, học viên, huấn luyện viên, sinh viên, học sinh, quản lý điểm, câu lạc bộ, clb, học phí, gia sư

**Nền tảng mặc định:** Website dùng trên máy tính xách tay của giáo viên/ban chủ nhiệm và điện thoại.

## Quy tắc nghiệp vụ cốt lõi

- Quản lý danh sách học viên (mã, họ tên, liên hệ) và ghi nhận trạng thái theo từng buổi hoặc bảng điểm.

## Gợi ý câu hỏi làm rõ (tham khảo, không phải giới hạn — có thể hỏi thêm câu khác phù hợp)

### class_main_flow — Nghiệp vụ chính cần ưu tiên nhất trong bản đầu là gì?
- Điểm danh Có mặt / Vắng / Đi muộn theo từng buổi học và thống kê tỷ lệ chuyên cần.
- Nhập điểm thành phần, tự tính điểm trung bình và xếp loại học viên.
- Quản lý thu học phí / quỹ lớp theo từng đợt.

*Nếu người dùng bỏ qua:* Chưa chốt phân hệ trọng tâm (điểm danh, tính điểm hay học phí).

### student_portal — Công cụ chỉ dành cho người quản lý nhập liệu hay học viên cũng tự vào tra cứu?
- Chỉ dành cho giáo viên / ban chủ nhiệm thao tác quản lý.
- Cho phép học viên nhập mã số để tra cứu kết quả của mình (chỉ xem).

*Nếu người dùng bỏ qua:* Chưa xác nhận cổng tra cứu riêng cho học viên.

### import_roster — Danh sách lớp ban đầu được đưa vào hệ thống bằng cách nào?
- Hỗ trợ nhập nhanh từ tệp CSV/Excel danh sách lớp và thêm lẻ từng người.
- Nhập từng học viên qua biểu mẫu kèm danh sách mẫu có sẵn.

*Nếu người dùng bỏ qua:* Chưa chốt tính năng nhập hàng loạt danh sách lớp từ tệp bảng tính.

## Ghi chú cho agent

- Chỉ hỏi các câu thực sự làm thay đổi phạm vi và không lặp lại điều đã có trong yêu cầu/đã phủ định.
- Nếu người dùng đã nêu rõ lựa chọn tương ứng với một câu hỏi ở trên, không hỏi lại câu đó.
- Điều chỉnh thuật ngữ và ví dụ theo đúng ý tưởng cụ thể của người dùng.
