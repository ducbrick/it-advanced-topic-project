# Kịch bản dự án Nhóm 4 (Bản hoàn thiện có sản phẩm & số liệu thực nghiệm) — Vietnamese AI Coding Prompt Optimizer

**Môn học:** Các vấn đề hiện đại trong Công nghệ thông tin  
**Hình thức trình bày:** Một người trình bày trong khoảng 8 phút, thao tác trực tiếp trên **Website Demo Local** ở Slide 8 (`http://localhost:8501`) và trình bày số liệu đánh giá thực tế trên 20 ca độc lập ở Slide 9.  
**Sản phẩm bàn giao đi kèm:** Mã nguồn Web Demo (`app.py`, `optimizer/`), Kho dữ liệu chuẩn Slide 7 (`data/`), Bộ 20 ca kiểm thử độc lập & kết quả chấm (`evaluation/`), Báo cáo đánh giá chi tiết (`BAO_CAO_DANH_GIA.md`).

---

## Phần 1 — Kịch bản thuyết trình hoàn chỉnh (0:00–8:00)

### Slide 1 · Mở đầu · 0:00–0:30

> Em chào thầy cô và các bạn. Giả sử em nhắn cho AI đúng một câu “Làm giúp mình một web bán quần áo đẹp, chạy trên điện thoại”. Nếu AI trả về một trang có ảnh và giá sản phẩm, em đã có thứ mình cần chưa? Với người muốn trưng bày bộ sưu tập thì có thể đã đủ. Với chủ shop muốn khách chọn đồ và đặt mua thì còn thiếu cả một quy trình. Đó là bài toán nhóm 4 chọn cho đề tài này.

### Slide 2 · Yêu cầu bị hiểu khác nhau ở đâu? · 0:30–1:15

> Bây giờ chủ shop bổ sung “có giỏ hàng”. Nghe đã cụ thể hơn, nhưng hãy thử hình dung một khách thêm áo vào giỏ rồi tải lại trang. Chiếc áo có còn trong giỏ không? Nếu chủ shop mong là còn, mà người lập trình chỉ lưu tạm trong lúc mở trang, cả hai đều hiểu cụm “có giỏ hàng” theo cách hợp lý nhưng sản phẩm vẫn sai kỳ vọng.
>
> Một điểm khác là thanh toán. Có shop muốn nhận đơn rồi gọi lại, có shop cần khách trả tiền ngay. Chọn sai ở đây có thể khiến cả luồng mua hàng phải làm lại. Nhóm đặt câu hỏi nghiên cứu như sau: Từ một mô tả tiếng Việt đời thường, làm sao tạo được một yêu cầu đủ rõ để AI lập trình và người dùng cùng hiểu kết quả cần đạt?

### Slide 3 · Bốn cách tiếp cận · 1:15–2:05

> Nếu đưa chủ shop một biểu mẫu, nhóm có thể bảo đảm luôn có mục “nền tảng” và “tính năng”. Khó ở chỗ người dùng có thể vẫn chưa biết điền gì vào “ràng buộc”. Nếu nhờ một mô hình ngôn ngữ viết lại, câu chữ sẽ tự nhiên hơn, nhưng mô hình có thể tự thêm thanh toán online vì thường thấy tính năng đó ở các website bán hàng.
>
> Cách thứ ba là hỏi đáp. Câu hỏi “Khách có cần trả tiền ngay trên web không?” dễ trả lời và làm rõ được phạm vi. Tuy nhiên, nếu công cụ hỏi cả màu từng nút trước khi cho thấy kết quả, người dùng sẽ mất thời gian. Cách thứ tư là tra cứu quy tắc và mẫu theo loại sản phẩm. Cách này gợi được những điểm thường bị bỏ sót, với điều kiện kho mẫu được biên soạn tốt. Nhóm kết hợp các cách trên và giao cho mỗi cách một nhiệm vụ cụ thể.

### Slide 4 · Nhóm chọn giải pháp nào? · 2:05–2:50

> Quy tắc giúp nhận ra những cách viết như “đt” là “điện thoại” trong ngữ cảnh “chạy trên đt”, khác với “số điện thoại” trong “nhập đt khách”. Kho mẫu cho biết một yêu cầu về giỏ hàng thường cần mô tả thao tác thêm, sửa số lượng và xóa. Agent xử lý ngôn ngữ sẽ diễn đạt các ý đã thu thập thành prompt có cấu trúc.
>
> Có một quyết định phải để chủ shop đưa ra. Mẫu có nhắc tới thanh toán chỉ có nghĩa đây là điều đáng hỏi. Công cụ chỉ ghi thanh toán thành chức năng phải làm khi người dùng xác nhận. Mỗi yêu cầu được hỏi tối đa ba ý quan trọng. Các lựa chọn còn lại được ghi rõ là giả định để người dùng sửa. Toàn bộ công cụ được nhóm triển khai chạy trực tiếp trên máy cục bộ.

### Slide 5 · Một yêu cầu đi qua hệ thống như thế nào? · 2:50–3:40

