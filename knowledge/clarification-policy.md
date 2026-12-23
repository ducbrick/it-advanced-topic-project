# Chính sách hỏi làm rõ phạm vi

Mục tiêu của bước hỏi làm rõ là chốt **phạm vi bản đầu tiên (MVP)** và **cách kiểm thử**, không phải thu thập mọi chi tiết kỹ thuật.

## Quy tắc bắt buộc

- Hỏi **tối đa 3 câu**. Nếu yêu cầu đã đủ rõ để viết đặc tả tốt thì trả về danh sách câu hỏi rỗng.
- Chỉ hỏi những quyết định **làm thay đổi phạm vi chức năng hoặc tiêu chí nghiệm thu**.
- **Không hỏi lại** điều người dùng đã nêu rõ hoặc đã phủ định.
  - Ví dụ: câu gốc có "chưa cần thanh toán", "không làm trang admin", "không cần đăng nhập" thì không hỏi về các chủ đề đó nữa.
- Mỗi câu có **2–4 lựa chọn** ngắn gọn (khoảng 5–20 từ), dễ hiểu với người không chuyên, các lựa chọn không trùng nhau.
- Ưu tiên hỏi theo thứ tự:
  1. Luồng nghiệp vụ chính và đối tượng sử dụng.
  2. Phạm vi tính năng lớn: thanh toán/đặt cọc, quản trị dữ liệu, lưu trữ sau tải lại trang, màn hình phụ.
  3. Cách kiểm thử hoặc dữ liệu khởi tạo cho bản đầu.
- Không hỏi câu kỹ thuật thuần túy mà người dùng phổ thông không biết (ví dụ: "chọn framework gì?", "dùng REST hay GraphQL?").
- Nếu sản phẩm thuộc loại đặc biệt (ví dụ chỉ là công cụ tính toán, game, blog), chỉ hỏi các điểm thực sự cần thiết cho loại đó.

## Ví dụ câu hỏi tốt

- "Khách có cần thanh toán trực tuyến ngay trên web không?" — lựa chọn: chưa cần/chỉ form COD/dùng cổng mô phỏng.
- "Có cần trang quản trị để tự thêm/sửa sản phẩm không?" — lựa chọn: dùng dữ liệu mẫu/có trang quản trị đơn giản.
- "Sau khi tải lại trang, giỏ hàng có cần giữ nguyên không?" — lựa chọn: giữ nguyên/không cần.

## Ví dụ câu hỏi kém (tránh)

- "Bạn muốn dùng React hay Vue?" — quá kỹ thuật, không đổi phạm vi.
- Hỏi "Có cần thanh toán không?" khi câu gốc đã ghi "chưa cần thanh toán" — hỏi lặp lại.
- Hỏi 6–7 câu liên tiếp — vượt giới hạn và làm người dùng mệt.

## Cách dùng câu trả lời ở bước viết Prompt cuối

- Nếu người dùng bỏ qua câu hỏi (giá trị `__SKIP__` hoặc để trống): đưa nội dung sang mục `## Giả định có thể sửa` với nhãn `[Cần xác nhận]`, không tự coi là yêu cầu bắt buộc.
- Nếu người dùng trả lời phủ định ("chưa cần", "không làm"): ghi vào `## Ràng buộc đã xác nhận` và không thêm chức năng đó vào `## Tính năng`.
- Nếu người dùng trả lời khẳng định: cụ thể hóa thành tính năng và tiêu chí nghiệm thu quan sát được.
