# Báo cáo Đánh giá Thực nghiệm — Nhóm 4: Vietnamese AI Coding Prompt Optimizer

**Môn học:** Các vấn đề hiện đại trong Công nghệ thông tin  
**Câu hỏi nghiên cứu:** *Từ một mô tả tiếng Việt đời thường, làm sao tạo được một yêu cầu đủ rõ để AI lập trình và người dùng cùng hiểu kết quả cần đạt?*  
**Nguồn dữ liệu thực nghiệm:** [evaluation_results.json](./evaluation/results/evaluation_results.json) · [evaluation_summary.csv](./evaluation/results/evaluation_summary.csv)

---

## 1. Thiết kế thực nghiệm & Đảm bảo tính độc lập dữ liệu

1. **Tách biệt kho tri thức và tập kiểm thử (Slide 7 & Mốc 2):**
   - Kho tri thức mà công cụ được phép đọc nằm trong `data/` gồm: **50** yêu cầu gốc tham khảo, **105** quy tắc từ viết tắt/thuật ngữ theo ngữ cảnh, **14** loại sản phẩm chính (`PT-01` → `PT-14`), **18** mặc định có thể giải thích được, **20** prompt mẫu và bộ quy tắc xử lý ngoại lệ / ngoài danh mục (`exception_rules.json`).
   - Tập kiểm thử gồm **20 tình huống độc lập** (`TC-01` đến `TC-20` trong `evaluation/independent_test_cases_20.json`), được kiểm chứng tự động bằng kiểm thử đơn vị (`pytest`) đảm bảo **độ trùng lặp bằng 0** so với cả 20 prompt mẫu lẫn 50 yêu cầu tham khảo.
2. **Quy trình chạy công bằng với Phiếu ý định (Intent Sheet):**
   - Mỗi ca kiểm thử có một phiếu ý định dành riêng cho bộ chấm (gồm mục tiêu cốt lõi, các tính năng bắt buộc, các điểm loại trừ và kho câu trả lời cho phép).
   - Trong lượt chạy, công cụ tự phân tích câu gốc và chỉ nhận được câu trả lời cho những câu hỏi **thực sự được công cụ chọn hỏi** (tối đa 3 câu).
3. **Ba phiên bản được chấm đối chiếu trên cùng thang 8 điểm:**
   - **Yêu cầu gốc (Raw Request):** Câu tiếng Việt đời thường ban đầu của người dùng.
   - **Phương án đối chứng chỉ dùng 1 Prompt mẫu tĩnh (Static Template Baseline):** Nhận cùng câu gốc và cùng các câu trả lời đã hỏi nhưng chỉ ghép vào một biểu mẫu chung (trả lời câu hỏi phản biện số 2).
   - **Prompt sau tối ưu (Nhóm 4 Pipeline 6 bước):** Kết hợp chuẩn hóa ngữ cảnh, lọc câu hỏi ưu tiên, tra quy tắc miền, giải thích mặc định và hậu kiểm.

---

## 2. Kết quả định lượng tổng hợp trên 20 ca độc lập

### 2.1. Tổng quan điểm số (/8.0)

| Phương án đánh giá | Đủ ý (/2) | Rõ ràng (/2) | Ít giả định thiếu căn cứ (/2) | Khả thi (/2) | Tổng điểm TB (/8.0) | Chênh lệch so với Gốc |
|---|---:|---:|---:|---:|---:|---:|
| **1. Yêu cầu gốc của người dùng** | 0.65 | 0.45 | 1.20 | 0.90 | **3.20** | — |
| **2. Đối chứng: Chỉ dùng 1 Prompt mẫu tĩnh** | 1.60 | 1.00 | 0.00 | 1.25 | **3.85** | +0.65 |
| **3. Prompt sau tối ưu (Nhóm 4)** | **1.85** | **1.95** | **1.95** | **2.00** | **7.75** | **+4.55** |

