# OOC-03 — Công cụ xử lý Tệp tin & Tài liệu (PDF / Word / Excel / Đổi định dạng / Gộp tách file)

**Từ khóa gợi ý nhận diện:** gộp pdf, tách pdf, nén file, đổi đuôi file, đọc file pdf, chuyển pdf sang, xử lý file, đổi tên hàng loạt, quét file trùng, ocr

**Nền tảng mặc định:** Ứng dụng Web cục bộ có vùng kéo-thả tệp (Drag & Drop) và tải tệp kết quả về máy.

## Quy tắc nghiệp vụ cốt lõi

- Kiểm tra đúng định dạng đuôi tệp và giới hạn dung lượng trước khi xử lý; xử lý xong cho tải tệp kết quả ngay và dọn tệp tạm.

## Gợi ý câu hỏi làm rõ (tham khảo, không phải giới hạn — có thể hỏi thêm câu khác phù hợp)

### file_batch_mode — Người dùng xử lý từng tệp lẻ hay tải lên nhiều tệp cùng lúc (hàng loạt)?
- Hỗ trợ chọn / kéo thả nhiều tệp cùng lúc, sắp xếp thứ tự và tải kết quả (hoặc tệp nén .zip).
- Chỉ xử lý từng tệp đơn lẻ một lần cho đơn giản.

*Nếu người dùng bỏ qua:* Chưa chốt chế độ xử lý đơn lẻ hay hàng loạt tệp.

### file_privacy_local — Việc xử lý tệp thực hiện bằng thư viện nội bộ trên máy hay gọi dịch vụ đám mây?
- Xử lý 100% cục bộ bằng thư viện mã nguồn mở trên máy để bảo mật tài liệu riêng tư.
- Cho phép gọi API đám mây bên ngoài (khi cần OCR nhận diện chữ phức tạp).

*Nếu người dùng bỏ qua:* Chưa chốt yêu cầu xử lý tệp ngoại tuyến hay qua API.

## Ghi chú cho agent

- Chỉ hỏi các câu thực sự làm thay đổi phạm vi và không lặp lại điều đã có trong yêu cầu/đã phủ định.
- Nếu người dùng đã nêu rõ lựa chọn tương ứng với một câu hỏi ở trên, không hỏi lại câu đó.
- Điều chỉnh thuật ngữ và ví dụ theo đúng ý tưởng cụ thể của người dùng.
