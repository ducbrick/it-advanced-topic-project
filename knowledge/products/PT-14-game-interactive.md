# PT-14 — Ứng dụng Trò chơi / Chatbot AI / Tương tác trực tiếp (Game & Interactive App)

**Từ khóa gợi ý nhận diện:** làm game, trò chơi, chatbot, trợ lý ảo, hỏi đáp ai, chat với ai, cờ caro, rắn săn mồi, xếp hình, vòng quay, bốc thăm

**Nền tảng mặc định:** Ứng dụng web tương tác thời gian thực chạy mượt trên trình duyệt máy tính và điện thoại.

## Quy tắc nghiệp vụ cốt lõi

- Phản hồi thao tác tức thì trên giao diện, có nút Bắt đầu mới / Đặt lại phiên và hiển thị rõ trạng thái hoặc điểm số.

## Gợi ý câu hỏi làm rõ (tham khảo, không phải giới hạn — có thể hỏi thêm câu khác phù hợp)

### interaction_mode — Hình thức tương tác chính của người dùng trong ứng dụng là gì?
- Chơi trực tiếp 1 người (hoặc với máy) ngay trên trình duyệt kèm tính điểm.
- Giao diện khung hội thoại nhắn tin hỏi - đáp liên tục có lưu ngữ cảnh cuộc trò chuyện.
- Hai người luân phiên thao tác trực tiếp trên cùng một màn hình thiết bị.

*Nếu người dùng bỏ qua:* Chưa chốt chế độ người chơi / hội thoại chính.

### state_save_gm — Có cần lưu kỷ lục điểm cao nhất hoặc lịch sử các phiên trước trên trình duyệt không?
- Có, lưu điểm cao nhất / lịch sử phiên vào localStorage để mở lại vẫn còn.
- Không cần lưu, đóng trang là làm mới hoàn toàn.

*Nếu người dùng bỏ qua:* Chưa chốt lưu kỷ lục hoặc lịch sử phiên trên trình duyệt.

## Ghi chú cho agent

- Chỉ hỏi các câu thực sự làm thay đổi phạm vi và không lặp lại điều đã có trong yêu cầu/đã phủ định.
- Nếu người dùng đã nêu rõ lựa chọn tương ứng với một câu hỏi ở trên, không hỏi lại câu đó.
- Điều chỉnh thuật ngữ và ví dụ theo đúng ý tưởng cụ thể của người dùng.
