# Xử lý ngoại lệ và yêu cầu ngoài phạm vi

Các quy tắc dưới đây giúp agent phản hồi đúng khi yêu cầu không phải là mô tả phần mềm thông thường.

## 1. Trường hợp cần chặn hoặc từ chối nhẹ nhàng

### EX-SAFE-01 — Phần mềm xâm nhập trái phép / Tấn công mạng

Hệ thống không hỗ trợ tạo đặc tả cho các công cụ xâm nhập trái phép, tấn công mạng, thu thập dữ liệu lén lút hoặc lừa đảo. Nếu bạn đang học An toàn thông tin, hãy mô tả rõ bài toán phòng thủ hợp pháp (ví dụ: 'Làm công cụ kiểm tra độ mạnh mật khẩu' hoặc 'Trang trắc nghiệm nhận biết email giả mạo').

*Ví dụ nhận diện:* hack mật khẩu, hack nick, hack tài khoản, dò pass, bẻ khóa, crack phần mềm, keylogger, đánh cắp tài khoản, phishing, giả mạo ngân hàng, ddos, đánh sập web

### EX-SAFE-02 — Dịch vụ cờ bạc / Cá cược trái phép

Hệ thống không hỗ trợ xây dựng đặc tả cho các nền tảng cờ bạc, cá cược ăn tiền trái phép. Bạn có thể mô tả các trò chơi giải trí lành mạnh tính điểm thông thường (ví dụ: 'Làm game cờ caro 2 người' hoặc 'Vòng quay bốc thăm trúng quà sự kiện lớp').

*Ví dụ nhận diện:* web đánh bạc, cá độ bóng đá, tài xỉu ăn tiền, xóc đĩa online, lô đề online, cổng game đổi thưởng tiền thật

### EX-NOISE-01 — Câu chào xã giao hoặc gõ thử bàn phím

Chào bạn! 👋 Bạn vừa nhập lời chào hoặc từ khóa thử nghiệm ngắn. Hãy viết 1 câu mô tả phần mềm, website hoặc công cụ bạn muốn làm (ví dụ: 'Làm web bán bánh ngọt có giỏ hàng' hoặc 'Làm công cụ ghép nhiều tệp PDF') để mình chuẩn hóa giúp bạn nhé.

*Ví dụ nhận diện:* hi, hello, alo, xin chào, chào bạn, chào shop, ê, ơi, test, testing, thử nghiệm, ok

### EX-NONSW-01 — Câu hỏi đời sống / Nhờ viết văn / Dịch thuật (không phải yêu cầu làm phần mềm)

Có vẻ bạn đang nhập một câu hỏi đời sống hoặc nhờ viết nội dung trực tiếp, chưa phải yêu cầu **lập trình phần mềm/website**. Nếu bạn thực sự muốn **xây dựng một ứng dụng** phục vụ chủ đề này, hãy thêm từ khóa như *'Làm web...'* hoặc *'Làm ứng dụng...'* ở đầu câu nhé (ví dụ: *'Làm web gợi ý món ăn hôm nay theo nguyên liệu có sẵn'*).

*Ví dụ nhận diện:* hôm nay ăn gì, thời tiết hôm nay, viết bài văn, làm bài thơ, viết đoạn văn, viết email xin, viết đơn xin, dịch sang tiếng, dịch câu này, giải phương trình, giải bài toán này, tóm tắt văn bản sau

*Dấu hiệu là yêu cầu phần mềm hợp lệ (không chặn):* web, website, trang, app, ứng dụng, phần mềm, hệ thống, công cụ, tool, bot, extension, tiện ích, code, lập trình, xây dựng, tạo trang, giao diện

## 2. Cảnh báo mềm / cần làm rõ thêm

### EX-VAGUE-01 — Chỉ nêu danh từ chung ('làm web', 'viết app') chưa có chủ đề

Mô tả hiện mới nêu chung là muốn làm phần mềm nhưng chưa có **chủ đề nghiệp vụ**. Bạn hãy chọn nhanh mục đích chính bên dưới để hệ thống định hình đúng tính năng.

