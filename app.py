# -*- coding: utf-8 -*-
"""
PromptCraft VN — Ứng dụng chuẩn hóa mô tả tiếng Việt thành Prompt lập trình rõ ràng cho người dùng cuối.
"""
from __future__ import annotations
from datetime import datetime
import html
import json
import time
from types import SimpleNamespace
import uuid
import streamlit as st
import streamlit.components.v1 as components

from optimizer import ModelNotReadyError, PromptOptimizerPipeline, agent_runtime, check_ollama_status
from optimizer.config import DEFAULT_OLLAMA_MODEL, OPENCODE_GO_DEFAULT_MODEL, SKIP_TOKEN
from optimizer.llm_providers import list_opencode_go_models

st.set_page_config(
    page_title="PromptCraft VN · Chuẩn hóa Yêu cầu Phần mềm cho AI",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .block-container { padding-top: 1.4rem; padding-bottom: 2.8rem; max-width: 1180px; }
    .app-header {
        background: linear-gradient(135deg, #0f172a 0%, #1e40af 100%);
        color: #ffffff;
        padding: 1.35rem 1.65rem;
        border-radius: 16px;
        margin-bottom: 1.1rem;
        box-shadow: 0 8px 24px rgba(15, 23, 42, 0.12);
    }
    .app-header h1 {
        margin: 0 0 0.3rem 0;
        font-size: 1.55rem;
        font-weight: 700;
        color: #ffffff !important;
    }
    .app-header p {
        margin: 0;
        font-size: 0.96rem;
        color: #e2e8f0;
    }
    .stepper {
        display: flex;
        gap: 0.75rem;
        margin-bottom: 1.25rem;
        flex-wrap: wrap;
    }
    .step-item {
        flex: 1;
        min-width: 200px;
        padding: 0.68rem 1rem;
        border-radius: 12px;
        background: #ffffff;
        border: 1px solid #e2e8f0;
        color: #64748b;
        font-size: 0.9rem;
        font-weight: 600;
    }
    .step-item.active {
        background: #eff6ff;
        border-color: #2563eb;
        color: #1d4ed8;
        box-shadow: 0 2px 8px rgba(37, 99, 235, 0.1);
    }
    .step-item.done {
        background: #f0fdf4;
        border-color: #86efac;
        color: #15803d;
    }
    .summary-box {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-left: 4px solid #2563eb;
        border-radius: 12px;
        padding: 0.9rem 1.1rem;
        margin-bottom: 1rem;
        font-size: 0.93rem;
    }
    .question-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 0.95rem 1.15rem;
        margin-bottom: 0.85rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

THEME_PRESETS = {
    "Giữ đề xuất giao diện mặc định": None,
    "Sáng rõ: Nền trắng, chữ đen, nút chính màu xanh đậm": "Dùng nền trắng, chữ đen và nút thêm vào giỏ màu xanh đậm.",
    "Hiện đại cửa hàng: Nền kem sáng, bo góc mềm, nút cam nổi bật": "Dùng nền kem sáng (#FAF8F5), chữ xám đậm, thẻ sản phẩm bo góc mềm và nút hành động chính màu cam đậm.",
    "Tối giản sang trọng: Tông trắng - đen thanh lịch": "Dùng tông trắng - đen tối giản, nhiều khoảng thoáng, ảnh sản phẩm lớn tràn khung và chữ phân cấp rõ.",
}

SAMPLE_IDEAS = [
    (
        "🛍️ Web bán quần áo",
        "Làm web bán quần áo đẹp xịn chạy trên điện thoại, có giỏ hàng.",
    ),
    (
        "☕ Menu gọi món tại bàn",
        "Làm menu web cho quán cà phê khách quét mã tại bàn chọn món ghi chú ít đá ít đường.",
    ),
    (
        "📅 Đặt lịch hẹn dịch vụ",
        "Làm web đặt lịch cắt tóc theo khung giờ trống, đặt rồi khóa giờ đó lại, không cần cọc tiền.",
    ),
    (
        "💰 Sổ thu chi cá nhân",
        "Làm web ghi chép thu chi hàng ngày trên điện thoại, đặt hạn mức tháng vượt thì cảnh báo đỏ.",
    ),
]


ENGINE_MODES = {
    "no_llm": "Không dùng LLM (quy tắc cục bộ)",
    "local_llm": "LLM cục bộ (Ollama)",
    "cloud_llm": "LLM đám mây (OpenCode Go)",
}
ENGINE_LABELS_TO_MODES = {label: mode for mode, label in ENGINE_MODES.items()}


class ActivityHandle:
    """Thẻ trạng thái gọn cho các tác vụ dài (st.status + thời gian chạy)."""

    def __init__(self, label: str):
        self._started = time.monotonic()
        self._status = st.status(label, expanded=False, state="running")

    def running(self, label: str, restart: bool = False) -> None:
        if restart:
            self._started = time.monotonic()
        self._status.update(label=label, state="running", expanded=False)

    def complete(self, label: str) -> None:
        elapsed = time.monotonic() - self._started
        self._status.update(
            label=f"{label} ({elapsed:.1f} giây)",
            state="complete",
            expanded=False,
        )

    def fail(self, label: str) -> None:
        elapsed = time.monotonic() - self._started
        self._status.update(
            label=f"{label} ({elapsed:.1f} giây)",
            state="error",
            expanded=False,
        )


@st.cache_resource
def get_pipeline(_schema_version: str = "2.1-exceptions") -> PromptOptimizerPipeline:
    return PromptOptimizerPipeline()


@st.cache_data(ttl=300, show_spinner=False)
def load_opencode_go_models() -> list[str]:
    try:
        return list_opencode_go_models()
    except Exception:
        return []


def init_state() -> None:
    defaults = {
        "turn_id": 0,
        "gen_version": 0,
        "raw_input_box": "",
        "stage": "idle",  # idle | clarifying | ready | blocked
        "norm_result": None,
        "analysis_result": None,
        "saved_answers": {},
        "opt_package": None,
        "edited_prompt_text": "",
        "last_error": None,
        "engine_mode": "no_llm",
        "ollama_model_name": DEFAULT_OLLAMA_MODEL,
        "cloud_model_name": OPENCODE_GO_DEFAULT_MODEL,
        "cloud_api_key": "",
        "cloud_message_history": None,
        "cloud_questions": [],
        "active_raw_text": "",
        "llm_session_id": uuid.uuid4().hex,
        "history": [],
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def render_stepper(stage: str) -> None:
    s1 = "active" if stage == "idle" else "done"
    s2 = "active" if stage == "clarifying" else ("done" if stage == "ready" else "")
    s3 = "active" if stage == "ready" else ""
    st.markdown(
        f"""
        <div class="stepper">
            <div class="step-item {s1}">① Mô tả ý tưởng bằng tiếng Việt</div>
            <div class="step-item {s2}">② Làm rõ các điểm quan trọng</div>
            <div class="step-item {s3}">③ Tùy chỉnh & Sao chép Prompt</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _run_cloud_phase1(cleaned: str, activity: ActivityHandle) -> None:
    try:
        turn = agent_runtime.ask_clarifying_questions(
            raw_text=cleaned,
            cloud_model=st.session_state["cloud_model_name"],
            cloud_api_key=st.session_state["cloud_api_key"],
            session_id=st.session_state["llm_session_id"],
        )
    except ModelNotReadyError as exc:
        st.session_state["last_error"] = str(exc)
        st.session_state["stage"] = "idle"
        activity.fail("❌ Phân tích yêu cầu thất bại")
        return

    payload = turn.payload
    if payload.blocked:
        st.session_state["analysis_result"] = SimpleNamespace(
            blocked=True,
            block_type=payload.block_type or "info",
            block_message=payload.block_message or payload.summary,
            product_type={"name": payload.detected_domain or ""},
            pre_answered={},
            explicit_exclusions=[],
            exception_warnings=[],
            selected_questions=[],
            detected_platforms=[],
            explicit_features=[],
        )
        st.session_state["stage"] = "blocked"
        activity.complete("✅ Đã kiểm tra yêu cầu xong")
        return

    questions = [
        {
            "qid": q.id,
            "question": q.question,
            "options": list(q.options),
            "unconfirmed_note": "",
        }
        for q in payload.questions
    ]
    pre_answered = {"agent_summary": payload.summary} if payload.summary else {}
    st.session_state["analysis_result"] = SimpleNamespace(
        blocked=False,
        block_type="",
        block_message="",
        product_type={"name": payload.detected_domain or "Đã tra cứu knowledge base"},
        pre_answered=pre_answered,
        explicit_exclusions=[],
        exception_warnings=[],
        selected_questions=questions,
        detected_platforms=[],
        explicit_features=[],
    )
    st.session_state["norm_result"] = None
    st.session_state["cloud_message_history"] = turn.message_history
    st.session_state["cloud_questions"] = questions
    st.session_state["stage"] = "clarifying"
    if len(questions) == 0:
        run_generation({}, activity=activity)
        return
    domain = payload.detected_domain or "sản phẩm phần mềm"
    activity.complete(
        f"✅ Đã phân tích xong — nhận diện: {domain} ({len(questions)} câu hỏi làm rõ)"
    )


def start_new_analysis(raw_text: str) -> None:
    cleaned = (raw_text or "").strip()
    if not cleaned:
        st.warning("Bạn hãy nhập vài dòng mô tả ý tưởng phần mềm muốn làm trước nhé.")
        return

    st.session_state["turn_id"] += 1
    st.session_state["norm_result"] = None
    st.session_state["analysis_result"] = None
    st.session_state["saved_answers"] = {}
    st.session_state["opt_package"] = None
    st.session_state["edited_prompt_text"] = ""
    st.session_state["last_error"] = None
    st.session_state["cloud_message_history"] = None
    st.session_state["cloud_questions"] = []
    st.session_state["active_raw_text"] = cleaned

    if st.session_state.get("engine_mode") == "cloud_llm":
        activity = ActivityHandle(
            "🔎 Đang phân tích yêu cầu bằng agent (có thể mất 15–40 giây)…"
        )
        _run_cloud_phase1(cleaned, activity)
        return

    pipeline = get_pipeline()
    norm, analysis = pipeline.step1_to_3_analyze(cleaned)
    st.session_state["norm_result"] = norm
    st.session_state["analysis_result"] = analysis

    if analysis.blocked:
        st.session_state["stage"] = "blocked"
    elif len(analysis.selected_questions) == 0:
        run_generation({})
    else:
        st.session_state["stage"] = "clarifying"


def run_generation(
    answers: dict[str, str], activity: ActivityHandle | None = None
) -> None:
    engine_mode = st.session_state.get("engine_mode")
    if engine_mode == "cloud_llm":
        gen_label = "✍️ Đang soạn bản Prompt cuối bằng agent (có thể mất 15–40 giây)…"
        if activity is None:
            activity = ActivityHandle(gen_label)
        else:
            activity.running(gen_label, restart=True)
    elif engine_mode == "local_llm":
        gen_label = "✍️ Đang tổng hợp bản Prompt với Ollama…"
        if activity is None:
            activity = ActivityHandle(gen_label)
        else:
            activity.running(gen_label, restart=True)
    else:
        activity = None

    pipeline = get_pipeline()
    st.session_state["saved_answers"] = dict(answers)
    try:
        if engine_mode == "cloud_llm":
            raw_text = st.session_state.get("active_raw_text") or ""
            result = agent_runtime.generate_final_prompt(
                raw_text=raw_text,
                questions=st.session_state.get("cloud_questions") or [],
                user_answers=answers,
                message_history=st.session_state.get("cloud_message_history"),
                cloud_model=st.session_state["cloud_model_name"],
                cloud_api_key=st.session_state["cloud_api_key"],
                session_id=st.session_state["llm_session_id"],
            )
            pkg = SimpleNamespace(
                final_prompt=result.prompt,
                engine_used=f"OpenCode Go ({st.session_state['cloud_model_name']}) · KB Agent",
            )
            st.session_state["cloud_message_history"] = result.message_history
        else:
            pkg = pipeline.step4_to_6_generate(
                norm=st.session_state["norm_result"],
                analysis=st.session_state["analysis_result"],
                user_answers=answers,
                mode=engine_mode,
                ollama_model=st.session_state["ollama_model_name"],
                cloud_model=st.session_state["cloud_model_name"],
                cloud_api_key=st.session_state["cloud_api_key"],
                session_id=st.session_state["llm_session_id"],
            )
        st.session_state["opt_package"] = pkg
        st.session_state["gen_version"] += 1
        st.session_state["edited_prompt_text"] = pkg.final_prompt
        st.session_state["last_error"] = None
        st.session_state["stage"] = "ready"
        if activity is not None:
            activity.complete("✅ Đã tạo xong bản Prompt")

        # Lưu vào lịch sử phiên làm việc cho khách dễ mở lại
        raw_for_history = st.session_state.get("active_raw_text") or ""
        if not raw_for_history:
            raw_for_history = pkg.normalization.raw_text
        item = {
            "time": datetime.now().strftime("%H:%M"),
            "title": raw_for_history[:46] + ("..." if len(raw_for_history) > 46 else ""),
            "raw": raw_for_history,
            "prompt": pkg.final_prompt,
            "engine_used": pkg.engine_used,
        }
        hist = st.session_state["history"]
        if not hist or hist[0]["prompt"] != item["prompt"]:
            st.session_state["history"] = [item] + hist[:9]
    except ModelNotReadyError as exc:
        st.session_state["last_error"] = str(exc)
        st.session_state["stage"] = "clarifying"
        if activity is not None:
            activity.fail("❌ Chưa tạo được bản Prompt")


def apply_style_preset(current_prompt: str, new_style_sentence: str) -> str:
    """Thay thế thông minh dòng đề xuất giao diện trong mục Giả định có thể sửa."""
    default_ui_lines = [
        "Đề xuất dùng nền sáng, ảnh sản phẩm lớn và nút thêm vào giỏ dễ nhìn.",
        "Đề xuất dùng nền sáng, ảnh sản phẩm/khối nội dung lớn, độ tương phản chữ cao và nút hành động chính nổi bật.",
    ]
    for old_line in default_ui_lines:
        if old_line in current_prompt:
            return current_prompt.replace(old_line, new_style_sentence)

    lines = current_prompt.splitlines()
    for i, line in enumerate(lines):
        if any(k in line.lower() for k in ["nền sáng", "nền trắng", "nền kem", "tông trắng"]):
            prefix = "- " if line.lstrip().startswith("-") else ""
            lines[i] = f"{prefix}{new_style_sentence}"
            return "\n".join(lines)

    if "## Giả định có thể sửa" in current_prompt:
        return current_prompt.replace(
            "## Giả định có thể sửa\n",
            f"## Giả định có thể sửa\n- {new_style_sentence}\n",
        )
    return current_prompt + f"\n\n- Giao diện: {new_style_sentence}"


def render_clipboard_button(text_to_copy: str) -> None:
    escaped_js = json.dumps(text_to_copy, ensure_ascii=False)
    components.html(
        f"""
        <div style="display:flex;align-items:center;gap:12px;font-family:sans-serif;">
            <button id="copyBtn" style="
                background:#2563eb;color:#ffffff;border:none;border-radius:10px;
                padding:10px 20px;font-size:14.5px;font-weight:600;cursor:pointer;
                box-shadow:0 3px 10px rgba(37,99,235,0.25);
            ">📋 Sao chép Prompt</button>
            <span id="copyMsg" style="color:#15803d;font-size:13.5px;font-weight:600;"></span>
        </div>
        <script>
        const btn = document.getElementById('copyBtn');
        const msg = document.getElementById('copyMsg');
        const payload = {escaped_js};
        btn.addEventListener('click', async () => {{
            try {{
                await navigator.clipboard.writeText(payload);
                msg.textContent = '✓ Đã sao chép vào bộ nhớ tạm! Sẵn sàng dán vào AI lập trình.';
            }} catch (err) {{
                const ta = document.createElement('textarea');
                ta.value = payload;
                document.body.appendChild(ta);
                ta.select();
                document.execCommand('copy');
                document.body.removeChild(ta);
                msg.textContent = '✓ Đã sao chép vào bộ nhớ tạm! Sẵn sàng dán vào AI lập trình.';
            }}
        }});
        </script>
        """,
        height=50,
    )


init_state()

pending_mode = st.session_state.pop("pending_mode_switch", None)
if pending_mode in ENGINE_MODES:
    st.session_state["engine_mode"] = pending_mode
    st.session_state["engine_mode_radio"] = ENGINE_MODES[pending_mode]

# ================= THANH BÊN DÀNH CHO KHÁCH HÀNG =================
with st.sidebar:
    st.markdown("### ✨ PromptCraft VN")
    st.caption("Công cụ giúp bạn diễn đạt ý tưởng phần mềm thành bản yêu cầu rõ ràng, đầy đủ tiêu chí kiểm tra trước khi đưa cho AI viết code hoặc gửi lập trình viên.")

    if st.button("➕ Tạo yêu cầu mới", width="stretch"):
        st.session_state["raw_input_box"] = ""
        st.session_state["stage"] = "idle"
        st.session_state["opt_package"] = None
        st.session_state["last_error"] = None
        st.rerun()

    st.divider()
    st.markdown("#### 🕘 Prompt vừa tạo gần đây")
    if not st.session_state["history"]:
        st.caption("Chưa có lịch sử trong phiên này.")
    else:
        for idx, h in enumerate(st.session_state["history"]):
            if st.button(f"📄 {h['time']} · {h['title']}", key=f"hist_btn_{idx}", width="stretch"):
                st.session_state["raw_input_box"] = h["raw"]
                st.session_state["active_raw_text"] = h["raw"]
                st.session_state["analysis_result"] = None
                st.session_state["norm_result"] = None
                st.session_state["saved_answers"] = {}
                st.session_state["last_error"] = None
                st.session_state["opt_package"] = SimpleNamespace(
                    final_prompt=h["prompt"],
                    engine_used=h.get("engine_used", "Lịch sử phiên"),
                )
                st.session_state["edited_prompt_text"] = h["prompt"]
                st.session_state["gen_version"] += 1
                st.session_state["stage"] = "ready"
                st.rerun()

    st.divider()
    st.markdown("#### 💡 Cách sử dụng hiệu quả")
    st.caption(
        "1. Viết tự nhiên thứ bạn cần xây dựng.\n"
        "2. Trả lời các câu hỏi làm rõ để chốt phạm vi.\n"
        "3. Đổi màu sắc/giả định nếu muốn rồi bấm **Sao chép Prompt** dán vào ChatGPT, Claude, Gemini hoặc Cursor."
    )

    with st.expander("⚙️ Cài đặt mô hình AI (Nâng cao)"):
        mode_keys = list(ENGINE_MODES.keys())
        current_mode = st.session_state.get("engine_mode", "no_llm")
        default_idx = mode_keys.index(current_mode) if current_mode in mode_keys else 0
        selected_mode_label = st.radio(
            "Chế độ xử lý:",
            options=[ENGINE_MODES[m] for m in mode_keys],
            index=default_idx,
            key="engine_mode_radio",
            help="Chọn rõ nguồn tạo Prompt: không dùng LLM, LLM chạy trên máy hoặc LLM đám mây OpenCode Go.",
        )
        st.session_state["engine_mode"] = ENGINE_LABELS_TO_MODES[selected_mode_label]

        if st.session_state["engine_mode"] == "local_llm":
            ollama_info = check_ollama_status()
            if ollama_info["online"]:
                st.success(f"Đã kết nối Ollama trên máy ({len(ollama_info['models'])} model)")
                model_choices = ollama_info["models"] or [DEFAULT_OLLAMA_MODEL]
                current_ollama = st.session_state.get("ollama_model_name")
                if current_ollama and current_ollama not in model_choices:
                    model_choices = [current_ollama] + model_choices
                ollama_idx = model_choices.index(current_ollama) if current_ollama in model_choices else 0
                st.session_state["ollama_model_name"] = st.selectbox(
                    "Mô hình Ollama:", model_choices, index=ollama_idx
                )
            else:
                st.warning("Chưa kết nối được Ollama trên máy.")
                st.session_state["ollama_model_name"] = st.text_input(
                    "Tên model Ollama:", value=st.session_state["ollama_model_name"]
                )

        elif st.session_state["engine_mode"] == "cloud_llm":
            st.caption(
                "Agent đọc knowledge base qua MCP (chỉ đọc) rồi gửi nội dung tới OpenCode Go "
                "để hỏi làm rõ và soạn bản Prompt cuối. Mỗi bước có thể mất 15–40 giây."
            )
            st.session_state["cloud_api_key"] = st.text_input(
                "API key OpenCode Go:",
                value=st.session_state["cloud_api_key"],
                type="password",
                placeholder="oc_sk_...",
                help="Tạo key tại OpenCode Console → Account → Personal API keys. Key chỉ lưu trong phiên làm việc này.",
            )
            cloud_models = load_opencode_go_models()
            current_cloud = st.session_state.get("cloud_model_name") or OPENCODE_GO_DEFAULT_MODEL
            if cloud_models:
                if current_cloud not in cloud_models:
                    cloud_models = [current_cloud] + cloud_models
                st.session_state["cloud_model_name"] = st.selectbox(
                    "Mô hình OpenCode Go:",
                    cloud_models,
                    index=cloud_models.index(current_cloud),
                )
            else:
                st.caption("Không tải được danh sách model từ OpenCode Go; bạn có thể nhập tay tên model.")
                st.session_state["cloud_model_name"] = st.text_input(
                    "Tên model OpenCode Go:", value=current_cloud
                )
        else:
            st.caption(
                "Không gọi mô hình AI: hệ thống dùng bộ tổng hợp quy tắc cục bộ, luôn chạy được khi không có mạng."
            )

# ================= TIÊU ĐỀ & THANH TIẾN TRÌNH =================
pending_fallback_raw = st.session_state.pop("pending_no_llm_fallback", None)
if pending_fallback_raw is not None:
    start_new_analysis(pending_fallback_raw)
    if st.session_state.get("stage") == "clarifying":
        run_generation({})
    st.rerun()

pending_answers = st.session_state.pop("pending_generate_answers", None)
if pending_answers is not None:
    run_generation(pending_answers)
    st.rerun()

st.markdown(
    """
    <div class="app-header">
        <h1>✨ Trợ lý Chuẩn hóa Yêu cầu Phần mềm</h1>
        <p>Chuyển mô tả tiếng Việt đời thường thành bản đặc tả rõ tính năng, đúng phạm vi mong muốn và có sẵn các bước kiểm tra sản phẩm.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

render_stepper(st.session_state["stage"])

# ================= VÙNG 1: NHẬP Ý TƯỞNG =================
st.markdown("#### 1. Bạn đang muốn làm website hay ứng dụng gì?")
st.caption("Có thể viết ngắn gọn hoặc dùng từ viết tắt đời thường (`đt`, `sp`, `gh`, `ko cần thanh toán`...). Hoặc bấm thử một gợi ý bên dưới:")

sample_cols = st.columns(4)
for col, (label, sample_txt) in zip(sample_cols, SAMPLE_IDEAS):
    if col.button(label, width="stretch"):
        st.session_state["raw_input_box"] = sample_txt
        st.session_state["stage"] = "idle"
        st.rerun()

raw_val = st.text_area(
    "Mô tả ý tưởng của bạn:",
    key="raw_input_box",
    height=95,
    label_visibility="collapsed",
    placeholder="Ví dụ: Làm web bán quần áo đẹp xịn chạy trên điện thoại, có giỏ hàng...",
)

act_col1, act_col2 = st.columns([1.4, 3.6])
if act_col1.button("🔍 Phân tích & Làm rõ yêu cầu", type="primary", width="stretch"):
    start_new_analysis(raw_val)
if st.session_state.get("engine_mode") == "cloud_llm":
    act_col2.caption(
        "⏳ Chế độ agent: mỗi bước có thể mất 15–40 giây; trạng thái sẽ hiển thị ngay sau khi bấm."
    )

if st.session_state.get("last_error") and st.session_state.get("stage") == "idle":
    st.error(f"⚠️ {st.session_state['last_error']}")
    if st.button("🔄 Thử lại phân tích", width="stretch"):
        start_new_analysis(raw_val)
        st.rerun()

# ================= VÙNG NGOẠI LỆ CHẶN SỚM =================
if st.session_state["stage"] == "blocked" and st.session_state["analysis_result"] is not None:
    ana_blocked = st.session_state["analysis_result"]
    st.markdown("---")
    if ana_blocked.block_type == "unsafe_or_prohibited":
        st.error(f"🛑 **Không thể tạo đặc tả cho yêu cầu này:** {ana_blocked.block_message}")
    else:
        st.info(f"💡 {ana_blocked.block_message}")

# ================= VÙNG 2: HỎI ĐÁP LÀM RÕ NHU CẦU =================
if st.session_state["stage"] in {"clarifying", "ready"} and st.session_state["analysis_result"] is not None:
    norm_res = st.session_state["norm_result"]
    ana_res = st.session_state["analysis_result"]
    turn_id = st.session_state["turn_id"]

    st.markdown("---")
    for warn_msg in getattr(ana_res, "exception_warnings", []):
        st.warning(f"📌 {warn_msg}")
    noted_points = list(ana_res.pre_answered.values()) + list(ana_res.explicit_exclusions)
    noted_html = (
        "<br/>".join(f"• {html.escape(p)}" for p in noted_points[:3])
        if noted_points
        else "• Hệ thống đã nhận diện mục tiêu chính và chọn ra các điểm quan trọng nhất cần bạn xác nhận thêm."
    )
    st.markdown(
        f"""
        <div class="summary-box">
            <b>🎯 Loại sản phẩm nhận diện:</b> {html.escape(ana_res.product_type['name'])}<br/>
            <span style="color:#475569;">{noted_html}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    questions = ana_res.selected_questions
    collected_answers: dict[str, str] = {}
    if len(questions) == 0:
        st.success("✅ Mô tả ban đầu của bạn đã rất đầy đủ — hệ thống đã tạo ngay bản Prompt hoàn chỉnh bên dưới!")
    else:
        st.markdown(f"#### 2. Xác nhận nhanh {len(questions)} điểm quan trọng")
        st.caption("Các câu trả lời này giúp AI lập trình làm đúng thứ bạn cần và không tự ý vẽ thêm tính năng thừa.")

        for idx, q in enumerate(questions, start=1):
            qid = q["qid"]
            with st.container(border=True):
                st.markdown(f"**{idx}. {q['question']}**")
                skip_label = "Chưa quyết định (để trống và ghi chú cần xác nhận sau)"
                custom_label = "Nhập yêu cầu riêng của tôi..."
                radio_options = list(q["options"]) + [custom_label, skip_label]

                prev_val = st.session_state["saved_answers"].get(qid)
                default_idx = 0
                if prev_val == SKIP_TOKEN:
                    default_idx = len(radio_options) - 1
                elif prev_val and prev_val in q["options"]:
                    default_idx = q["options"].index(prev_val)
                elif prev_val:
                    default_idx = len(radio_options) - 2

                choice = st.radio(
                    label=q["question"],
                    options=radio_options,
                    index=default_idx,
                    key=f"q_radio_{turn_id}_{qid}",
                    label_visibility="collapsed",
                )
                if choice == skip_label:
                    collected_answers[qid] = SKIP_TOKEN
                elif choice == custom_label:
                    custom_txt = st.text_input(
                        "Nhập nội dung bạn mong muốn:",
                        value=prev_val if (prev_val and prev_val not in q["options"] and prev_val != SKIP_TOKEN) else "",
                        key=f"q_custom_{turn_id}_{qid}",
                        placeholder="Gõ câu trả lời cụ thể của bạn tại đây...",
                    )
                    collected_answers[qid] = custom_txt.strip() if custom_txt.strip() else SKIP_TOKEN
                else:
                    collected_answers[qid] = choice

        if st.session_state.get("engine_mode") == "cloud_llm":
            st.caption("⏳ Agent sẽ đọc lại knowledge base và soạn bản Prompt; có thể mất 15–40 giây.")
        gen_col1, _ = st.columns([1.6, 3.4])
        if gen_col1.button("✨ Tạo bản Prompt hoàn chỉnh", type="primary", width="stretch"):
            run_generation(collected_answers)

    if st.session_state["last_error"]:
        st.error(f"⚠️ {st.session_state['last_error']}")
        retry_c1, retry_c2 = st.columns(2)
        if retry_c1.button("🔄 Thử kết nối lại (giữ nguyên câu trả lời)", width="stretch"):
            run_generation(collected_answers)
            st.rerun()
        if retry_c2.button("⚡ Chuyển sang Không dùng LLM & Tạo ngay", width="stretch"):
            st.session_state["pending_mode_switch"] = "no_llm"
            if st.session_state.get("engine_mode") == "cloud_llm":
                st.session_state["pending_no_llm_fallback"] = (
                    st.session_state.get("active_raw_text") or ""
                )
            else:
                st.session_state["pending_generate_answers"] = dict(collected_answers)
            st.rerun()

# ================= VÙNG 3: KẾT QUẢ & TÙY CHỈNH CHO KHÁCH HÀNG =================
if st.session_state["stage"] == "ready" and st.session_state["opt_package"] is not None:
    turn_id = st.session_state["turn_id"]
    gen_ver = st.session_state["gen_version"]
    editor_key = f"prompt_editor_{turn_id}_{gen_ver}"

    if editor_key not in st.session_state:
        st.session_state[editor_key] = st.session_state["edited_prompt_text"]

    st.markdown("---")
    st.markdown("#### 3. Bản Prompt của bạn đã sẵn sàng")
    pkg = st.session_state["opt_package"]
    st.caption(
        f"⚡ Đã xử lý bởi: **{pkg.engine_used}** · Bạn có thể đổi nhanh phong cách màu sắc gợi ý hoặc tự sửa trực tiếp ở khung bên trái."
    )

    style_col1, style_col2 = st.columns([2.4, 1.6])
    chosen_style_label = style_col1.selectbox(
        "🎨 Đổi nhanh phong cách màu sắc giao diện (tùy chọn):",
        options=list(THEME_PRESETS.keys()),
        key=f"style_picker_{turn_id}_{gen_ver}",
    )
    if style_col2.button("Áp dụng phong cách màu này", width="stretch"):
        preset_sentence = THEME_PRESETS.get(chosen_style_label)
        if preset_sentence:
            updated_txt = apply_style_preset(st.session_state[editor_key], preset_sentence)
            st.session_state[editor_key] = updated_txt
            st.session_state["edited_prompt_text"] = updated_txt
            st.rerun()

    edit_col, preview_col = st.columns(2)
    with edit_col:
        st.markdown("**✏️ Chỉnh sửa nội dung theo ý bạn:**")
        edited_live = st.text_area(
            "Nội dung Prompt:",
            key=editor_key,
            height=430,
            label_visibility="collapsed",
        )
        st.session_state["edited_prompt_text"] = edited_live

    with preview_col:
        st.markdown("**👁️ Xem trước bản đặc tả dễ đọc:**")
        with st.container(border=True, height=430):
            st.markdown(edited_live)

    out_c1, out_c2, out_c3 = st.columns([2.2, 1.2, 1.6])
    with out_c1:
        render_clipboard_button(edited_live)
    with out_c2:
        st.download_button(
            label="⬇️ Tải về tệp (.md)",
            data=edited_live.encode("utf-8"),
            file_name="yeu_cau_phan_mem_prompt.md",
            mime="text/markdown",
            width="stretch",
        )

    with st.expander("📋 Khung nháp kiểm tra nội dung vừa sao chép (nhấn Ctrl+V để xem thử)"):
        st.text_area(
            "Dán thử nội dung tại đây:",
            value="",
            height=130,
            key=f"paste_check_{turn_id}",
            label_visibility="collapsed",
            placeholder="Nhấn Ctrl+V vào đây nếu bạn muốn kiểm tra lại nội dung vừa sao chép trong Clipboard...",
        )
