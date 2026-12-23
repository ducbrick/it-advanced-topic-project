# -*- coding: utf-8 -*-
"""Kiểm thử tích hợp OpenCode Go (giả lập HTTP, không gọi mạng thật) và 3 chế độ xử lý."""
from __future__ import annotations
import sys
from pathlib import Path
import pytest
import requests

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from optimizer import ModelNotReadyError, PromptOptimizerPipeline
from optimizer import agent as agent_mod
from optimizer import agent_runtime, llm_providers
from optimizer.agent_runtime import (
    ClarifyingQuestion,
    FinalTurn,
    QuestionsPayload,
    QuestionsTurn,
)
from optimizer.config import (
    OPENCODE_GO_BASE_URL,
    OPENCODE_GO_DEFAULT_MODEL,
    OPENCODE_GO_MODELS_URL,
    OPENCODE_GO_USER_AGENT,
)


class DummyResponse:
    def __init__(self, status_code=200, payload=None, headers=None, text=""):
        self.status_code = status_code
        self._payload = payload
        self.headers = headers or {}
        self.text = text

    def json(self):
        if isinstance(self._payload, Exception):
            raise self._payload
        return self._payload

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"HTTP {self.status_code}")


def _sample_analysis():
    pipeline = PromptOptimizerPipeline()
    norm, analysis = pipeline.step1_to_3_analyze(
        "Làm web bán túi vải chạy trên điện thoại, có giỏ hàng."
    )
    return pipeline, norm, analysis


def test_chat_opencode_go_sends_required_headers_and_parses_content(monkeypatch):
    captured = {}

    def fake_post(url, json=None, headers=None, timeout=None):
        captured.update(url=url, json=json, headers=headers, timeout=timeout)
        return DummyResponse(
            200,
            {"choices": [{"message": {"content": "  Xây dựng website bán túi vải.  "}}]},
        )

    monkeypatch.setattr(llm_providers.requests, "post", fake_post)
    messages = [{"role": "user", "content": "xin chào"}]
    content = llm_providers.chat_opencode_go(
        model="deepseek-v4.1-flash",
        api_key="oc_sk_test_key",
        messages=messages,
        session_id="session-abc",
    )

    assert content == "Xây dựng website bán túi vải."
    assert captured["url"] == f"{OPENCODE_GO_BASE_URL}/chat/completions"
    assert captured["headers"]["Authorization"] == "Bearer oc_sk_test_key"
    assert captured["headers"]["User-Agent"] == OPENCODE_GO_USER_AGENT
    assert captured["headers"]["User-Agent"] != "python-requests"
    assert captured["headers"]["x-opencode-session"] == "session-abc"
    assert captured["json"]["model"] == "deepseek-v4.1-flash"
    assert captured["json"]["messages"] == messages
    assert captured["json"]["stream"] is False


def test_chat_opencode_go_requires_api_key_before_http_call(monkeypatch):
    def fail_post(*args, **kwargs):
        raise AssertionError("Không được gọi HTTP khi thiếu API key")

    monkeypatch.setattr(llm_providers.requests, "post", fail_post)
    with pytest.raises(ModelNotReadyError) as exc_info:
        llm_providers.chat_opencode_go("deepseek-v4.1-flash", "", [{"role": "user", "content": "hi"}])
    assert "API key OpenCode Go" in str(exc_info.value)


def test_cloud_mode_requires_api_key_in_pipeline(monkeypatch):
    def fail_post(*args, **kwargs):
        raise AssertionError("Không được gọi HTTP khi thiếu API key")

    monkeypatch.setattr(llm_providers.requests, "post", fail_post)
    pipeline, norm, analysis = _sample_analysis()
    with pytest.raises(ModelNotReadyError):
        pipeline.step4_to_6_generate(
            norm,
            analysis,
            user_answers={},
            mode="cloud_llm",
            cloud_model=OPENCODE_GO_DEFAULT_MODEL,
            cloud_api_key="",
            session_id="sess-1",
        )