- **Số ca tăng tổng điểm:** `20 / 20` ca (`100%`).
- **Số ca giữ nguyên hoặc giảm tổng điểm:** `0 / 20` ca.
- **So với phương án chỉ dùng 1 Prompt mẫu tĩnh** (cùng lượng thông tin trả lời): Hệ thống của Nhóm 4 vượt **+3.90 điểm** (`7.75` so với `3.85`), nhờ không dùng câu chữ chung chung (*"có đầy đủ chức năng thường gặp"*) dễ kích thích mô hình sinh mã tự bịa cổng thanh toán/đăng nhập, đồng thời sinh được các bước nghiệm thu cụ thể theo từng loại sản phẩm.

### 2.2. Tách bạch hiệu quả giữa "Diễn đạt lại" và "Hỏi thêm thông tin"

| Nhóm tình huống | Số lượng ca | Số câu hỏi TB | Điểm gốc TB (/8) | Điểm sau tối ưu TB (/8) | Mức tăng TB | Ý nghĩa phân tích |
|---|---:|---:|---:|---:|---:|---|
| **Nhóm đã nêu đủ thông tin (0 câu hỏi)** (`TC-03`, `TC-10`, `TC-13`) | 3 ca | 0.00 | 6.33 | **7.67** | **+1.34** | Đo thuần túy giá trị của **chuẩn hóa từ viết tắt + cấu trúc hóa + viết tiêu chí nghiệm thu quan sát được** (không có thêm dữ liệu mới từ người dùng). |
| **Nhóm thiếu thông tin hoặc có phủ định một phần (1–3 câu hỏi)** | 17 ca | 2.59 | 2.65 | **7.76** | **+5.11** | Đo giá trị kết hợp của **chọn đúng câu hỏi quyết định phạm vi + gắn nhãn giả định có giải thích + viết nghiệm thu**. |

---

## 3. Bảng điểm chi tiết từng ca kiểm thử (`TC-01` đến `TC-20`)

