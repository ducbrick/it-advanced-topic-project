# PromptCraft VN — Knowledge Base

Đây là kho tri thức dạng văn bản thuần (Markdown) mà AI Agent được phép đọc để tư vấn và viết đặc tả Prompt cho người dùng Việt Nam.

## Cách sử dụng kho tri thức

- Bạn chỉ có quyền **đọc** thư mục này. Không cần sửa hay tạo tệp.
- Bắt đầu bằng cách xem cấu trúc thư mục (`directory_tree` hoặc `list_directory`) nếu cần.
- Với một yêu cầu mới:
  1. Đọc `clarification-policy.md` để biết cách đặt câu hỏi làm rõ.
  2. Nhận diện loại sản phẩm gần nhất và đọc tệp tương ứng trong `products/`.
  3. Đọc `defaults.md` để biết các mặc định hợp lý có thể ghi vào mục "Giả định có thể sửa".
  4. Đọc `exceptions.md` nếu yêu cầu có dấu hiệu mơ hồ, mâu thuẫn, phi phần mềm, nhạy cảm hoặc ngoài danh mục sản phẩm.
  5. Xem `examples.md` để tham khảo giọng văn và cấu trúc bản Prompt cuối.
- Không cần đọc hết mọi tệp; chỉ đọc những tệp liên quan đến yêu cầu hiện tại.

## Danh mục tệp

- `clarification-policy.md` — Nguyên tắc hỏi làm rõ phạm vi (agent tự quyết định số câu phù hợp), tránh hỏi lại điều người dùng đã nói hoặc đã phủ định.
- `defaults.md` — Các giả định mặc định hợp lý (giao diện, lưu trữ, tiền tệ, ngày giờ, tệp CSV...).
- `exceptions.md` — Quy tắc xử lý yêu cầu độc hại, chào hỏi, phi phần mềm, quá chung, mâu thuẫn hoặc quá lớn.
- `products/` — Playbook cho từng loại sản phẩm (14 nhóm chính + ngoài danh mục).
- `examples.md` — Ví dụ bản Prompt tốt và ví dụ cần tránh.

## Lưu ý chung

- Luôn trả lời bằng tiếng Việt, giữ giọng văn rõ ràng, trang trọng nhưng gần gũi.
- Không tự thêm tính năng ngoài phạm vi người dùng đã nêu hoặc đã loại trừ.
- Không tự bịa tên thư viện/dịch vụ trả phí bắt buộc; ưu tiên giải pháp chạy cục bộ đơn giản cho bản đầu tiên (MVP).