@pytest.mark.parametrize(
    "status_code,expected",
    [
        (401, "API key OpenCode Go"),
        (402, "số dư"),
        (403, "quyền"),
        (404, "Không tìm thấy model"),
        (429, "giới hạn"),
        (500, "sự cố"),
    ],
)
def test_chat_opencode_go_maps_http_errors_without_leaking_key(monkeypatch, status_code, expected):
    key = "oc_sk_secret_should_not_leak"
    monkeypatch.setattr(
        llm_providers.requests,
        "post",
        lambda *a, **k: DummyResponse(
            status_code,
            {"error": {"message": "chi tiết lỗi từ máy chủ"}},
            headers={"Retry-After": "30"},
        ),
    )
    with pytest.raises(ModelNotReadyError) as exc_info:
        llm_providers.chat_opencode_go(
            "deepseek-v4.1-flash",
            key,
            [{"role": "user", "content": "hi"}],
            session_id="sess-1",
        )
    message = str(exc_info.value)
    assert expected in message
    assert key not in message
    if status_code == 429:
        assert "30" in message


def test_chat_opencode_go_maps_timeout_and_connection_error(monkeypatch):
    def timeout_post(*args, **kwargs):
        raise requests.Timeout()

    monkeypatch.setattr(llm_providers.requests, "post", timeout_post)
    with pytest.raises(ModelNotReadyError) as exc_info:
        llm_providers.chat_opencode_go(
            "deepseek-v4.1-flash",
            "oc_sk_test",
            [{"role": "user", "content": "hi"}],
        )
    assert "không phản hồi" in str(exc_info.value).lower()

    def connection_post(*args, **kwargs):
        raise requests.ConnectionError()

    monkeypatch.setattr(llm_providers.requests, "post", connection_post)
    with pytest.raises(ModelNotReadyError) as exc_info:
        llm_providers.chat_opencode_go(
            "deepseek-v4.1-flash",
            "oc_sk_test",
            [{"role": "user", "content": "hi"}],
        )
    assert "Không kết nối được" in str(exc_info.value)


def test_chat_opencode_go_rejects_empty_response_content(monkeypatch):
    monkeypatch.setattr(
        llm_providers.requests,
        "post",
        lambda *a, **k: DummyResponse(200, {"choices": [{"message": {"content": "   "}}]}),
    )
    with pytest.raises(ModelNotReadyError):
        llm_providers.chat_opencode_go(
            "deepseek-v4.1-flash",
            "oc_sk_test",
            [{"role": "user", "content": "hi"}],
        )


def test_list_opencode_go_models_filters_chat_models(monkeypatch):
    captured = {}

    def fake_get(url, timeout=None):
        captured["url"] = url
        return DummyResponse(
            200,
            {
                "object": "list",
                "data": [
                    {"id": "deepseek-v4.1-flash", "type": "chat"},
                    {"id": "text-embedding-3-small", "type": "embedding"},
                    {"id": "deepseek-v4.1-flash", "type": "chat"},
                    {"id": "jev-1.14", "type": "decision"},
                    {"id": "glm-5.3", "type": "chat"},
                ],
            },
        )

    monkeypatch.setattr(llm_providers.requests, "get", fake_get)
    models = llm_providers.list_opencode_go_models()
    assert captured["url"] == OPENCODE_GO_MODELS_URL
    assert models == ["deepseek-v4.1-flash", "glm-5.3"]


def test_pipeline_cloud_mode_returns_structured_prompt_and_engine_label(monkeypatch):
    captured = {}

    def fake_chat_opencode_go(model, api_key, messages, session_id="", timeout=None):
        captured.update(model=model, api_key=api_key, messages=messages, session_id=session_id)
        return "Xây dựng website bán túi vải cho khách xem sản phẩm và dùng giỏ hàng trên điện thoại."

    monkeypatch.setattr(agent_mod, "chat_opencode_go", fake_chat_opencode_go)
    pipeline, norm, analysis = _sample_analysis()
    pkg = pipeline.step4_to_6_generate(
        norm,
        analysis,
        user_answers={},
        mode="cloud_llm",
        cloud_model="deepseek-v4.1-flash",
        cloud_api_key="oc_sk_test",
        session_id="sess-xyz",
    )

    assert captured["model"] == "deepseek-v4.1-flash"
    assert captured["api_key"] == "oc_sk_test"
    assert captured["session_id"] == "sess-xyz"
    assert [m["role"] for m in captured["messages"]] == ["system", "user"]
    assert pkg.engine_used == "OpenCode Go (deepseek-v4.1-flash)"
    for section in [
        "## Mục tiêu",
        "## Nền tảng",
        "## Tính năng",
        "## Ràng buộc đã xác nhận",
        "## Giả định có thể sửa",
        "## Tiêu chí nghiệm thu",
    ]:
        assert section in pkg.final_prompt
    goal_block = pkg.final_prompt.split("## Mục tiêu", 1)[1].split("## Nền tảng", 1)[0]
    assert "Xây dựng website bán túi vải" in goal_block


