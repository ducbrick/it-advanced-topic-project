# PT-10 — Bảng điều khiển phân tích dữ liệu / Báo cáo trực quan (Dashboard / Analytics)

**Từ khóa gợi ý nhận diện:** dashboard, bảng điều khiển, biểu đồ, phân tích dữ liệu, báo cáo doanh số, trực quan hóa, kpi, thống kê số liệu

**Nền tảng mặc định:** Ứng dụng web ưu tiên màn hình rộng máy tính để quan sát bảng biểu và đồ thị.

## Quy tắc nghiệp vụ cốt lõi

- Hiển thị hàng thẻ chỉ số tổng quan (KPI cards), ít nhất 2 biểu đồ trực quan và bảng dữ liệu chi tiết đồng bộ theo bộ lọc.

## Gợi ý câu hỏi làm rõ (tham khảo, không phải giới hạn — có thể hỏi thêm câu khác phù hợp)

### data_source_db — Nguồn dữ liệu đưa vào Dashboard lấy từ đâu?
- Cho phép người dùng tải lên tệp CSV/Excel và kèm sẵn 1 tệp dữ liệu mẫu để xem ngay.
- Đọc cố định từ cơ sở dữ liệu / tệp dữ liệu nội bộ định sẵn.

*Nếu người dùng bỏ qua:* Chưa chốt nguồn nạp dữ liệu cho bảng điều khiển.

### filter_dimensions — Người xem cần lọc số liệu theo những chiều thông tin nào?
- Lọc theo khoảng thời gian (từ ngày - đến ngày) và danh mục/khu vực.
- Chỉ cần xem tổng hợp toàn bộ tệp dữ liệu và tìm kiếm trên bảng.

*Nếu người dùng bỏ qua:* Chưa chốt các tiêu chí lọc chéo cho biểu đồ.

### export_report_db — Sau khi lọc xong, người dùng có cần tải bảng kết quả đã lọc về máy không?
- Có, cho xuất bảng dữ liệu đang lọc ra tệp CSV.
- Chưa cần, chỉ cần xem trực tiếp trên màn hình.

*Nếu người dùng bỏ qua:* Chưa xác nhận yêu cầu xuất tệp sau khi lọc.

## Ghi chú cho agent

- Chỉ hỏi các câu thực sự làm thay đổi phạm vi và không lặp lại điều đã có trong yêu cầu/đã phủ định.
- Nếu người dùng đã nêu rõ lựa chọn tương ứng với một câu hỏi ở trên, không hỏi lại câu đó.
- Điều chỉnh thuật ngữ và ví dụ theo đúng ý tưởng cụ thể của người dùng.
