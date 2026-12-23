# -*- coding: utf-8 -*-
"""Kiểm thử đơn vị cho agent runtime (không gọi mạng, không cần Docker/MCP)."""
from __future__ import annotations
import sys
from pathlib import Path
import pytest

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from optimizer import ModelNotReadyError
from optimizer import agent_runtime
from optimizer.config import (
    AGENT_PHASE1_MAX_TOKENS,
    AGENT_PHASE2_MAX_TOKENS,
    MCP_FILESYSTEM_URL,
    OPENCODE_GO_USER_AGENT,
)


def test_ask_clarifying_questions_requires_api_key_without_network():
    with pytest.raises(ModelNotReadyError) as exc_info:
        agent_runtime.ask_clarifying_questions(
            "Làm web bán quần áo",
            cloud_model="deepseek-v4.1-flash",
            cloud_api_key="",
            session_id="sess-1",
        )
    assert "API key OpenCode Go" in str(exc_info.value)


def test_format_answers_for_agent_includes_skip_and_answers():
    text = agent_runtime.format_answers_for_agent(
        "Làm web bán quần áo",
        [
            {"qid": "payment_flow", "question": "Có cần thanh toán không?"},
            {"qid": "admin_catalog", "question": "Có cần trang quản trị không?"},
        ],
        {"payment_flow": "Chưa cần", "admin_catalog": "__SKIP__"},
    )
    assert "payment_flow" in text
    assert "Chưa cần" in text
    assert "admin_catalog" in text
    assert "[Cần xác nhận]" in text
    assert "BỎ QUA" in text


def test_build_model_sets_opencode_headers_and_base_url():
    model = agent_runtime._build_model("deepseek-v4.1-flash", "oc_sk_test", "sess-abc")
    headers = model.provider.client.default_headers
    assert headers["User-Agent"] == OPENCODE_GO_USER_AGENT
    assert headers["x-opencode-session"] == "sess-abc"
    assert str(model.provider.client.base_url).rstrip("/").endswith(
        "opencode.ai/inference/go/openai/v1"
    )


def test_to_model_error_maps_http_status_and_mcp_connection():
    class FakeHttpError(Exception):
        status_code = 401
        headers = {}
        body = {"error": {"message": "unauthorized"}}

    http_err = agent_runtime._to_model_error(FakeHttpError("unauthorized"), "deepseek-v4.1-flash")
    assert isinstance(http_err, ModelNotReadyError)
    assert "API key OpenCode Go" in str(http_err)

    class FakeConnectionError(Exception):
        pass

    mcp_err = agent_runtime._to_model_error(
        FakeConnectionError("Client failed to connect: All connection attempts failed"),
        "deepseek-v4.1-flash",
    )
    assert "MCP filesystem" in str(mcp_err)
    assert MCP_FILESYSTEM_URL in str(mcp_err)
    assert "docker compose up -d" in str(mcp_err)

    class FakeApiConnectionError(Exception):
        pass

    api_err = agent_runtime._to_model_error(
        FakeApiConnectionError("Connection error."), "deepseek-v4.1-flash"
    )
    assert "OpenCode Go" in str(api_err)
    assert "MCP filesystem" not in str(api_err)


def test_token_limit_and_noise_errors_are_mapped_cleanly():
    nested = ExceptionGroup(
        "unhandled errors in a TaskGroup",
        [
            RuntimeError(
                "Model token limit (3000) exceeded while generating a tool call, "
                "resulting in incomplete arguments."
            ),
            RuntimeError("no running event loop"),
        ],
    )
    text = agent_runtime._exception_text(nested)
    assert "token limit" in text.lower()
    assert "no running event loop" not in text.lower()

    err = agent_runtime._to_model_error(nested, "deepseek-v4.1-flash")
    msg = str(err)
    assert "giới hạn token" in msg.lower()
    assert "no running event loop" not in msg.lower()


def test_phase2_agent_uses_plain_text_output_and_configured_token_limits(monkeypatch):
    captured = {}

    class FakeResult:
        output = "## Mục tiêu\nNội dung Prompt thử nghiệm."
        def all_messages(self):
            return ["phase2-history"]

    class FakeAgent:
        def __init__(self, model, **kwargs):
            captured["model"] = model
            captured["agent_kwargs"] = kwargs

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def run(self, prompt, **kwargs):
            captured["run_prompt"] = prompt
            captured["run_kwargs"] = kwargs
            return FakeResult()

    monkeypatch.setattr(agent_runtime, "Agent", FakeAgent)
    monkeypatch.setattr(agent_runtime, "_build_model", lambda *a, **k: object())
    monkeypatch.setattr(agent_runtime, "_build_mcp_toolset", lambda: object())

    turn = agent_runtime.generate_final_prompt(
        raw_text="Làm web bán quần áo",
        questions=[{"qid": "payment_flow", "question": "Có cần thanh toán không?"}],
        user_answers={"payment_flow": "Chưa cần"},
        message_history=["phase1-history"],
        cloud_model="deepseek-v4.1-flash",
        cloud_api_key="oc_sk_test",
        session_id="sess-1",
    )

    assert turn.prompt.startswith("## Mục tiêu")
    assert captured["agent_kwargs"]["output_type"] is str
    assert captured["agent_kwargs"]["model_settings"]["max_tokens"] == AGENT_PHASE2_MAX_TOKENS
    assert AGENT_PHASE2_MAX_TOKENS >= 8000
    assert captured["run_kwargs"]["message_history"] == ["phase1-history"]
    assert "Chưa cần" in captured["run_prompt"]


def test_phase1_instructions_let_agent_decide_question_count():
    instructions = agent_runtime.PHASE1_INSTRUCTIONS.lower()
    assert "tối đa 3 câu" not in instructions
    assert "tự quyết định số câu hỏi" in instructions
    assert "không có giới hạn cố định" in instructions


def test_phase1_agent_uses_configured_token_limit(monkeypatch):
    captured = {}

    class FakeResult:
        output = agent_runtime.QuestionsPayload(
            summary="OK",
            detected_domain="E-commerce",
            questions=[
                agent_runtime.ClarifyingQuestion(
                    id="q1", question="Có cần thanh toán không?", options=["Chưa", "Có"]
                )
            ],
        )
        def all_messages(self):
            return ["phase1-history"]

    class FakeAgent:
        def __init__(self, model, **kwargs):
            captured["agent_kwargs"] = kwargs

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def run(self, prompt, **kwargs):
            return FakeResult()

    monkeypatch.setattr(agent_runtime, "Agent", FakeAgent)
    monkeypatch.setattr(agent_runtime, "_build_model", lambda *a, **k: object())
    monkeypatch.setattr(agent_runtime, "_build_mcp_toolset", lambda: object())

    turn = agent_runtime.ask_clarifying_questions(
        "Làm web bán quần áo",
        cloud_model="deepseek-v4.1-flash",
        cloud_api_key="oc_sk_test",
        session_id="sess-1",
    )
    assert turn.payload.questions[0].id == "q1"
    assert captured["agent_kwargs"]["output_type"] is agent_runtime.QuestionsPayload
    assert captured["agent_kwargs"]["model_settings"]["max_tokens"] == AGENT_PHASE1_MAX_TOKENS
    assert AGENT_PHASE1_MAX_TOKENS >= 4000