> Khi người dùng bấm bắt đầu, hệ thống nhận nguyên văn yêu cầu. Bước hai nhận diện đây là website thương mại điện tử và đánh dấu các điểm còn thiếu. Bước ba chọn những câu hỏi có khả năng làm thay đổi chức năng. Nếu người dùng đã ghi “chỉ làm giỏ hàng, chưa cần thanh toán”, hệ thống giữ nguyên câu trả lời đó và tự động bỏ qua câu hỏi về thanh toán.
>
> Sau khi làm rõ, bước bốn lấy các quy tắc và mặc định có giải thích liên quan. Bước năm dùng Agent để ghép thông tin thành sáu mục: mục tiêu, nền tảng, tính năng, ràng buộc đã xác nhận, giả định có thể sửa và tiêu chí nghiệm thu. Bước sáu hậu kiểm lại với yêu cầu gốc và các câu trả lời trước khi hiển thị để người dùng đọc, sửa và sao chép.

### Slide 6 · Phạm vi của bản đầu tiên · 3:40–4:15

> Bộ sản phẩm nhóm bàn giao gồm website demo chạy local bằng Streamlit, bộ quy tắc tri thức tiếng Việt và báo cáo đánh giá thực nghiệm. Trên website, người dùng nhập yêu cầu, trả lời tối đa ba câu hỏi nếu cần rồi chỉnh sửa và sao chép prompt để đưa sang công cụ lập trình.
>
> Việc tự sinh mã cửa hàng thật, triển khai cửa hàng lên mạng hay huấn luyện lại mô hình đều nằm ngoài phạm vi bản đầu tiên. Điều nhóm kiểm chứng trước là bản mô tả sau xử lý có giúp người dùng nói đúng, đủ ý và kiểm tra được kết quả hay không.

### Slide 7 · Chuẩn bị dữ liệu · 4:15–5:00

> Nhóm đã xây dựng bộ dữ liệu đúng chỉ tiêu đề ra gồm 50 yêu cầu tiếng Việt đời thường, 105 từ viết tắt và thuật ngữ theo ngữ cảnh, 14 loại sản phẩm chính (kèm kho quy tắc xử lý các trường hợp ngoại lệ và ngoài danh mục), 18 mặc định có thể giải thích được và 20 prompt mẫu.
>
> Riêng 20 tình huống kiểm thử từ `TC-01` đến `TC-20` được tách độc lập hoàn toàn và kiểm tra tự động bằng mã kiểm thử để không trùng bất kỳ câu nào với kho mẫu mà Agent được đọc. Ví dụ, bài toán cửa hàng quần áo dùng làm mẫu minh họa ngay sau đây hoàn toàn không nằm trong 20 ca tính điểm.

### Slide 8 · Demo trực tiếp trên Website “Giỏ hàng có còn sau khi tải lại?” · 5:00–7:00

**Chuẩn bị trước giờ trình bày:** Chạy sẵn `Khoi_dong_ung_dung.bat` để mở sẵn tab trình duyệt `http://localhost:8501`.

| Thời gian | Thao tác trên ứng dụng Web (`http://localhost:8501`) | Lời dẫn trực tiếp |
|---|---|---|
| 5:00–5:20 | Bấm gợi ý mẫu **🛍️ Web bán quần áo** (hiện câu *“Làm web bán quần áo đẹp xịn chạy trên điện thoại, có giỏ hàng.”*), rồi bấm **🔍 Phân tích & Làm rõ yêu cầu**. | “Chủ shop đã nói rõ sản phẩm, thiết bị và một tính năng. Em bấm phân tích. Hệ thống nhận diện đây là web thương mại điện tử và hỏi đúng ba điều ảnh hưởng trực tiếp đến những gì lập trình viên phải xây.” |
| 5:20–5:50 | Giữ/chọn lần lượt 3 đáp án trên giao diện rồi bấm **✨ Tạo bản Prompt hoàn chỉnh**. | “Em đóng vai chủ shop. Khách chỉ cần chọn đồ, chưa thanh toán trên web. Shop dùng danh sách sản phẩm có sẵn. Riêng giỏ hàng phải còn khi khách tải lại trang.” |
| 5:50–6:20 | Trỏ chuột vào mục `## Tính năng` và bước 2, 3 của `## Tiêu chí nghiệm thu` ở khung xem trước bên phải. | “Đây là chỗ câu trả lời thứ ba đi vào prompt. Bây giờ mình có thể thử bằng một thao tác cụ thể: thêm một áo, đổi số lượng thành 2, tải lại trang và xem giỏ còn đúng 2 áo hay không.” |
| 6:20–6:45 | Chọn mục **🎨 Đổi nhanh phong cách màu sắc giao diện** → *“Sáng rõ: Nền trắng, chữ đen, nút chính màu xanh đậm”* và bấm **Áp dụng phong cách màu này** (hoặc gõ sửa trực tiếp ở khung bên trái). | “Từ ‘đẹp xịn’ mang tính cá nhân nên được đặt ở mục Giả định có thể sửa. Chủ shop có thể thay ngay bằng màu nhận diện mình muốn trước khi giao việc.” |
| 6:45–7:00 | Bấm nút **📋 Sao chép Prompt**, mở mục **📋 Khung nháp kiểm tra nội dung vừa sao chép**, nhấn `Ctrl+V` và chỉ vào dòng màu xanh đậm vừa đổi. | “Bản sao đã mang theo đúng màu chủ shop vừa chọn. Đến đây nhóm có một prompt sẵn sàng giao cho công cụ lập trình, cùng các bước nghiệm thu mà khách thực sự quan tâm.” |

