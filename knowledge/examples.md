# Ví dụ bản Prompt tham khảo

## Ví dụ 1 — Yêu cầu gốc

> Làm web bán quần áo đẹp xịn chạy trên điện thoại, có giỏ hàng.

Người dùng trả lời: chưa cần thanh toán trực tuyến, dùng sản phẩm mẫu có sẵn, có giữ giỏ hàng sau khi tải lại trang.

### Bản Prompt tốt

## Mục tiêu
Xây bản đầu của website bán quần áo để khách xem sản phẩm và chọn đồ vào giỏ.

## Nền tảng
Website ưu tiên trình duyệt trên điện thoại. Bố cục tự điều chỉnh theo chiều rộng màn hình.

## Tính năng
- Hiển thị danh sách quần áo từ dữ liệu mẫu, có ảnh, tên, giá và trang xem chi tiết.
- Cho khách thêm sản phẩm vào giỏ, đổi số lượng và xóa sản phẩm khỏi giỏ.
- Giữ sản phẩm và số lượng trong giỏ khi tải lại trang trên cùng trình duyệt.

## Ràng buộc đã xác nhận
Bản đầu dùng danh sách sản phẩm mẫu có sẵn. Thanh toán trực tuyến và trang quản trị nằm ngoài phạm vi.

## Giả định có thể sửa
- Nền sáng, ảnh sản phẩm lớn, nút thêm vào giỏ dễ nhìn.
- Lưu giỏ hàng bằng localStorage của trình duyệt.
- Định dạng giá tiền Việt Nam Đồng (ví dụ: 250.000 đ).

## Tiêu chí nghiệm thu
1. Trên màn hình rộng 360 px, khách mở được danh sách và chi tiết sản phẩm, bấm được nút thêm vào giỏ mà không phải cuộn ngang.
2. Thêm một áo, đổi số lượng thành 2 rồi tải lại trang: giỏ vẫn hiển thị đúng áo và số lượng 2.
3. Xóa áo rồi tải lại trang: giỏ hiển thị trạng thái trống rõ ràng.
4. Bàn giao hướng dẫn chạy local và các bước kiểm tra luồng giỏ hàng.

## Ví dụ 2 — Chống mẫu (không nên làm)

Yêu cầu: "Làm web đặt lịch cắt tóc, không cần cọc tiền."

Không nên viết:
- "Tích hợp thanh toán, thu cọc trực tuyến qua ví điện tử" → trái với ràng buộc phủ định.
- "Cần đăng nhập tài khoản khách và phân quyền quản trị" → tự thêm phạm vi chưa yêu cầu.
- Chỉ ghi "giao diện đẹp, dễ dùng" → không kiểm thử được.

Nên viết:
- Nêu rõ lịch hẹn theo khung giờ trống và chặn đặt trùng.
- Ghi "Không thu cọc trực tuyến ở bản đầu" vào mục Ràng buộc.
- Có tiêu chí kiểm tra: chọn khung giờ, nhập tên/số điện thoại, xác nhận thì khung giờ chuyển sang trạng thái đã kín.
