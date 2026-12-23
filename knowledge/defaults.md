# Các giả định mặc định có thể giải thích

Đây là các mặc định hợp lý cho một bản đầu tiên (MVP). Khi đưa vào bản Prompt cuối, ghi chúng ở mục `## Giả định có thể sửa`, nêu ngắn gọn lý do và cách người dùng có thể đổi.

## DEF-01 — Giao diện sáng dễ đọc cho mô tả cảm tính ('đẹp', 'xịn')

- **Áp dụng khi:** Người dùng dùng từ cảm tính như 'đẹp', 'xịn', 'gọn' mà chưa nêu bảng màu
- **Đề xuất:** Đề xuất dùng nền sáng, ảnh sản phẩm/khối nội dung lớn, độ tương phản chữ cao và nút hành động chính nổi bật.
- **Lý do:** Từ 'đẹp xịn' mang tính cá nhân; nền sáng giúp dễ kiểm tra bố cục ban đầu và tránh lạm dụng màu gây rối mắt.
- **Cách đổi:** Người dùng có thể sửa trực tiếp dòng giả định thành mã màu nhận diện riêng (ví dụ: nền trắng, chữ đen, nút xanh đậm).

## DEF-02 — Lưu dữ liệu trình duyệt bằng localStorage

- **Áp dụng khi:** Người dùng cần giữ giỏ hàng/công việc sau khi tải lại trang nhưng chưa chỉ định công nghệ lưu trữ
- **Đề xuất:** Đề xuất lưu trạng thái bằng localStorage của trình duyệt.
- **Lý do:** Đáp ứng yêu cầu giữ dữ liệu sau khi nhấn tải lại trang (F5) trên cùng trình duyệt mà không bắt buộc dựng máy chủ cơ sở dữ liệu phức tạp ở bản đầu.
- **Cách đổi:** Đổi thành SQLite hoặc REST API nếu muốn đồng bộ dữ liệu giữa nhiều thiết bị khác nhau.

## DEF-03 — Dữ liệu mẫu khởi tạo sẵn (8–12 bản ghi tiếng Việt)

- **Áp dụng khi:** Người dùng chưa có tệp dữ liệu thật hoặc chưa làm trang quản trị
- **Đề xuất:** Tạo sẵn tệp dữ liệu mẫu JSON gồm 8–12 mục tiếng Việt sát thực tế để chạy và kiểm thử ngay khi mở trang.
- **Lý do:** Giúp người dùng và lập trình viên nhìn thấy ngay bố cục danh sách, tìm kiếm và giỏ hàng thay vì một màn hình trắng trống rỗng.
- **Cách đổi:** Ghi rõ số lượng, danh mục mặt hàng riêng của shop hoặc yêu cầu thêm chức năng nhập từ CSV.

## DEF-04 — Chuẩn chiều rộng di động 360px không cuộn ngang

- **Áp dụng khi:** Yêu cầu có nhắc 'điện thoại', 'mobile', 'đt' hoặc ưu tiên khách lẻ
- **Đề xuất:** Kiểm tra hiển thị chuẩn ở khung nhìn rộng 360px, kích thước nút bấm tối thiểu 40px và không bị tràn cuộn ngang.
- **Lý do:** 360px là chiều rộng phổ biến của phần lớn điện thoại phổ thông tại Việt Nam; biến yêu cầu 'chạy trên điện thoại' thành tiêu chí nghiệm thu đo được.
- **Cách đổi:** Đổi sang ưu tiên màn hình rộng 1280px nếu công cụ chỉ dùng trên máy tính văn phòng.

## DEF-05 — Định dạng tiền tệ Việt Nam Đồng (VNĐ)

- **Áp dụng khi:** Ứng dụng có hiển thị giá bán, tổng tiền, thu chi hoặc hóa đơn
- **Đề xuất:** Định dạng số tiền có dấu chấm phân cách hàng nghìn kèm đơn vị 'đ' hoặc 'VNĐ' (ví dụ: 250.000 đ).
- **Lý do:** Tránh nhầm lẫn số 0 khi đọc giá hàng trăm nghìn hoặc hàng triệu đồng trong ngữ cảnh người dùng Việt Nam.
- **Cách đổi:** Sửa thành USD hoặc đơn vị tiền tệ khác nếu bán hàng quốc tế.

## DEF-06 — Định dạng ngày giờ chuẩn Việt Nam (DD/MM/YYYY)