def test_cloud_failure_does_not_silently_fall_back(monkeypatch):
    def failing_chat(*args, **kwargs):
        raise ModelNotReadyError("Lỗi OpenCode Go giả lập")

    monkeypatch.setattr(agent_mod, "chat_opencode_go", failing_chat)
    pipeline, norm, analysis = _sample_analysis()
    with pytest.raises(ModelNotReadyError):
        pipeline.step4_to_6_generate(
            norm,
            analysis,
            user_answers={},
            mode="cloud_llm",
            cloud_api_key="oc_sk_test",
            session_id="sess-1",
        )


def test_no_llm_and_local_llm_never_call_cloud(monkeypatch):
    def fail_chat(*args, **kwargs):
        raise AssertionError("Không được gọi OpenCode Go ở chế độ không dùng LLM/cục bộ")

    monkeypatch.setattr(agent_mod, "chat_opencode_go", fail_chat)
    monkeypatch.setattr(agent_mod, "check_ollama_status", lambda *a, **kw: {"online": False, "models": []})
    pipeline, norm, analysis = _sample_analysis()

    pkg = pipeline.step4_to_6_generate(norm, analysis, user_answers={}, mode="no_llm")
    assert pkg.engine_used == "Local Rule-Guided Agent (Offline Ready)"
    assert "## Tiêu chí nghiệm thu" in pkg.final_prompt

    with pytest.raises(ModelNotReadyError):
        pipeline.step4_to_6_generate(norm, analysis, user_answers={}, mode="local_llm")


def test_streamlit_ui_has_explicit_three_modes_and_cloud_inputs(monkeypatch):
    from streamlit.testing.v1 import AppTest

    def fake_get(url, timeout=None):
        return DummyResponse(
            200,
            {
                "data": [
                    {"id": "deepseek-v4.1-flash", "type": "chat"},
                    {"id": "glm-5.3", "type": "chat"},
                ]
            },
        )

    monkeypatch.setattr(llm_providers.requests, "get", fake_get)
    at = AppTest.from_file(str(ROOT_DIR / "app.py"), default_timeout=40)
    at.run()
    assert not at.exception

    mode_radios = [r for r in at.radio if any("OpenCode Go" in str(o) for o in r.options)]
    assert len(mode_radios) == 1
    options = [str(o) for o in mode_radios[0].options]
    assert any("Không dùng LLM" in o for o in options)
    assert any("LLM cục bộ" in o for o in options)
    assert any("OpenCode Go" in o for o in options)
    assert not any("Tự động" in o for o in options)

    mode_radios[0].set_value("LLM đám mây (OpenCode Go)").run()
    assert not at.exception
    assert any("API key OpenCode Go" in str(ti.label) for ti in at.text_input)
    assert any("Mô hình OpenCode Go" in str(sb.label) for sb in at.selectbox)


