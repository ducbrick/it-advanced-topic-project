# Chính sách hỏi làm rõ phạm vi

Mục tiêu của bước hỏi làm rõ là chốt **phạm vi bản đầu tiên (MVP)** và **cách kiểm thử**, không phải thu thập mọi chi tiết kỹ thuật.

## Quy tắc bắt buộc

- **Tự quyết định số câu hỏi** phù hợp với độ phức tạp của yêu cầu. Không có giới hạn cố định:
  - Nếu yêu cầu đã đủ rõ để viết đặc tả tốt thì trả về danh sách câu hỏi rỗng (0 câu).
  - Với yêu cầu đơn giản, có thể chỉ cần 1–3 câu.
  - Với yêu cầu phức tạp, nhiều luồng hoặc còn thiếu nhiều quyết định phạm vi quan trọng, có thể hỏi nhiều hơn (ví dụ 4–8 câu) miễn là mỗi câu thực sự cần thiết.
  - Không hỏi cho đủ số lượng và không hỏi các câu vụn vặt không ảnh hưởng đến phạm vi/nghiệm thu.
- Chỉ hỏi những quyết định **làm thay đổi phạm vi chức năng hoặc tiêu chí nghiệm thu**.
- **Không hỏi lại** điều người dùng đã nêu rõ hoặc đã phủ định.
  - Ví dụ: câu gốc có "chưa cần thanh toán", "không làm trang admin", "không cần đăng nhập" thì không hỏi về các chủ đề đó nữa.
- Mỗi câu có **2–4 lựa chọn** ngắn gọn (khoảng 5–20 từ), dễ hiểu với người không chuyên, các lựa chọn không trùng nhau.
- Ưu tiên hỏi theo thứ tự:
  1. Luồng nghiệp vụ chính và đối tượng sử dụng.
  2. Phạm vi tính năng lớn: thanh toán/đặt cọc, quản trị dữ liệu, lưu trữ sau tải lại trang, màn hình phụ.
  3. Các quyết định phụ nhưng vẫn làm thay đổi đáng kể sản phẩm: phân quyền, thông báo, nhập/xuất dữ liệu, bộ lọc/tìm kiếm, dữ liệu khởi tạo.
  4. Cách kiểm thử hoặc dữ liệu khởi tạo cho bản đầu.
- Không hỏi câu kỹ thuật thuần túy mà người dùng phổ thông không biết (ví dụ: "chọn framework gì?", "dùng REST hay GraphQL?").
- Nếu sản phẩm thuộc loại đặc biệt (ví dụ chỉ là công cụ tính toán, game, blog), chỉ hỏi các điểm thực sự cần thiết cho loại đó.

## Bộ câu hỏi gợi ý theo chủ đề

Dùng khi cần hỏi thêm ngoài các câu gợi ý trong `products/*.md`. Chỉ chọn những câu phù hợp và chưa được người dùng trả lời:

- **Nền tảng/thiết bị:** "Bạn muốn dùng chủ yếu trên điện thoại, máy tính hay cả hai?"
- **Lưu trữ dữ liệu:** "Dữ liệu có cần giữ lại sau khi tải lại trang/đóng trình duyệt không? Lưu trên trình duyệt hay tệp/cơ sở dữ liệu trên máy?"
- **Đăng nhập/phân quyền:** "Có cần đăng nhập không? Chỉ một người dùng hay nhiều vai trò (quản trị/khách/nhân viên)?"
- **Quản trị/nhập liệu:** "Bạn muốn tự thêm/sửa/xóa dữ liệu trên giao diện quản trị hay dùng dữ liệu mẫu có sẵn?"
- **Thanh toán/đặt cọc:** "Bản đầu có cần thanh toán/đặt cọc trực tuyến không, hay chỉ lưu yêu cầu để liên hệ?"
- **Thông báo/nhắc việc:** "Có cần nhắc lịch, cảnh báo khi vượt ngưỡng hoặc gửi thông báo cho ai không?"
- **Tìm kiếm/lọc/sắp xếp:** "Người dùng cần tìm kiếm, lọc hay sắp xếp theo tiêu chí nào?"
- **Nhập/xuất dữ liệu:** "Có cần nhập từ tệp CSV/Excel hoặc xuất báo cáo ra tệp không?"
- **Kiểm tra dữ liệu/trạng thái lỗi:** "Khi nhập thiếu/sai dữ liệu hoặc danh sách trống thì cần báo lỗi/hiển thị thế nào?"
- **Phạm vi mở rộng:** "Bản đầu chỉ tập trung luồng chính nào, và tính năng nào để sau?"
- **Dữ liệu mẫu/bàn giao:** "Bạn muốn có sẵn dữ liệu mẫu để chạy thử ngay không? Cần kèm hướng dẫn chạy local không?"
- **Giao diện/trải nghiệm:** "Có yêu cầu đặc biệt về màu sắc, bố cục di động hay phong cách hiển thị không?"
- **Xử lý trùng/đồng thời:** "Nếu nhiều người cùng đặt một khung giờ/mặt hàng, cần chặn trùng hay cho phép đến giới hạn nào?"
- **Báo cáo/thống kê:** "Có cần màn hình thống kê, biểu đồ hoặc báo cáo tổng hợp không?"
- **Thiết bị/phần cứng ngoài:** "Có cần kết nối cảm biến, máy in, thanh toán hay dịch vụ bên ngoài nào không?"

## Ví dụ câu hỏi tốt

- "Khách có cần thanh toán trực tuyến ngay trên web không?" — lựa chọn: chưa cần/chỉ form COD/dùng cổng mô phỏng.
- "Có cần trang quản trị để tự thêm/sửa sản phẩm không?" — lựa chọn: dùng dữ liệu mẫu/có trang quản trị đơn giản.
- "Sau khi tải lại trang, giỏ hàng có cần giữ nguyên không?" — lựa chọn: giữ nguyên/không cần.

## Ví dụ câu hỏi kém (tránh)

- "Bạn muốn dùng React hay Vue?" — quá kỹ thuật, không đổi phạm vi.
- Hỏi "Có cần thanh toán không?" khi câu gốc đã ghi "chưa cần thanh toán" — hỏi lặp lại.
- Hỏi cả chục câu vụn vặt (màu nút, font chữ, tên biến...) — làm người dùng mệt và không thay đổi phạm vi/nghiệm thu.

## Cách dùng câu trả lời ở bước viết Prompt cuối

- Nếu người dùng bỏ qua câu hỏi (giá trị `__SKIP__` hoặc để trống): đưa nội dung sang mục `## Giả định có thể sửa` với nhãn `[Cần xác nhận]`, không tự coi là yêu cầu bắt buộc.
- Nếu người dùng trả lời phủ định ("chưa cần", "không làm"): ghi vào `## Ràng buộc đã xác nhận` và không thêm chức năng đó vào `## Tính năng`.
- Nếu người dùng trả lời khẳng định: cụ thể hóa thành tính năng và tiêu chí nghiệm thu quan sát được.