- **Áp dụng khi:** Hệ thống có lịch hẹn, hạn hoàn thành hoặc lịch sử giao dịch
- **Đề xuất:** Hiển thị ngày tháng theo định dạng Ngày/Tháng/Năm (DD/MM/YYYY) và múi giờ 24h.
- **Lý do:** Tránh nhầm lẫn ngày và tháng kiểu Mỹ (MM/DD/YYYY) khi đặt lịch hẹn hoặc xem báo cáo.
- **Cách đổi:** Có thể đổi sang YYYY-MM-DD nếu phục vụ xuất dữ liệu kỹ thuật.

## DEF-07 — Mở quyền truy cập trực tiếp không bắt đăng nhập ở bản MVP

- **Áp dụng khi:** Người dùng không yêu cầu tài khoản cá nhân hay phân quyền nhiều người
- **Đề xuất:** Cho phép mở ứng dụng và thao tác ngay vào luồng chính, chưa bắt buộc màn hình đăng ký/đăng nhập.
- **Lý do:** Giảm rào cản dùng thử và giữ tập trung vào chức năng cốt lõi của bản đầu tiên.
- **Cách đổi:** Yêu cầu bổ sung màn hình đăng nhập email/mật khẩu nếu cần bảo mật dữ liệu riêng tư.

## DEF-08 — Kiểm tra hợp lệ biểu mẫu và thông báo tiếng Việt rõ ràng

- **Áp dụng khi:** Có biểu mẫu nhập thông tin, số lượng hoặc số tiền
- **Đề xuất:** Chặn gửi biểu mẫu rỗng, chặn số lượng/giá trị âm và hiển thị câu báo lỗi tiếng Việt ngay cạnh ô nhập.
- **Lý do:** Ngăn dữ liệu rác làm hỏng phép tính tổng tiền hoặc lịch hẹn mà người dùng phổ thông vẫn hiểu lý do.
- **Cách đổi:** Bổ sung quy tắc kiểm tra riêng (ví dụ: số điện thoại đúng 10 chữ số bắt đầu bằng số 0).

## DEF-09 — Hiển thị trạng thái trống (Empty State) có hướng dẫn

- **Áp dụng khi:** Giỏ hàng, danh sách việc hoặc kết quả tìm kiếm không có phần tử nào
- **Đề xuất:** Hiển thị thông báo rõ trạng thái trống (ví dụ: 'Giỏ hàng đang trống') kèm nút quay lại danh sách hoặc thêm mới.
- **Lý do:** Giúp phân biệt rõ giữa việc xóa thành công về rỗng với lỗi không tải được giao diện.
- **Cách đổi:** Tùy chỉnh câu thông báo theo giọng điệu thương hiệu.

## DEF-10 — Xác nhận trước khi xóa dữ liệu quan trọng

- **Áp dụng khi:** Có thao tác xóa đơn hàng, xóa lịch hẹn, xóa khoản thu chi hoặc làm trống toàn bộ danh sách
- **Đề xuất:** Hiển thị bước hỏi xác nhận ngắn trước khi xóa vĩnh viễn bản ghi quan trọng.
- **Lý do:** Hạn chế thao tác bấm nhầm trên màn hình cảm ứng điện thoại.
- **Cách đổi:** Bỏ bước hỏi xác nhận nếu muốn xóa tức thì 1 chạm cho các mục nhỏ.

## DEF-11 — Tìm kiếm tiếng Việt không phân biệt hoa thường và dấu

- **Áp dụng khi:** Có thanh tìm kiếm sản phẩm, học viên hoặc bài viết
- **Đề xuất:** Đề xuất hỗ trợ tìm từ khóa không phân biệt chữ hoa/thường và khớp được cả khi gõ tiếng Việt không dấu.
- **Lý do:** Người dùng trên điện thoại thường gõ nhanh không dấu (ví dụ gõ 'ao thun' vẫn tìm thấy 'Áo thun').
- **Cách đổi:** Giữ tìm kiếm khớp chính xác ký tự nếu làm tra cứu mã định danh.

## DEF-12 — Gợi ý bộ thao tác chuẩn theo mẫu cửa hàng (Xem - Chi tiết - Sửa/Xóa giỏ)

- **Áp dụng khi:** Loại sản phẩm là cửa hàng trực tuyến có giỏ hàng
- **Đề xuất:** Bao gồm danh sách sản phẩm, xem chi tiết mặt hàng và các thao tác thêm, đổi số lượng, xóa trong giỏ.
- **Lý do:** Nếu chỉ có nút 'Thêm vào giỏ' mà không sửa/xóa được thì khách bấm nhầm sẽ không tự điều chỉnh được đơn.
- **Cách đổi:** Có thể lược bỏ trang chi tiết riêng nếu chỉ bán ít mặt hàng trên cùng 1 trang.