def test_streamlit_cloud_error_shows_retry_and_fallback_to_no_llm(monkeypatch):
    from streamlit.testing.v1 import AppTest

    history_marker = ["phase1-history"]

    def fake_ask(**kwargs):
        return QuestionsTurn(
            payload=QuestionsPayload(
                summary="Đã nhận diện web bán quần áo có giỏ hàng.",
                detected_domain="Website thương mại điện tử",
                questions=[
                    ClarifyingQuestion(
                        id="payment_flow",
                        question="Khách có cần thanh toán trực tuyến không?",
                        options=["Chưa cần, chỉ giỏ hàng", "Có, thanh toán trực tuyến"],
                    )
                ],
            ),
            message_history=history_marker,
        )

    def failing_final(**kwargs):
        assert kwargs["message_history"] is history_marker
        raise ModelNotReadyError("Lỗi OpenCode Go giả lập")

    def fake_get(url, timeout=None):
        return DummyResponse(
            200,
            {"data": [{"id": "deepseek-v4.1-flash", "type": "chat"}]},
        )

    monkeypatch.setattr(agent_runtime, "ask_clarifying_questions", fake_ask)
    monkeypatch.setattr(agent_runtime, "generate_final_prompt", failing_final)
    monkeypatch.setattr(llm_providers.requests, "get", fake_get)
    at = AppTest.from_file(str(ROOT_DIR / "app.py"), default_timeout=40)
    at.run()

    mode_radio = next(r for r in at.radio if any("OpenCode Go" in str(o) for o in r.options))
    mode_radio.set_value("LLM đám mây (OpenCode Go)").run()
    key_input = next(t for t in at.text_input if "API key OpenCode Go" in str(t.label))
    key_input.input("oc_sk_test").run()

    sample_btn = next(b for b in at.button if "Web bán quần áo" in b.label)
    sample_btn.click().run()
    analyze_btn = next(b for b in at.button if "Phân tích & Làm rõ yêu cầu" in b.label)
    analyze_btn.click().run()
    generate_btn = next(b for b in at.button if "Tạo bản Prompt hoàn chỉnh" in b.label)
    generate_btn.click().run()

    assert not at.exception
    assert any("Lỗi OpenCode Go giả lập" in str(e.value) for e in at.error)
    assert any("Chưa tạo được bản Prompt" in s.label and s.state == "error" for s in at.status)
    assert any("Thử kết nối lại" in b.label for b in at.button)
    fallback_btn = next(b for b in at.button if "Chuyển sang Không dùng LLM" in b.label)
    fallback_btn.click().run()

    assert not at.exception
    mode_radio = next(r for r in at.radio if any("OpenCode Go" in str(o) for o in r.options))
    assert mode_radio.value == "Không dùng LLM (quy tắc cục bộ)"
    assert not at.error
    assert any("## Mục tiêu" in ta.value for ta in at.text_area)
    assert any("360" in ta.value for ta in at.text_area)


def test_streamlit_cloud_agent_success_and_history_restore(monkeypatch):
    from streamlit.testing.v1 import AppTest

    history_marker = ["phase1-history"]
    calls = {"ask": 0, "final": 0}

    def fake_ask(**kwargs):
        calls["ask"] += 1
        return QuestionsTurn(
            payload=QuestionsPayload(
                summary="Đã tra cứu sản phẩm thương mại điện tử.",
                detected_domain="Website thương mại điện tử",
                questions=[
                    ClarifyingQuestion(
                        id="payment_flow",
                        question="Khách có cần thanh toán trực tuyến không?",
                        options=["Chưa cần, chỉ giỏ hàng", "Có, thanh toán trực tuyến"],
                    )
                ],
            ),
            message_history=history_marker,
        )

    def fake_final(**kwargs):
        calls["final"] += 1
        assert kwargs["message_history"] is history_marker
        assert kwargs["questions"][0]["qid"] == "payment_flow"
        assert kwargs["user_answers"]["payment_flow"] == "Chưa cần, chỉ giỏ hàng"
        return FinalTurn(
            prompt=(
                "## Mục tiêu\nAgent prompt cho web bán quần áo.\n\n"
                "## Nền tảng\nĐiện thoại.\n\n"
                "## Tính năng\n- Giỏ hàng.\n\n"
                "## Ràng buộc đã xác nhận\n- Chưa cần thanh toán.\n\n"
                "## Giả định có thể sửa\n- Lưu localStorage.\n\n"
                "## Tiêu chí nghiệm thu\n1. Kiểm tra giỏ hàng."
            ),
            message_history=history_marker + ["phase2"],
        )

    def fake_get(url, timeout=None):
        return DummyResponse(
            200,
            {"data": [{"id": "deepseek-v4.1-flash", "type": "chat"}]},
        )

    monkeypatch.setattr(agent_runtime, "ask_clarifying_questions", fake_ask)
    monkeypatch.setattr(agent_runtime, "generate_final_prompt", fake_final)
    monkeypatch.setattr(llm_providers.requests, "get", fake_get)
    at = AppTest.from_file(str(ROOT_DIR / "app.py"), default_timeout=40)
    at.run()

    mode_radio = next(r for r in at.radio if any("OpenCode Go" in str(o) for o in r.options))
    mode_radio.set_value("LLM đám mây (OpenCode Go)").run()
    key_input = next(t for t in at.text_input if "API key OpenCode Go" in str(t.label))
    key_input.input("oc_sk_test").run()
    sample_btn = next(b for b in at.button if "Web bán quần áo" in b.label)
    sample_btn.click().run()
    analyze_btn = next(b for b in at.button if "Phân tích & Làm rõ yêu cầu" in b.label)
    analyze_btn.click().run()
    assert not at.exception
    assert calls["ask"] == 1
    assert any(
        "Đã phân tích xong" in s.label and "1 câu hỏi làm rõ" in s.label and s.state == "complete"
        for s in at.status
    )
    generate_btn = next(b for b in at.button if "Tạo bản Prompt hoàn chỉnh" in b.label)
    generate_btn.click().run()
    assert not at.exception
    assert not at.error
    assert calls["final"] == 1
    assert any(
        "Đã tạo xong bản Prompt" in s.label and s.state == "complete" for s in at.status
    )
    assert any("Agent prompt cho web bán quần áo" in ta.value for ta in at.text_area)

    at.run()
    hist_btn = next(b for b in at.button if "📄" in b.label)
    hist_btn.click().run()
    assert not at.exception
    assert calls["ask"] == 1 and calls["final"] == 1
    assert any("Agent prompt cho web bán quần áo" in ta.value for ta in at.text_area)


