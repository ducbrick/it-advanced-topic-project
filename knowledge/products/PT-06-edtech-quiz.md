# PT-06 — Website học tập / Ôn từ vựng Flashcard & Thi trắc nghiệm (EdTech / Quiz)

**Từ khóa gợi ý nhận diện:** học từ vựng, flashcard, trắc nghiệm, quiz, ôn thi, luyện đề, tiếng anh, chấm điểm, câu hỏi

**Nền tảng mặc định:** Website tương thích điện thoại và máy tính xách tay.

## Quy tắc nghiệp vụ cốt lõi

- Hiển thị từng câu hỏi hoặc danh sách câu, chấm điểm tự động và cho xem đáp án đúng sau khi nộp.
- Cho phép lật mặt trước/mặt sau thẻ và đánh dấu Đã thuộc / Chưa thuộc.

## Gợi ý câu hỏi làm rõ (tham khảo, không phải giới hạn — có thể hỏi thêm câu khác phù hợp)

### content_import — Bộ câu hỏi / thẻ từ vựng được lấy từ đâu?
- Dùng bộ dữ liệu mẫu có sẵn kèm chức năng tự thêm/nhập từ tệp CSV/JSON.
- Chỉ dùng bộ câu hỏi cố định có sẵn để luyện tập ngay.

*Nếu người dùng bỏ qua:* Chưa chốt nguồn nhập câu hỏi mở rộng; đề xuất nạp sẵn dữ liệu mẫu JSON.

### exam_timer — Bài làm có cần đồng hồ đếm ngược tự động thu bài khi hết giờ không?
- Có đồng hồ đếm ngược và tự nộp bài khi về 00:00.
- Không giới hạn thời gian, người học tự bấm nộp hoặc lật thẻ tự do.

*Nếu người dùng bỏ qua:* Chưa chốt chế độ giới hạn thời gian làm bài.

### history_progress — Có cần lưu lại lịch sử điểm các lần làm hoặc danh sách câu làm sai để ôn lại không?
- Có, lưu lịch sử điểm và lọc riêng các câu sai / từ chưa thuộc trên trình duyệt.
- Chưa cần lưu lịch sử, chấm điểm xong trong lượt hiện tại là đủ.

*Nếu người dùng bỏ qua:* Chưa xác nhận việc lưu tiến độ ôn tập qua các lần mở trang.

## Ghi chú cho agent

- Chỉ hỏi các câu thực sự làm thay đổi phạm vi và không lặp lại điều đã có trong yêu cầu/đã phủ định.
- Nếu người dùng đã nêu rõ lựa chọn tương ứng với một câu hỏi ở trên, không hỏi lại câu đó.
- Điều chỉnh thuật ngữ và ví dụ theo đúng ý tưởng cụ thể của người dùng.