### Slide 9 · Kết quả đánh giá thực nghiệm và kết thúc · 7:00–8:00

> Để trả lời câu hỏi nghiên cứu, nhóm đã chạy đánh giá trên 20 tình huống độc lập theo thang 8 điểm gồm bốn tiêu chí: đủ ý, rõ ràng, ít giả định thiếu căn cứ và khả thi. Kết quả trung bình tăng từ **3,20 trên 8** ở yêu cầu gốc lên **7,75 trên 8** sau tối ưu, cải thiện ở cả 20 ca và vượt mức **3,85 trên 8** của phương án chỉ điền một biểu mẫu tĩnh chung.
>
> Khi tách riêng 3 ca người dùng đã viết đủ thông tin ngay từ đầu, công cụ không hỏi câu nào mà điểm trung bình vẫn tăng từ **6,33 lên 7,67** nhờ chuẩn hóa từ viết tắt và viết tiêu chí nghiệm thu đo được. Với 17 ca thiếu thông tin, việc hỏi trung bình **2,59 câu** giúp điểm tăng từ **2,65 lên 7,76**.
>
> Nhóm cũng ghi nhận thẳng thắn hai hạn chế thực tế: ở ca `TC-13`, câu tổng hợp giữ đúng cơ chế đồng hồ đếm ngược tự nộp bài nhưng làm rơi con số cụ thể “20 phút” trong câu gốc dài; và ở ca `TC-20` khi người dùng gộp ba bài toán bán hàng, đặt lịch workshop và tích điểm trong cùng một câu, trần tối đa ba câu hỏi chưa hỏi sâu được công thức đổi điểm phụ nên chỉ đạt 6 trên 8 điểm. Mục tiêu cuối cùng đạt được là giúp người dùng đọc prompt và xác nhận “đúng, đây là thứ tôi muốn xây”, đồng thời người lập trình biết kiểm tra sản phẩm bằng cách nào. Em cảm ơn thầy cô và các bạn.

---

## Phần 2 — Bảng tóm tắt số liệu nhanh để trả lời câu hỏi phản biện

### 1. Vì sao chỉ hỏi tối đa ba ý?
- Đây là giới hạn trải nghiệm nhóm chọn cho MVP để tránh biến bước làm rõ thành cuộc khảo sát dài. Hệ thống sắp xếp câu hỏi theo trọng số ảnh hưởng tới phạm vi và tự động bỏ qua câu đã được trả lời/phủ định trong yêu cầu gốc (như `TC-02`, `TC-08`, `TC-16`).
- Nếu người dùng bỏ qua một câu hỏi (như `TC-04`) hoặc yêu cầu lai ghép nhiều miền vượt quá 3 câu hỏi (như `TC-20`), hệ thống ghi rõ nhãn `[Cần xác nhận]` trong mục `## Giả định có thể sửa` chứ tuyệt đối không tự thêm thành chức năng bắt buộc.

### 2. Nếu chỉ dùng một prompt mẫu tĩnh thì sao?
- Nhóm đã chạy phép thử đối chứng này trên cùng 20 ca kiểm thử với cùng câu gốc và cùng các câu trả lời đã thu thập (`evaluation/evaluator.py`):
  - **Chỉ dùng 1 Prompt mẫu tĩnh:** `3.85 / 8.0` (bị `0.00 / 2.0` ở tiêu chí *Ít giả định thiếu căn cứ* do câu chữ mẫu chung *"có đầy đủ chức năng thường gặp"* mở đường cho AI tự thêm thanh toán/đăng nhập, và thiếu tiêu chí nghiệm thu theo miền).
  - **Hệ thống Nhóm 4:** `7.75 / 8.0` (`+3.90 điểm` so với mẫu tĩnh).

### 3. Prompt đạt điểm cao có chứng minh code sinh ra chạy đúng ngay không?
- Điểm `7.75 / 8.0` đánh giá **chất lượng đặc tả đầu vào** (đủ ý, rõ hành vi, không bịa phạm vi và có điều kiện kiểm thử).
- Muốn đo chất lượng mã nguồn sinh ra ở bước nghiên cứu tiếp theo, cần đưa cặp Prompt gốc và Prompt sau tối ưu vào cùng một công cụ AI lập trình cố định, sau đó thực thi chính 4 bước trong mục `## Tiêu chí nghiệm thu` trên ứng dụng đầu ra để đo tỷ lệ vượt kiểm thử thực tế.
