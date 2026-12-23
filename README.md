# PromptCraft VN — Vietnamese AI Coding Prompt Optimizer

**PromptCraft VN** là ứng dụng Web chạy cục bộ giúp chuyển các câu mô tả ý tưởng phần mềm bằng tiếng Việt đời thường (ngắn gọn, nhiều từ viết tắt, còn thiếu ràng buộc) thành **bản đặc tả Prompt lập trình có cấu trúc rõ ràng, tách bạch giả định và có tiêu chí nghiệm thu kiểm chứng được** trước khi đưa vào các công cụ AI lập trình (ChatGPT, Claude, Gemini, Cursor...) hoặc bàn giao cho lập trình viên.

---

## Mục lục

1. [Bài toán & Giá trị cốt lõi](#1-bài-toán--giá-trị-cốt-lõi)
2. [Kiến trúc luồng xử lý 6 bước](#2-kiến-trúc-luồng-xử-lý-6-bước)
3. [Chi tiết Cơ sở dữ liệu & Kho tri thức của dự án (`data/` & `evaluation/`)](#3-chi-tiết-cơ-sở-dữ-liệu--kho-tri-thức-của-dự-án-data--evaluation)
4. [Cấu trúc thư mục dự án](#4-cấu-trúc-thư-mục-dự-án)
5. [Hướng dẫn cài đặt & khởi chạy](#5-hướng-dẫn-cài-đặt--khởi-chạy)
6. [Hướng dẫn sử dụng giao diện Web](#6-hướng-dẫn-sử-dụng-giao-diện-web)
7. [Kiểm thử tự động & Đánh giá thực nghiệm](#7-kiểm-thử-tự-động--đánh-giá-thực-nghiệm)

---

## 1. Bài toán & Giá trị cốt lõi

Khi người dùng không chuyên kỹ thuật mô tả phần mềm bằng tiếng Việt tự nhiên (ví dụ: *"Làm web bán quần áo đẹp xịn chạy trên đt, có giỏ hàng"*), các mô hình ngôn ngữ thường gặp hai rủi ro trái ngược:
- **Làm thiếu kỳ vọng ngầm:** Chỉ tạo giỏ hàng lưu tạm trên bộ nhớ trang khiến khách tải lại trang (`F5`) là mất hết đồ đã chọn.
- **Tự ý thêm tính năng ngoài phạm vi:** Tự động tích hợp cổng thanh toán trực tuyến, đăng nhập tài khoản hoặc trang quản trị phức tạp dù chủ cửa hàng chưa yêu cầu.

**PromptCraft VN** giải quyết bài toán này theo 4 nguyên tắc thiết kế:
1. **Giải nghĩa từ viết tắt theo ngữ cảnh tiếng Việt:** Phân biệt chính xác `"đt"` là *điện thoại* trong *"chạy trên đt"* nhưng là *số điện thoại* trong *"nhập đt khách"*; `"cv"` là *công việc* hay *hồ sơ năng lực (CV)* tùy ngữ cảnh.
2. **Chỉ hỏi những câu hỏi có trọng số ảnh hưởng cao nhất:** Ưu tiên các quyết định làm thay đổi phạm vi chức năng hoặc cách kiểm thử; nếu câu gốc đã nêu đủ thì đi thẳng tới kết quả (**0 câu hỏi**); nếu câu gốc đã phủ định (*"chưa cần thanh toán"*) thì giữ nguyên ràng buộc và **không hỏi lặp lại**. Ở chế độ agent cloud, agent **tự quyết định số câu hỏi** theo độ phức tạp (có thể hỏi nhiều hơn 3 câu nếu cần); chế độ quy tắc cũ vẫn giới hạn theo dữ liệu mẫu (tối đa 3 câu).
3. **Không đoán mò thay người dùng:** Mọi câu hỏi người dùng bỏ qua đều được gắn nhãn `[Cần xác nhận]`; các từ cảm tính (*"đẹp xịn"*, *"dễ xài"*) được chuyển sang mục `## Giả định có thể sửa` kèm lý do rõ ràng.
4. **Nghiệm thu bằng thao tác quan sát được:** Mọi bản Prompt đầu ra đều đi kèm các bước kiểm tra cụ thể (ví dụ: khung nhìn di động `360px` không cuộn ngang, thêm hàng → đổi số lượng → nhấn `F5` vẫn giữ nguyên).

---

## 2. Kiến trúc luồng xử lý 6 bước

```mermaid
flowchart LR
    A["1. Chuẩn hóa ngữ cảnh\n(normalizer.py)"] --> B["2. Phân loại & Trích xuất\n(analyzer.py)"]
    B --> C["3. Lọc câu hỏi ưu tiên\n(analyzer.py)"]
    C --> D["4. Truy xuất tri thức\n(retriever.py)"]
    D --> E["5. Tổng hợp đặc tả\n(agent.py / agent_runtime.py + LLM)"]
    E --> F["6. Hậu kiểm an toàn\n(validator.py)"]
```

| Bước | Mô-đun xử lý | Nhiệm vụ cụ thể |
|---:|---|---|
| **Bước 1** | `optimizer/normalizer.py` | Giữ nguyên văn câu gốc, đối chiếu từ điển ngữ cảnh để bung từ viết tắt tiếng Việt và gắn cờ các từ thẩm mỹ cảm tính. |
| **Bước 2** | `optimizer/analyzer.py` | Xếp hạng nhận diện loại sản phẩm, phát hiện nền tảng mục tiêu, tính năng đã nêu và các mệnh đề phủ định/loại trừ. |
| **Bước 3** | `optimizer/analyzer.py` | Loại bỏ các câu hỏi đã được trả lời trong câu gốc, chọn tối đa **3 câu hỏi** có `impact_weight` cao nhất (luồng quy tắc cũ; chế độ agent cloud tự quyết định số câu). |
| **Bước 4** | `optimizer/retriever.py` | Truy xuất quy tắc nghiệp vụ cốt lõi, các mặc định kỹ thuật có thể giải thích và mẫu đặc tả cùng miền từ thư mục `data/`. |
| **Bước 5** | `optimizer/agent.py`, `optimizer/agent_runtime.py` | Ba chế độ chọn rõ trong giao diện: **Không dùng LLM** (mặc định, luôn chạy offline bằng bộ tổng hợp quy tắc trong `agent.py`), **LLM cục bộ (Ollama)** (`agent.py` biên tập đoạn `## Mục tiêu`), hoặc **LLM đám mây (OpenCode Go)**. Ở chế độ cloud, `agent_runtime.py` dùng **PydanticAI** + **Filesystem MCP Server** (dịch vụ chạy riêng qua Docker Compose): Phase 1 agent đọc kho tri thức `knowledge/` và tự quyết định số câu hỏi làm rõ cần thiết (0 câu nếu đã đủ rõ; nhiều hơn 3 câu nếu yêu cầu phức tạp); Phase 2 tiếp tục lịch sử hội thoại, đọc lại KB và trả về bản Prompt 6 mục hoàn chỉnh. |
| **Bước 6** | `optimizer/validator.py` | Kiểm tra chéo bản Prompt sinh ra với danh sách loại trừ và câu hỏi bị bỏ qua; tự động loại bỏ tính năng bịa thêm nếu vi phạm phạm vi. |

---

## 3. Chi tiết Cơ sở dữ liệu & Kho tri thức của dự án (`data/` & `evaluation/`)

Toàn bộ dữ liệu của dự án được lưu trữ dưới dạng tệp **JSON chuẩn UTF-8** có cấu trúc tường minh, không phụ thuộc máy chủ cơ sở dữ liệu bên ngoài, dễ dàng kiểm tra phiên bản trên Git và mở rộng. Kho dữ liệu được chia làm **2 phân vùng tách biệt hoàn toàn** (được kiểm chứng tự động bằng `pytest` đảm bảo **0% trùng lặp** giữa kho tri thức và tập kiểm thử):

### 3.1. Kho tri thức vận hành cho Hệ thống & Agent (`data/`)

| Tệp dữ liệu | Số bản ghi | Vai trò trong hệ thống | Cấu trúc trường chính (JSON Schema) |
|---|---:|---|---|
| `data/abbreviations_100.json` | **105 mục** | Từ điển từ viết tắt, khẩu ngữ và thuật ngữ tiếng Việt đời thường có xét ngữ cảnh xung quanh (`đt`, `tt`, `đk`, `tk`, `cv`, `sp`, `dssp`, `ctsp`, `gh`, `đh`, `ko/k/khg`, `f5`, `cod`, `ldp`...). | `id`, `term`, `replacement`, `context_keywords` *(mảng từ khóa ngữ cảnh)*, `category` *(nền_tảng / dữ_liệu / nghiệp_vụ / tính_năng / phủ_định / thẩm_mỹ)*, `note` |
| `data/product_types.json` | **14 loại** | Định nghĩa 14 dòng sản phẩm phần mềm phổ biến cùng quy tắc nghiệp vụ bắt buộc và bộ câu hỏi làm rõ phạm vi (kèm chế độ dự phòng tổng quát `PT-GEN` cho ý tưởng mở). | `id` (`PT-01` → `PT-14`), `name`, `keywords`, `default_platform`, `core_rules` (`rule_id`, `condition`, `suggestion`), `clarification_questions` (`qid`, `impact_weight`, `question`, `options`, `detect_answered_keywords`, `unconfirmed_note`) |
| `data/explainable_defaults.json` | **18 mục** | Kho các giả định mặc định hợp lý kèm giải thích vì sao chọn và hướng dẫn cách người dùng tự thay đổi (ví dụ: khung di động `360px`, lưu `localStorage`, định dạng tiền `VNĐ`, ngày `DD/MM/YYYY`, xuất CSV `UTF-8-SIG`...). | `id` (`DEF-01` → `DEF-18`), `name`, `applies_when`, `proposal`, `rationale`, `how_to_change` |
| `data/prompt_templates_20.json` | **20 mẫu** | Kho 20 mẫu đặc tả chuẩn phủ khắp 12 loại sản phẩm làm cơ sở tham chiếu bố cục và tiêu chí nghiệm thu. | `template_id` (`TPL-01` → `TPL-20`), `product_type_id`, `title`, `sample_input`, `key_highlights` |
| `data/raw_requests_50.json` | **50 câu** | Tập 50 câu yêu cầu tiếng Việt đời thường giữ nguyên cách gõ tự nhiên của người dùng phục vụ đối chiếu độ phủ từ vựng và phân loại miền. | `id` (`REQ-01` → `REQ-50`), `text`, `domain` |
| `data/exception_rules.json` | **12 quy tắc & khung ngoại lệ** | Kho xử lý ngoại lệ chống áp nhầm mẫu: chặn câu chào/gõ thử phím (`EX-NOISE`), câu hỏi đời sống phi phần mềm (`EX-NONSW`), yêu cầu độc hại/cờ bạc (`EX-SAFE`); cảnh báo câu quá chung (`EX-VAGUE`), mâu thuẫn kỹ thuật (`EX-CONTRA`), siêu ứng dụng (`EX-SCALE`) và 4 khung ngoài danh mục (`OOC-01` → `OOC-04`: *Browser Extension, Messaging Bot, Xử lý Tệp/PDF, IoT Cảm biến*). | `hard_block_exceptions`, `soft_warning_exceptions`, `out_of_catalog_archetypes` |

**Danh mục 14 loại sản phẩm hiện có trong `data/product_types.json` (cùng 1 bộ làm rõ tổng quát `PT-GEN`):**
- `PT-01`: Website cửa hàng thương mại điện tử (E-commerce)
- `PT-02`: Website đặt món ăn uống / Quán cà phê - trà sữa (F&B Ordering)
- `PT-03`: Hệ thống đặt lịch hẹn dịch vụ (Booking / Spa / Phòng khám / Sân thể thao)
- `PT-04`: Ứng dụng quản lý công việc cá nhân & nhóm (To-do / Kanban)
- `PT-05`: Ứng dụng quản lý chi tiêu / Sổ thu chi cá nhân & hộ kinh doanh
- `PT-06`: Website học tập / Thẻ lật Flashcard & Thi trắc nghiệm (EdTech / Quiz)
- `PT-07`: Phần mềm quản lý nhập xuất tồn kho / Bán hàng tại quầy (Inventory / Mini POS)
- `PT-08`: Trang giới thiệu cá nhân / Portfolio / Landing Page dịch vụ
- `PT-09`: Website Blog / Tin tức / Chia sẻ công thức & bài viết
- `PT-10`: Bảng điều khiển phân tích dữ liệu & biểu đồ (Dashboard / Analytics)
- `PT-11`: Hệ thống quản lý lớp học / Điểm danh / Câu lạc bộ
- `PT-12`: Tiện ích xử lý văn bản & Công cụ tính toán chuyên biệt (Utility / Mini Tool)
- `PT-13`: Công cụ Tạo ảnh / Chỉnh sửa ảnh & Xử lý đa phương tiện (Image & Media Tool)
- `PT-14`: Ứng dụng Trò chơi / Chatbot AI / Tương tác trực tiếp (Game & Interactive App)
- `PT-GEN` *(Dự phòng thông minh)*: Tự động kích hoạt khi ý tưởng nằm ngoài 14 miền trên để hỏi đúng luồng đầu vào – đầu ra, nền tảng và kết nối API (thay vì áp nhầm câu hỏi của miền khác).

### 3.2. Kho dữ liệu Kiểm thử & Kết quả Thực nghiệm độc lập (`evaluation/`)

| Tệp dữ liệu | Số bản ghi | Mô tả chi tiết |
|---|---:|---|
| `evaluation/independent_test_cases_20.json` | **20 ca** | Tập 20 tình huống kiểm thử độc lập (`TC-01` → `TC-20`), bao gồm đủ 5 nhóm kịch bản: *thiếu nhiều thông tin*, *đã có ràng buộc phủ định*, *đã nêu đầy đủ (0 câu hỏi)*, *người dùng bỏ qua câu hỏi*, *viết tắt ngữ cảnh dày* và *lai ghép đa miền*. Mỗi ca có `intent_sheet` (`user_goal`, `must_have`, `excluded`, `expected_acceptance`, `allowed_answers`). |
| `evaluation/results/evaluation_results.json` | **20 bản ghi** | Nhật ký chạy thực nghiệm đầy đủ cho từng ca: câu gốc, câu sau chuẩn hóa, danh sách câu hỏi đã hỏi, bản Prompt mẫu tĩnh đối chứng, bản Prompt sau tối ưu và điểm chi tiết theo 4 tiêu chí. |
| `evaluation/results/evaluation_summary.csv` | **20 dòng** | Bảng điểm tổng hợp định dạng CSV (`UTF-8-SIG` mở trực tiếp bằng Microsoft Excel tiếng Việt không lỗi dấu). |

---

## 4. Cấu trúc thư mục dự án

```text
.
├── app.py                                  # Giao diện Web sản phẩm dành cho người dùng cuối (Streamlit)
├── Khoi_dong_ung_dung.bat                  # Script tự động cài môi trường, bật ngầm Ollama & mở app (Windows)
├── run_demo.bat                            # Script gọi nhanh Khoi_dong_ung_dung.bat
├── requirements.txt                        # Thư viện Python cần thiết (streamlit, requests, pytest, pydantic-ai)
├── docker-compose.yml                     # Dịch vụ MCP filesystem (Streamable HTTP, chỉ đọc, mount ./knowledge)
├── Dockerfile.mcp                          # Đóng gói @modelcontextprotocol/server-filesystem cho Docker Compose
├── knowledge/                              # Kho tri thức dạng Markdown thuần cho agent cloud (đọc qua MCP)
├── .streamlit/
│   └── config.toml                         # Cấu hình giao diện sáng, tối giản thanh công cụ cho người dùng cuối
├── data/                                   # Kho tri thức JSON (105 từ viết tắt, 14 miền, 18 mặc định, 20 mẫu, 50 câu & quy tắc ngoại lệ)
├── optimizer/                              # Gói mã nguồn lõi xử lý 6 bước
│   ├── __init__.py
│   ├── config.py                           # Đường dẫn tương đối tự động & cấu hình kết nối mô hình
│   ├── normalizer.py                       # Bước 1: Chuẩn hóa từ viết tắt theo ngữ cảnh
│   ├── analyzer.py                         # Bước 2 & 3: Phân loại sản phẩm & chọn tối đa 3 câu hỏi
│   ├── retriever.py                        # Bước 4: Truy xuất quy tắc & mặc định giải thích
│   ├── agent.py                            # Bước 5: Tổng hợp đặc tả cho chế độ No-LLM / Ollama cục bộ
│   ├── agent_runtime.py                    # Bước 5 (cloud): Agent PydanticAI + MCP filesystem, 2 phase hỏi/soạn Prompt
│   ├── llm_providers.py                    # Kết nối LLM đám mây OpenCode Go (OpenAI-compatible Chat Completions)
│   ├── validator.py                        # Bước 6: Hậu kiểm bảo toàn ràng buộc & gắn nhãn [Cần xác nhận]
│   └── pipeline.py                         # Điều phối luồng 6 bước & hàm sinh mẫu tĩnh đối chứng
├── evaluation/                             # Bộ đánh giá chất lượng độc lập theo thang 8 điểm
│   ├── independent_test_cases_20.json
│   ├── evaluator.py
│   └── results/
├── tests/
│   ├── test_prompt_optimizer.py            # Kiểm thử dữ liệu, ngoại lệ, logic 6 bước & giao diện Web
│   ├── test_cloud_llm.py                   # Kiểm thử OpenCode Go, 3 chế độ & luồng agent cloud (giả lập)
│   └── test_agent_runtime.py               # Kiểm thử đơn vị agent runtime (không gọi mạng/Docker)
├── BAO_CAO_DANH_GIA.md                     # Báo cáo phân tích kết quả thực nghiệm trên 20 ca độc lập
└── KICH_BAN_THUYET_TRINH_HOAN_CHINH.md     # Tài liệu kịch bản trình bày & hướng dẫn minh họa sản phẩm
```

---

## 5. Hướng dẫn cài đặt & khởi chạy

**Yêu cầu hệ thống:** Máy tính đã cài đặt **Python 3.10 trở lên** (khuyên dùng Python 3.11 hoặc 3.12).

### Cách 1: Khởi chạy tự động 1 chạm trên Windows (Khuyên dùng)

Sau khi tải hoặc `git clone` dự án về máy, chỉ cần nhấp đúp vào tệp **`Khoi_dong_ung_dung.bat`**:
1. Nếu chạy lần đầu tiên, script tự động tạo môi trường ảo `.venv` và cài đặt toàn bộ thư viện trong `requirements.txt`.
2. Nếu trên máy đã cài **Ollama**, script tự động bật ngầm dịch vụ `ollama serve` ở chế độ ổn định.
3. Tự động mở giao diện ứng dụng trên trình duyệt mặc định tại `http://localhost:8501`.

### Cách 2: Cài đặt thủ công bằng dòng lệnh (Windows / macOS / Linux)

```bash
# 1. Clone kho mã nguồn và di chuyển vào thư mục gốc của dự án
git clone https://github.com/ducbrick/it-advanced-topic-project.git
cd it-advanced-topic-project

# 2. Tạo môi trường ảo Python
python -m venv .venv

# 3. Kích hoạt môi trường ảo
# - Trên Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# - Trên macOS / Linux:
source .venv/bin/activate

# 4. Cài đặt thư viện phụ thuộc
pip install -r requirements.txt

# 5. Khởi chạy ứng dụng Web
streamlit run app.py
```

### Cách 3: Tùy chọn kết nối LLM (Ollama cục bộ hoặc OpenCode Go đám mây)

Ứng dụng hoạt động ngay lập tức **không cần mạng Internet** ở chế độ mặc định **Không dùng LLM** (bộ tổng hợp quy tắc tích hợp sẵn). Trong mục **⚙️ Cài đặt mô hình AI (Nâng cao)** ở thanh bên, người dùng chọn rõ một trong ba chế độ:

- **Không dùng LLM (quy tắc cục bộ):** mặc định, không gọi mạng hay dịch vụ ngoài.
- **LLM cục bộ (Ollama):** kết nối Ollama đang chạy trên máy. Cài đặt Ollama từ https://ollama.com sau đó tải mô hình tiếng Việt gọn nhẹ:
  ```bash
  ollama pull qwen2.5:1.5b
  ```
  Hệ thống tự phát hiện Ollama tại `http://127.0.0.1:11434` (có thể đổi qua biến môi trường `OLLAMA_URL` và `OLLAMA_MODEL`).
- **LLM đám mây (OpenCode Go — Agent):** dùng API OpenCode Go (Chat Completions tương thích OpenAI, địa chỉ mặc định `https://opencode.ai/inference/go/openai/v1`). Đăng ký gói Go tại https://opencode.ai/console, tạo API key tại **Account → Personal API keys**, rồi dán key vào ô mật khẩu trong giao diện. Key **chỉ lưu trong phiên làm việc hiện tại**, không ghi ra đĩa. Danh sách model chat được tải từ OpenCode Go để chọn; nội dung mô tả/câu trả lời sẽ được gửi tới máy chủ OpenCode Go khi tạo Prompt.
  Chế độ này dùng một **Agent** (PydanticAI, mặc định `deepseek-v4.1-flash`) đọc kho tri thức Markdown trong `knowledge/` qua **Filesystem MCP Server**:
  1. Người dùng nhập mô tả → agent đọc KB, trả về câu hỏi làm rõ có cấu trúc.
  2. Người dùng trả lời → agent tiếp tục cùng lịch sử hội thoại, đọc KB nếu cần và trả về bản Prompt 6 mục hoàn chỉnh.

  Trong lúc chờ, giao diện hiển thị thẻ trạng thái (đang phân tích / đang soạn Prompt) kèm thời gian chạy và chuyển sang trạng thái hoàn tất hoặc lỗi khi xong.

  Filesystem MCP Server là **dịch vụ chạy riêng** (app không tự bật/tắt). Khởi động trước khi dùng chế độ cloud:
  ```bash
  # Lần đầu sẽ build image local (Node 24 + @modelcontextprotocol/server-filesystem 2.5.0)
  docker compose up -d --build

  # Kiểm tra dịch vụ đang chạy
  docker compose ps
  ```
  Dịch vụ chỉ đọc `./knowledge` (bind mount `:ro`) và lắng nghe tại `http://127.0.0.1:3001/mcp`. App kết nối qua biến môi trường `MCP_FILESYSTEM_URL` (mặc định `http://127.0.0.1:3001/mcp`). Dừng dịch vụ bằng `docker compose down`. Giới hạn token cho Phase 1 / Phase 2 mặc định là `4000` / `12000`, có thể đổi bằng biến môi trường `AGENT_PHASE1_MAX_TOKENS` và `AGENT_PHASE2_MAX_TOKENS`.

- Chế độ **LLM cục bộ (Ollama)** vẫn giữ nguyên hành vi cũ: mô hình chỉ biên tập lại đoạn `## Mục tiêu`, các mục khác do quy tắc kiểm soát. Chế độ **Không dùng LLM** và toàn bộ dữ liệu `data/`, bộ đánh giá vẫn hoạt động như trước. Nếu agent cloud gặp lỗi (sai key, MCP chưa chạy, hết hạn mức...), giao diện báo lỗi rõ ràng và cho phép thử lại hoặc chuyển sang **Không dùng LLM**.

---

## 6. Hướng dẫn sử dụng giao diện Web

1. **Bước 1 — Mô tả ý tưởng:** (Tùy chọn) chọn chế độ xử lý trong **⚙️ Cài đặt mô hình AI (Nâng cao)** ở thanh bên — mặc định là **Không dùng LLM**. Nhập câu mô tả phần mềm bằng tiếng Việt tự nhiên (hoặc bấm vào một trong 4 gợi ý mẫu trên màn hình), sau đó nhấn **🔍 Phân tích & Làm rõ yêu cầu**.
2. **Bước 2 — Xác nhận nhanh phạm vi:** Trả lời các câu hỏi trắc nghiệm mà agent cho là cần thiết (số lượng tùy độ phức tạp; có thể nhập ý riêng hoặc chọn *Chưa quyết định* để hệ thống đánh dấu cần xác nhận sau), rồi nhấn **✨ Tạo bản Prompt hoàn chỉnh**. *(Nếu câu mô tả ban đầu đã đầy đủ, hệ thống tự chuyển thẳng sang Bước 3).*
3. **Bước 3 — Tùy chỉnh & Sao chép:**
   - Chọn nhanh phong cách màu sắc gợi ý hoặc sửa trực tiếp nội dung ở khung soạn thảo bên trái; đối chiếu bản xem trước ở khung bên phải.
   - Nhấn **📋 Sao chép Prompt** để đưa vào bộ nhớ tạm hoặc nhấn **⬇️ Tải về tệp (`.md`)** để lưu trữ và gửi cho công cụ AI lập trình.
   - Có thể xem lại các bản Prompt đã tạo trong phiên ở mục **Prompt vừa tạo gần đây** bên thanh trái.

---

## 7. Kiểm thử tự động & Đánh giá thực nghiệm

Từ thư mục gốc của dự án (sau khi đã kích hoạt môi trường `.venv`), chạy các lệnh sau:

```bash
# Chạy trọn bộ kiểm thử tự động (kiểm tra tính độc lập DB, ngoại lệ, chuẩn hóa ngữ cảnh, luồng 6 bước, giao diện Web, agent runtime & tích hợp OpenCode Go/MCP giả lập):
python -m pytest tests -v

# Chạy lại chương trình chấm điểm thực nghiệm trên 20 ca độc lập (xuất JSON & CSV vào evaluation/results/):
python evaluation/evaluator.py
```

**Tóm tắt kết quả đánh giá trên 20 tình huống độc lập** *(chi tiết xem tại [BAO_CAO_DANH_GIA.md](./BAO_CAO_DANH_GIA.md))*:
- **Yêu cầu gốc ban đầu:** `3.20 / 8.0` điểm.
- **Đối chứng chỉ dùng 1 biểu mẫu tĩnh chung:** `3.85 / 8.0` điểm.
- **Sau khi qua hệ thống tối ưu 6 bước:** `7.75 / 8.0` điểm (`+4.55` điểm so với câu gốc, cải thiện ở `20/20` ca kiểm thử).