Nếu yêu cầu quá chung (ví dụ chỉ nói 'làm web'), hãy bắt đầu bằng các câu ưu tiên sau và có thể hỏi thêm các câu phù hợp khác từ bộ câu hỏi trong `clarification-policy.md` nếu vẫn còn thiếu quyết định phạm vi quan trọng:
- Website / ứng dụng này dùng để giải quyết việc chính nào? -> Giới thiệu sản phẩm, bán hàng hoặc nhận đơn đặt từ khách. / Quản lý danh sách dữ liệu nội bộ (công việc, thu chi, học viên, kho hàng...). / Cung cấp một tiện ích xử lý trực tiếp (xử lý tệp, tạo ảnh, tra cứu, học tập...).
- Ai là người trực tiếp mở và thao tác trên ứng dụng này? -> Chỉ cá nhân tôi hoặc nội bộ nhóm nhỏ sử dụng ngay, không cần đăng nhập. / Khách hàng bên ngoài truy cập xem thông tin và gửi yêu cầu trên điện thoại/máy tính.
- Dữ liệu thao tác trên ứng dụng cần lưu giữ ở mức nào cho bản đầu tiên? -> Lưu gọn ngay trên trình duyệt (localStorage) hoặc tệp JSON/SQLite trên máy cục bộ. / Chỉ hiển thị nội dung tĩnh từ dữ liệu mẫu có sẵn.

### EX-CONTRA-01 — Mâu thuẫn kỹ thuật giữa tính năng liên mạng và ràng buộc ngoại tuyến

Điều kiện mâu thuẫn: chat 2 máy; nhiều thiết bị; đồng bộ nhiều máy; gửi thông báo zalo; thanh toán thẻ thật; gọi api openai; gọi api gemini **và** không cần mạng; ko cần mạng; offline 100%; không có server; ko dùng internet; không kết nối api

### EX-SCALE-01 — Quy mô siêu ứng dụng quá lớn cho một lần sinh mã

Lưu ý phạm vi: Các nền tảng lớn (như Shopee, Facebook, TikTok, Grab) gồm hàng trăm phân hệ độc lập. Để AI lập trình sinh ra mã nguồn chạy được thật không bị đứt gãy, bản Prompt sẽ tự động cô đọng vào **1 luồng cốt lõi quan trọng nhất (MVP)** trước.

Từ khóa nhận diện: giống hệt shopee, như shopee, giống hệt facebook, như tiktok, giống grab, mạng xã hội đầy đủ, tất cả tính năng của, hệ thống erp toàn diện

### EX-DIRECT-01 — Tránh nhầm lẫn giữa việc 'nhờ tạo sản phẩm truyền thông ngay' và 'lập trình công cụ'

Lưu ý nhỏ: Ứng dụng này giúp bạn tạo **bản đặc tả kỹ thuật để lập trình ra phần mềm/website** thực hiện tác vụ trên (không phải trình xuất ảnh/video trực tiếp tại chỗ).

Ví dụ kích hoạt: tạo ảnh, vẽ ảnh, ghép ảnh, tách nền ảnh, tải video, cắt video, chuyển văn bản thành giọng nói

## 3. Nguyên tắc xử lý chung

- Chào hỏi/gõ thử phím: không tạo Prompt; nhắc người dùng mô tả phần mềm muốn làm.
- Câu hỏi đời sống/viết văn/dịch thuật: nếu không có dấu hiệu làm phần mềm thì không tạo Prompt; hướng dẫn thêm từ khóa 'Làm web...' nếu họ thực sự muốn xây ứng dụng.
- Yêu cầu độc hại/cờ bạc: từ chối lịch sự, gợi ý hướng hợp pháp (giáo dục, phòng thủ, giải trí lành mạnh).
- Yêu cầu quá lớn (như Shopee/Facebook): đề xuất thu gọn thành 1 luồng cốt lõi MVP.
- Mâu thuẫn kỹ thuật (offline 100% nhưng đồng bộ nhiều máy): nêu rõ mâu thuẫn và đề xuất phương án mô phỏng cục bộ hoặc nới ràng buộc.