## DEF-13 — Chạy độc lập trên máy cục bộ kèm tài liệu README

- **Áp dụng khi:** Mọi dự án sinh mã cho bản đầu tiên
- **Đề xuất:** Yêu cầu bàn giao kèm hướng dẫn cài đặt, lệnh chạy local từng bước và kịch bản tự kiểm tra tính năng.
- **Lý do:** Đảm bảo người nhận code chạy lại được ngay trên máy cá nhân mà không tốn phí thuê máy chủ đám mây.
- **Cách đổi:** Bổ sung yêu cầu Dockerfile hoặc cấu hình triển khai Vercel/Render nếu muốn đưa lên mạng.

## DEF-14 — Không tự ý gọi dịch vụ trả phí bên thứ ba

- **Áp dụng khi:** Người dùng không chỉ định cổng SMS, Email API hay cổng thanh toán thương mại
- **Đề xuất:** Không tích hợp các API trả phí cần khóa bí mật bên ngoài; dùng giao diện mô phỏng hoặc lưu cục bộ.
- **Lý do:** Tránh sinh ra mã nguồn bị lỗi ngay khi chạy thử vì thiếu API Key thương mại.
- **Cách đổi:** Cung cấp rõ tên nhà cung cấp (ví dụ: PayOS, SendGrid) nếu thực sự muốn kết nối thật.

## DEF-15 — Lưu tệp SQLite cục bộ cho bài toán nhiều bảng liên kết

- **Áp dụng khi:** Bài toán quản lý kho, lớp học hoặc thu chi có yêu cầu lưu bền vững trên máy tính
- **Đề xuất:** Đề xuất dùng SQLite sẵn có trong Python/hệ thống thay vì cài đặt máy chủ MySQL/PostgreSQL rời.
- **Lý do:** SQLite lưu gọn trong 1 tệp trên ổ cứng, không cần cấu hình dịch vụ chạy nền phức tạp.
- **Cách đổi:** Đổi sang PostgreSQL/MySQL nếu triển khai cho nhiều máy trạm truy cập đồng thời.

## DEF-16 — Xuất tệp CSV mã hóa UTF-8 có BOM cho Excel tiếng Việt

- **Áp dụng khi:** Người dùng yêu cầu xuất báo cáo Excel / CSV tiếng Việt
- **Đề xuất:** Xuất tệp CSV chuẩn mã hóa UTF-8-SIG (có BOM) để mở trực tiếp bằng Microsoft Excel không bị lỗi font chữ tiếng Việt.
- **Lý do:** Lỗi vỡ dấu tiếng Việt khi mở CSV bằng Excel là lỗi thực tế rất phổ biến.
- **Cách đổi:** Đổi sang thư viện xuất tệp .xlsx nguyên bản nếu cần định dạng nhiều trang tính.

## DEF-17 — Phản hồi trạng thái tức thì sau thao tác người dùng

- **Áp dụng khi:** Người dùng bấm Thêm vào giỏ, Lưu công việc hoặc Đặt lịch
- **Đề xuất:** Hiển thị thông báo ngắn (toast/badge cập nhật số lượng) ngay khi bấm nút thành công.
- **Lý do:** Nếu bấm Thêm vào giỏ mà giao diện đứng yên không đổi số lượng trên biểu tượng giỏ, khách sẽ tưởng nút bị hỏng và bấm lặp nhiều lần.
- **Cách đổi:** Đổi thành chuyển thẳng sang trang giỏ hàng ngay khi bấm Mua ngay.

## DEF-18 — Tách bạch mục 'Cần xác nhận' khi người dùng bỏ qua câu hỏi

- **Áp dụng khi:** Người dùng để trống hoặc bấm bỏ qua một câu hỏi làm rõ phạm vi
- **Đề xuất:** Ghi rõ điểm chưa trả lời vào mục 'Giả định có thể sửa / Cần xác nhận' và không đưa tính năng đó vào danh sách bắt buộc xây dựng.
- **Lý do:** Tuân thủ nguyên tắc không đoán mò thay quyết định kinh doanh của chủ sản phẩm.
- **Cách đổi:** Trả lời bổ sung hoặc xóa dòng xác nhận nếu xác định không cần tính năng đó.
