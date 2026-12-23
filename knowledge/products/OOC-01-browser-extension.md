# OOC-01 — Tiện ích mở rộng trình duyệt (Browser Extension / Add-on)

**Từ khóa gợi ý nhận diện:** extension, tiện ích chrome, add-on, plugin trình duyệt, chặn quảng cáo, dịch trang web, bôi đen tra từ

**Nền tảng mặc định:** Tiện ích mở rộng trình duyệt chuẩn Manifest V3 (Chrome / Edge).

## Quy tắc nghiệp vụ cốt lõi

- Bao gồm tệp cấu hình manifest.json (Manifest V3), giao diện popup gọn nhẹ và kịch bản tác động lên trang hiện tại (content script) đúng quyền tối thiểu.

## Gợi ý câu hỏi làm rõ (tham khảo, không phải giới hạn — có thể hỏi thêm câu khác phù hợp)

### ext_trigger — Tiện ích mở rộng kích hoạt bằng thao tác nào của người dùng?
- Bấm vào biểu tượng tiện ích trên thanh công cụ trình duyệt để mở hộp thoại Popup.
- Tự động chạy ngầm hoặc hiện nút nhỏ khi người dùng bôi đen chữ / mở trang web mục tiêu.

*Nếu người dùng bỏ qua:* Chưa chốt cách kích hoạt tiện ích trên trình duyệt.

### ext_storage — Tiện ích có cần lưu lại cài đặt cá nhân của người dùng trên trình duyệt không?
- Có, lưu tùy chọn bật/tắt và cấu hình bằng chrome.storage.local.
- Không cần lưu cấu hình, chạy trực tiếp mỗi khi bấm.

*Nếu người dùng bỏ qua:* Chưa chốt lưu cấu hình tiện ích.

## Ghi chú cho agent

- Chỉ hỏi các câu thực sự làm thay đổi phạm vi và không lặp lại điều đã có trong yêu cầu/đã phủ định.
- Nếu người dùng đã nêu rõ lựa chọn tương ứng với một câu hỏi ở trên, không hỏi lại câu đó.
- Điều chỉnh thuật ngữ và ví dụ theo đúng ý tưởng cụ thể của người dùng.