| Mã ca | Nhóm kịch bản | Điểm gốc /8 | Mẫu tĩnh /8 | Điểm sau /8 | Số câu hỏi | Đủ ý (Gốc→Sau) | Rõ ràng (Gốc→Sau) | Ít giả định (Gốc→Sau) | Khả thi (Gốc→Sau) | Ý bị mất, ý tự thêm hoặc cải thiện quan sát được |
|---|---|---:|---:|---:|---:|---|---|---|---|---|
| **TC-01** | Thiếu nhiều thông tin | 3 | 3 | **8** | 3 | 0→2 | 1→2 | 1→2 | 1→2 | Giải nghĩa `đt`, `gh`; hỏi đúng 3 quyết định phạm vi cốt lõi, tách giả định `đẹp xịn` và bổ sung nghiệm thu 360px + F5 (+5đ). |
| **TC-02** | Đã có ràng buộc phủ định | 4 | 4 | **8** | 2 | 1→2 | 1→2 | 1→2 | 1→2 | Giữ nguyên *"chỉ làm giỏ hàng, chưa cần thanh toán online"*, tự động bỏ qua câu hỏi thanh toán, chỉ hỏi 2 ý còn thiếu (+4đ). |
| **TC-03** | Đã nêu đầy đủ (0 câu hỏi) | 7 | 5 | **8** | 0 | 2→2 | 1→2 | 2→2 | 2→2 | Đi thẳng tới kết quả không làm phiền người dùng; tăng +1đ nhờ chuyển mô tả thành 4 bước kiểm thử đạt/trượt rõ ràng. |
| **TC-04** | Người dùng bỏ qua câu hỏi | 4 | 4 | **8** | 3 | 1→2 | 1→2 | 1→2 | 1→2 | Người dùng bỏ qua câu thanh toán: Công cụ gắn nhãn `[Cần xác nhận]` ở mục Giả định và **không** tự thêm cổng thanh toán vào Tính năng. |
| **TC-05** | Thiếu nhiều thông tin | 2 | 3 | **8** | 3 | 0→2 | 0→2 | 1→2 | 1→2 | Nhận diện đúng quán nước ép (F&B), làm rõ giao mang đi + tính cộng giá theo size/đá đường (+6đ). |
| **TC-06** | Viết tắt ngữ cảnh dày | 6 | 4 | **8** | 1 | 2→2 | 1→2 | 2→2 | 1→2 | Giải nghĩa chính xác `đt`→điện thoại, `kh`→khách hàng, `nv`→nhân viên, `đh`→đơn hàng; giữ luồng gọi món tại bàn & bếp (+2đ). |
| **TC-07** | Thiếu nhiều thông tin | 2 | 4 | **8** | 3 | 0→2 | 0→2 | 1→2 | 1→2 | Làm rõ quy tắc khóa khung giờ chống đặt trùng 1 khách, không thu tiền cọc và tra cứu hủy lịch bằng SĐT (+6đ). |
| **TC-08** | Đã có ràng buộc phủ định | 2 | 3 | **8** | 2 | 1→2 | 0→2 | 1→2 | 0→2 | Nhận diện `đk lịch`, `slot giờ` và giữ ràng buộc `ko cọc tiền trước` (không hỏi lặp câu đặt cọc), tăng +6đ. |
| **TC-09** | Thiếu nhiều thông tin | 2 | 3 | **8** | 3 | 0→2 | 0→2 | 1→2 | 1→2 | Giải nghĩa `cv`→công việc (không nhầm với hồ sơ xin việc CV), chốt ứng dụng cá nhân lưu `localStorage` (+6đ). |
| **TC-10** | Đã nêu đầy đủ (0 câu hỏi) | 6 | 4 | **8** | 0 | 2→2 | 1→2 | 2→2 | 1→2 | 0 câu hỏi: Giữ đủ bảng Kanban 3 cột, phân công thành viên, hạn chót và lưu `SQLite` cục bộ (+2đ). |
| **TC-11** | Thiếu nhiều thông tin | 3 | 4 | **8** | 3 | 1→2 | 0→2 | 1→2 | 1→2 | Bổ sung bước nghiệm thu số học cụ thể (Thu 5.000.000 đ, Chi 1.500.000 đ, cảnh báo đỏ khi vượt hạn mức) (+5đ). |
| **TC-12** | Thiếu nhiều thông tin | 2 | 4 | **7** | 3 | 0→1 | 0→2 | 1→2 | 1→2 | Chốt rõ lật thẻ Flashcard không đếm ngược và lọc thẻ `Chưa thuộc`; phần mô tả cấu trúc cột tệp CSV nhập vào còn ngắn gọn (+5đ). |
| **TC-13** | Đã nêu đầy đủ (0 câu hỏi) | 6 | 4 | **7** | 0 | **2→1** | 1→2 | 2→2 | 1→2 | Tổng điểm tăng +1đ nhờ nghiệm thu rõ, **nhưng tiêu chí Đủ ý giảm 2→1** do câu tổng hợp giữ cơ chế đếm ngược về `00:00` mà làm rơi con số cụ thể *"20 phút"* trong câu gốc. |
| **TC-14** | Thiếu nhiều thông tin | 2 | 5 | **8** | 3 | 0→2 | 0→2 | 1→2 | 1→2 | Chốt nghiệp vụ nhập-xuất tồn kho, chặn xuất âm kho và xuất CSV tiếng Việt UTF-8 có BOM (+6đ). |
| **TC-15** | Thiếu nhiều thông tin | 1 | 4 | **8** | 3 | 0→2 | 0→2 | 1→2 | 0→2 | Từ câu rất mơ hồ (*"đẹp xịn"*), làm rõ biểu mẫu liên hệ kiểm tra hợp lệ và tách tệp cấu hình JSON (+7đ). |
| **TC-16** | Đã có ràng buộc phủ định | 3 | 5 | **7** | 1 | 0→1 | 1→2 | 1→2 | 1→2 | Bỏ qua câu hỏi đăng nhập và nguồn bài viết vì câu gốc đã chốt `markdown, ko cần đn`; chỉ hỏi 1 câu tương tác độc giả (+4đ). |
| **TC-17** | Thiếu nhiều thông tin | 1 | 3 | **8** | 3 | 0→2 | 0→2 | 1→2 | 0→2 | Giải nghĩa `tk`→thống kê (theo ngữ cảnh `dashboard khảo sát`), bổ sung nạp CSV + dữ liệu mẫu và lọc chéo (+7đ). |
| **TC-18** | Thiếu nhiều thông tin | 2 | 4 | **8** | 3 | 0→2 | 0→2 | 1→2 | 1→2 | Nhận diện lớp võ thuật thuộc nhóm quản lý lớp học, làm rõ điểm danh chuyên cần và nhập danh sách CSV (+6đ). |
| **TC-19** | Thiếu nhiều thông tin | 2 | 4 | **8** | 2 | 0→2 | 0→2 | 1→2 | 1→2 | Bổ sung kiểm tra chặn số kWh âm, cho tự chỉnh bậc giá điện và lưu 10 lần tính gần nhất (+6đ). |
| **TC-20** | Lai ghép đa miền khó | 4 | 3 | **6** | 3 | 1→2 | 1→1 | 1→1 | 1→2 | **Hạn chế của trần 3 câu hỏi:** Giữ đủ cả 3 luồng (bán cà phê + workshop + tích điểm), nhưng 3 câu hỏi ưu tiên hết cho giỏ hàng nên thông số workshop/đổi điểm phải để ở mức giả định (+2đ). |