def test_streamlit_cloud_phase1_error_is_visible_and_retryable(monkeypatch):
    from streamlit.testing.v1 import AppTest

    state = {"fail": True}

    def flaky_ask(**kwargs):
        if state["fail"]:
            raise ModelNotReadyError("Không kết nối được MCP filesystem giả lập")
        return QuestionsTurn(
            payload=QuestionsPayload(
                summary="OK",
                detected_domain="E-commerce",
                questions=[
                    ClarifyingQuestion(
                        id="q1",
                        question="Có cần thanh toán không?",
                        options=["Chưa cần", "Có"],
                    )
                ],
            ),
            message_history=["h"],
        )

    def fake_get(url, timeout=None):
        return DummyResponse(
            200,
            {"data": [{"id": "deepseek-v4.1-flash", "type": "chat"}]},
        )

    monkeypatch.setattr(agent_runtime, "ask_clarifying_questions", flaky_ask)
    monkeypatch.setattr(llm_providers.requests, "get", fake_get)
    at = AppTest.from_file(str(ROOT_DIR / "app.py"), default_timeout=40)
    at.run()

    mode_radio = next(r for r in at.radio if any("OpenCode Go" in str(o) for o in r.options))
    mode_radio.set_value("LLM đám mây (OpenCode Go)").run()
    key_input = next(t for t in at.text_input if "API key OpenCode Go" in str(t.label))
    key_input.input("oc_sk_test").run()
    raw_input = next(ta for ta in at.text_area if getattr(ta, "key", "") == "raw_input_box")
    raw_input.input("Làm web bán quần áo").run()
    analyze_btn = next(b for b in at.button if "Phân tích & Làm rõ yêu cầu" in b.label)
    analyze_btn.click().run()

    assert not at.exception
    assert any("Không kết nối được MCP filesystem giả lập" in str(e.value) for e in at.error)
    assert any(
        "Phân tích yêu cầu thất bại" in s.label and s.state == "error" for s in at.status
    )
    retry_btn = next(b for b in at.button if "Thử lại phân tích" in b.label)

    state["fail"] = False
    retry_btn.click().run()
    assert not at.exception
    assert not at.error
    assert any(
        b for b in at.button if "Tạo bản Prompt hoàn chỉnh" in b.label
    )


def test_streamlit_cloud_zero_question_auto_run_reuses_status(monkeypatch):
    from streamlit.testing.v1 import AppTest

    def fake_ask(**kwargs):
        return QuestionsTurn(
            payload=QuestionsPayload(
                summary="Đã đủ rõ.",
                detected_domain="Website bán quần áo",
                questions=[],
            ),
            message_history=["phase1-history"],
        )

    def fake_final(**kwargs):
        assert kwargs["message_history"] == ["phase1-history"]
        return FinalTurn(
            prompt=(
                "## Mục tiêu\nTự động tạo Prompt.\n\n"
                "## Nền tảng\nWeb.\n\n"
                "## Tính năng\n- Giỏ hàng.\n\n"
                "## Ràng buộc đã xác nhận\n- Không thanh toán.\n\n"
                "## Giả định có thể sửa\n- Lưu localStorage.\n\n"
                "## Tiêu chí nghiệm thu\n1. Kiểm tra giỏ hàng."
            ),
            message_history=["phase2-history"],
        )

    def fake_get(url, timeout=None):
        return DummyResponse(
            200,
            {"data": [{"id": "deepseek-v4.1-flash", "type": "chat"}]},
        )

    monkeypatch.setattr(agent_runtime, "ask_clarifying_questions", fake_ask)
    monkeypatch.setattr(agent_runtime, "generate_final_prompt", fake_final)
    monkeypatch.setattr(llm_providers.requests, "get", fake_get)
    at = AppTest.from_file(str(ROOT_DIR / "app.py"), default_timeout=40)
    at.run()

    mode_radio = next(r for r in at.radio if any("OpenCode Go" in str(o) for o in r.options))
    mode_radio.set_value("LLM đám mây (OpenCode Go)").run()
    key_input = next(t for t in at.text_input if "API key OpenCode Go" in str(t.label))
    key_input.input("oc_sk_test").run()
    sample_btn = next(b for b in at.button if "Web bán quần áo" in b.label)
    sample_btn.click().run()
    analyze_btn = next(b for b in at.button if "Phân tích & Làm rõ yêu cầu" in b.label)
    analyze_btn.click().run()

    assert not at.exception
    assert not at.error
    assert any("Tự động tạo Prompt" in ta.value for ta in at.text_area)
    assert any(
        "Đã tạo xong bản Prompt" in s.label and s.state == "complete" for s in at.status
    )
    assert not any("Tạo bản Prompt hoàn chỉnh" in b.label for b in at.button)


