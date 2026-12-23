# OOC-02 — Bot tự động hóa tin nhắn / Cảnh báo (Telegram / Discord / Zalo Bot)

**Từ khóa gợi ý nhận diện:** bot telegram, telegram bot, bot discord, bot nhắc, bot báo giá, bot tự động gửi, webhook

**Nền tảng mặc định:** Dịch vụ kịch bản chạy nền (Python / Node.js) kết nối qua Bot Token trong tệp .env.

## Quy tắc nghiệp vụ cốt lõi

- Đọc khóa Bot Token an toàn từ biến môi trường (.env), hỗ trợ lệnh /start, /help hướng dẫn cú pháp và ghi nhật ký lỗi kết nối.

## Gợi ý câu hỏi làm rõ (tham khảo, không phải giới hạn — có thể hỏi thêm câu khác phù hợp)

### bot_interaction — Bot hoạt động theo lệnh người dùng gõ vào hay tự động gửi tin theo lịch định kỳ?
- Phản hồi ngay khi người dùng gõ câu lệnh (ví dụ: /kiemtra, /them, /thongke).
- Chạy ngầm theo lịch hẹn giờ để tự động gửi bản tin / cảnh báo vào nhóm chat.
- Kết hợp cả hai: vừa nhận lệnh tra cứu vừa tự nhắc theo giờ.

*Nếu người dùng bỏ qua:* Chưa chốt cơ chế phản hồi theo lệnh hay chạy lịch định kỳ của Bot.

### bot_state — Dữ liệu mà Bot quản lý được lưu ở đâu?
- Lưu vào tệp SQLite / JSON cục bộ trên máy chạy Bot.
- Không cần lưu dữ liệu, chỉ tra cứu và trả kết quả tức thời.

*Nếu người dùng bỏ qua:* Chưa chốt nơi lưu trữ trạng thái của Bot.

## Ghi chú cho agent

- Chỉ hỏi các câu thực sự làm thay đổi phạm vi và không lặp lại điều đã có trong yêu cầu/đã phủ định.
- Nếu người dùng đã nêu rõ lựa chọn tương ứng với một câu hỏi ở trên, không hỏi lại câu đó.
- Điều chỉnh thuật ngữ và ví dụ theo đúng ý tưởng cụ thể của người dùng.