---

## 4. Phân tích định tính: Ca thành công điển hình & Ca còn hạn chế (Slide 9)

### 4.1. Trường hợp thành công điển hình (`TC-02` & `TC-04`)
- Ở **`TC-02`** (*"Tạo web bán nến thơm handmade chạy trên đt, chỉ làm giỏ hàng, chưa cần thanh toán online"*), bộ phân tích Bước 2–3 nhận ra cả từ viết tắt `đt` lẫn mệnh đề phủ định `chưa cần thanh toán online`. Nhờ đó, hệ thống **không hỏi lại câu thanh toán**, chỉ hỏi 2 câu còn thiếu về nguồn dữ liệu sản phẩm và giữ giỏ hàng khi tải lại trang.
- Ở **`TC-04`**, khi người dùng chủ động bấm **Bỏ qua** câu hỏi thanh toán, Bước 5–6 không tự ý thêm cổng thanh toán (như lỗi phổ biến khi nhờ LLM viết lại tự do), mà đưa thẳng dòng `[Cần xác nhận]` vào mục `## Giả định có thể sửa`.

### 4.2. Hai hạn chế thực tế quan sát được từ thực nghiệm
1. **Rơi thông số định lượng nhỏ khi tổng hợp câu dài không qua hỏi đáp (`TC-13`):**
   - Trong `TC-13`, người dùng đã ghi rõ *"đếm ngược 20 phút hết giờ tự nộp"*. Bản đặc tả sau tối ưu viết rất rõ bước kiểm thử đồng hồ đếm ngược về `00:00` tự thu bài (nên điểm *Rõ ràng* và *Khả thi* đều tăng lên `2/2`), nhưng lại khái quát hóa cụm *"20 phút"* thành *"đồng hồ đếm ngược"* chung, làm tiêu chí *Đủ ý* hụt từ `2` xuống `1`.
   - **Hướng khắc phục ở phiên bản tiếp theo:** Bổ sung bộ trích xuất thực thể số học/thời lượng (regex bắt các mẫu `\d+\s*(phút|giây|câu|sân|cột|px)`) ở Bước 6 để bảo toàn mọi hằng số định lượng người dùng đã nêu trong câu gốc.
2. **Giới hạn trần 3 câu hỏi trước bài toán lai ghép nhiều miền nghiệp vụ (`TC-20`):**
   - Khi một câu yêu cầu gộp cùng lúc 3 bài toán (*mua hàng giỏ hàng + đặt lịch workshop + tích điểm hạng thành viên*), quy tắc chỉ hỏi tối đa 3 câu giúp người dùng không bị ngợp, nhưng khiến các miền phụ chưa được hỏi chi tiết công thức quy đổi điểm hay sức chứa mỗi ca workshop (`6/8` điểm).
   - **Ý nghĩa thiết kế:** Hệ thống đã xử lý an toàn bằng cách gắn nhãn `[Giả định phạm vi phụ - Cần xác nhận thêm]` để người dùng tự sửa trực tiếp trên trình biên tập trước khi sao chép.