def test_streamlit_cloud_agent_can_render_more_than_three_questions(monkeypatch):
    from streamlit.testing.v1 import AppTest

    questions = [
        ClarifyingQuestion(
            id=f"q{i}",
            question=f"Câu hỏi làm rõ số {i}?",
            options=["Lựa chọn A", "Lựa chọn B"],
        )
        for i in range(1, 7)
    ]
    captured = {}

    def fake_ask(**kwargs):
        return QuestionsTurn(
            payload=QuestionsPayload(
                summary="Yêu cầu phức tạp cần nhiều câu hỏi.",
                detected_domain="Website thương mại điện tử",
                questions=questions,
            ),
            message_history=["phase1-history"],
        )

    def fake_final(**kwargs):
        captured["questions"] = kwargs["questions"]
        captured["answers"] = kwargs["user_answers"]
        return FinalTurn(
            prompt=(
                "## Mục tiêu\nPrompt nhiều câu hỏi.\n\n"
                "## Nền tảng\nWeb.\n\n"
                "## Tính năng\n- A.\n\n"
                "## Ràng buộc đã xác nhận\n- B.\n\n"
                "## Giả định có thể sửa\n- C.\n\n"
                "## Tiêu chí nghiệm thu\n1. D."
            ),
            message_history=["phase2-history"],
        )

    def fake_get(url, timeout=None):
        return DummyResponse(
            200,
            {"data": [{"id": "deepseek-v4.1-flash", "type": "chat"}]},
        )

    monkeypatch.setattr(agent_runtime, "ask_clarifying_questions", fake_ask)
    monkeypatch.setattr(agent_runtime, "generate_final_prompt", fake_final)
    monkeypatch.setattr(llm_providers.requests, "get", fake_get)
    at = AppTest.from_file(str(ROOT_DIR / "app.py"), default_timeout=40)
    at.run()

    mode_radio = next(r for r in at.radio if any("OpenCode Go" in str(o) for o in r.options))
    mode_radio.set_value("LLM đám mây (OpenCode Go)").run()
    key_input = next(t for t in at.text_input if "API key OpenCode Go" in str(t.label))
    key_input.input("oc_sk_test").run()
    sample_btn = next(b for b in at.button if "Web bán quần áo" in b.label)
    sample_btn.click().run()
    analyze_btn = next(b for b in at.button if "Phân tích & Làm rõ yêu cầu" in b.label)
    analyze_btn.click().run()

    assert not at.exception
    question_radios = [
        r for r in at.radio if any("Nhập yêu cầu riêng của tôi..." in str(o) for o in r.options)
    ]
    assert len(question_radios) == 6
    assert any("6 câu hỏi làm rõ" in s.label and s.state == "complete" for s in at.status)

    generate_btn = next(b for b in at.button if "Tạo bản Prompt hoàn chỉnh" in b.label)
    generate_btn.click().run()
    assert not at.exception
    assert len(captured["questions"]) == 6
    assert set(captured["answers"]) == {f"q{i}" for i in range(1, 7)}
    assert all(v == "Lựa chọn A" for v in captured["answers"].values())
    assert any("Prompt nhiều câu hỏi" in ta.value for ta in at.text_area)

