# PT-03 — Hệ thống đặt lịch hẹn dịch vụ (Booking / Spa / Phòng khám / Sân bóng)

**Từ khóa gợi ý nhận diện:** đặt lịch, đăng ký lịch, đk lịch, lịch hẹn, lịch tư vấn, slot, booking, lịch khám, phòng khám, nha khoa, cắt tóc, barber, spa, đặt sân, sân cầu lông, sân bóng

**Nền tảng mặc định:** Website đáp ứng (Responsive Web) dùng tốt trên cả điện thoại và máy tính.

## Quy tắc nghiệp vụ cốt lõi

- Hiển thị ngày và các khung giờ trống, chặn đặt trùng cùng khung giờ đã kín.
- Hiển thị tóm tắt thông tin lịch hẹn gồm dịch vụ, ngày giờ và số điện thoại khách.

## Gợi ý câu hỏi làm rõ (tham khảo, không phải giới hạn — có thể hỏi thêm câu khác phù hợp)

### slot_conflict — Một khung giờ có nhận nhiều khách cùng lúc hay chỉ 1 khách duy nhất?
- Mỗi khung giờ / mỗi sân chỉ nhận 1 lượt đặt, đặt rồi phải khóa khung giờ đó.
- Cho phép nhiều khách đặt cùng khung giờ theo giới hạn số chỗ tối đa.

*Nếu người dùng bỏ qua:* Chưa chốt quy tắc giới hạn số khách trên mỗi khung giờ.

### deposit_payment — Khách đặt lịch có phải đặt cọc tiền trực tuyến không?
- Không cần đặt cọc, chỉ lưu thông tin hẹn và số điện thoại xác nhận.
- Có hiển thị hướng dẫn chuyển khoản cọc và trạng thái Chờ xác nhận.

*Nếu người dùng bỏ qua:* Chưa chốt yêu cầu đặt cọc; bản đầu không bắt buộc tích hợp thu tiền cọc.

### cancel_reschedule — Khách hoặc quản lý có cần tra cứu lại lịch để hủy / dời giờ hẹn không?
- Có, cho tra cứu bằng số điện thoại hoặc màn hình quản lý để hủy lịch.
- Chưa cần, bản đầu chỉ tập trung luồng đặt lịch mới.

*Nếu người dùng bỏ qua:* Chưa xác nhận luồng hủy/dời lịch sau khi đặt.

## Ghi chú cho agent

- Chỉ hỏi các câu thực sự làm thay đổi phạm vi và không lặp lại điều đã có trong yêu cầu/đã phủ định.
- Nếu người dùng đã nêu rõ lựa chọn tương ứng với một câu hỏi ở trên, không hỏi lại câu đó.
- Điều chỉnh thuật ngữ và ví dụ theo đúng ý tưởng cụ thể của người dùng.
