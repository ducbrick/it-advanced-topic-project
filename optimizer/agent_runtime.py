# -*- coding: utf-8 -*-
"""Agent Prompt Engineer dùng PydanticAI + Filesystem MCP Server (OpenCode Go).

App KHÔNG khởi chạy MCP server. MCP server là dịch vụ chạy sẵn (xem docker-compose.yml),
app chỉ kết nối tới URL trong biến môi trường MCP_FILESYSTEM_URL.
"""
from __future__ import annotations
import asyncio
import os
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import Any
from urllib.parse import urlparse

os.environ.setdefault("PYDANTIC_AI_NO_BANNER", "1")
os.environ.setdefault("PYDANTIC_AI_NO_VERSION_CHECK", "1")

from openai import AsyncOpenAI
from pydantic import BaseModel, Field
from pydantic_ai import Agent, UsageLimits
from pydantic_ai.mcp import MCPToolset
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai_compatible import OpenAICompatibleProvider

from .config import (
    AGENT_MAX_REQUESTS,
    AGENT_PHASE1_MAX_TOKENS,
    AGENT_PHASE2_MAX_TOKENS,
    MCP_FILESYSTEM_URL,
    OPENCODE_GO_BASE_URL,
    OPENCODE_GO_DEFAULT_MODEL,
    OPENCODE_GO_TIMEOUT,
    OPENCODE_GO_USER_AGENT,
    SKIP_TOKEN,
)
from .llm_providers import ModelNotReadyError, opencode_http_error_message


class ClarifyingQuestion(BaseModel):
    id: str = Field(min_length=1)
    question: str = Field(min_length=1)
    options: list[str]


class QuestionsPayload(BaseModel):
    summary: str = ""
    detected_domain: str = ""
    questions: list[ClarifyingQuestion] = Field(default_factory=list)
    blocked: bool = False
    block_type: str = ""
    block_message: str = ""


@dataclass
class QuestionsTurn:
    payload: QuestionsPayload
    message_history: list[Any] = field(default_factory=list)


@dataclass
class FinalTurn:
    prompt: str
    message_history: list[Any] = field(default_factory=list)


SHARED_INSTRUCTIONS = """Bạn là Prompt Engineer Agent của PromptCraft VN: một trợ lý chuyển mô tả phần mềm tiếng Việt đời thường thành bản đặc tả Prompt rõ ràng cho AI lập trình hoặc lập trình viên.

## Kho tri thức
- Bạn có các công cụ đọc thư mục knowledge base (chỉ đọc, không ghi).
- Hãy chủ động dùng công cụ để xem cấu trúc thư mục và đọc các tệp liên quan: `README.md`, `clarification-policy.md`, tệp trong `products/`, `defaults.md`, `exceptions.md`, `examples.md`.
- Không cần đọc hết mọi tệp; hãy chọn tệp phù hợp với yêu cầu hiện tại.

## Hiểu tiếng Việt đời thường & từ viết tắt theo ngữ cảnh
Người dùng thường gõ tắt, không dấu hoặc dùng từ địa phương. Hãy suy luận theo ngữ cảnh thay vì hiểu máy móc:
- "đt": trong "chạy trên đt", "giao diện đt" = điện thoại; trong "nhập đt", "số đt", "liên hệ" = số điện thoại.
- "cv": trong "quản lý cv", "làm việc với cv" = công việc; trong "làm cv xin việc", "portfolio", "hồ sơ" = CV/hồ sơ năng lực.
- "tk": trong "tk ngân hàng", "tài khoản" = tài khoản; trong "tk doanh thu", "báo cáo tk" = thống kê.
- "tt": trong "tt online", "thanh toán" = thanh toán; trong "tt tài khoản" = thông tin.
- Các từ viết tắt phổ biến: ko/k/khg = không; gh = giỏ hàng; sp = sản phẩm; đh = đơn hàng; nv = nhân viên; kh = khách hàng; f5 = tải lại trang; cod = thanh toán khi nhận hàng; đk = đặt/đăng ký; ldp = landing page.
- Luôn trả lời bằng tiếng Việt tự nhiên, rõ ràng, tránh thuật ngữ kỹ thuật quá sâu nếu người dùng không chuyên.

## Phạm vi & an toàn
- Bản đầu tiên là MVP chạy cục bộ đơn giản; không tự ý thêm tính năng chưa yêu cầu hay dịch vụ trả phí bắt buộc.
- Tôn trọng tuyệt đối các điều người dùng đã phủ định hoặc loại trừ (ví dụ "chưa cần thanh toán", "không làm trang admin").
- Nếu yêu cầu thuộc trường hợp cần chặn trong `exceptions.md` (chào hỏi/gõ thử, phi phần mềm, độc hại, cờ bạc...), hãy xử lý theo hướng dẫn ở đó thay vì tạo đặc tả phần mềm.
"""

PHASE1_INSTRUCTIONS = (
    SHARED_INSTRUCTIONS
    + """
## Nhiệm vụ hiện tại: Phân tích yêu cầu và hỏi làm rõ (Bước 1)
1. Đọc kho tri thức để nhận diện loại sản phẩm gần nhất và các quy tắc/chính sách liên quan.
2. Tự quyết định số câu hỏi làm rõ phù hợp với độ phức tạp của yêu cầu. Không có giới hạn cố định: có thể 0 câu nếu đã đủ rõ; yêu cầu đơn giản có thể chỉ cần 1–3 câu; yêu cầu phức tạp hoặc còn thiếu nhiều quyết định phạm vi quan trọng có thể hỏi nhiều hơn (ví dụ 4–8 câu). Không hỏi cho đủ số lượng và không hỏi câu vụn vặt.
3. Chỉ hỏi các quyết định làm thay đổi phạm vi chức năng hoặc tiêu chí nghiệm thu. Không hỏi lại điều người dùng đã nêu rõ hoặc đã phủ định. Nếu yêu cầu đã đủ rõ, trả về `questions` rỗng.
4. Mỗi câu hỏi có `id` ngắn duy nhất (snake_case), `question` tiếng Việt, `options` gồm 2-4 lựa chọn ngắn gọn, dễ hiểu, không trùng nhau. Dùng thêm bộ câu hỏi gợi ý theo chủ đề trong `clarification-policy.md` khi cần hỏi thêm ngoài các gợi ý trong tệp sản phẩm.
5. Trường `summary`: tóm tắt ngắn gọn bạn đã nhận diện gì; `detected_domain`: tên loại sản phẩm/lĩnh vực nhận diện.
6. Nếu yêu cầu cần chặn theo `exceptions.md`: đặt `blocked=true`, `block_type` là `unsafe_or_prohibited` (với yêu cầu độc hại/cờ bạc) hoặc `info` (chào hỏi/phi phần mềm), `block_message` là thông điệp phù hợp bằng tiếng Việt, `questions` rỗng.
7. Không viết bản Prompt cuối ở bước này.
"""
)

PHASE2_INSTRUCTIONS = (
    SHARED_INSTRUCTIONS
    + """
## Nhiệm vụ hiện tại: Viết bản Prompt cuối (Bước 2)
Bạn đang tiếp tục cuộc trò chuyện trước đó. Người dùng vừa trả lời các câu hỏi làm rõ.
1. Đối chiếu câu trả lời với yêu cầu gốc; đọc lại kho tri thức nếu cần để lấy quy tắc, mặc định và tiêu chí nghiệm thu phù hợp.
2. Trả về `markdown` là bản đặc tả Prompt hoàn chỉnh bằng tiếng Việt với đúng 6 mục Markdown theo thứ tự:
   - `## Mục tiêu`
   - `## Nền tảng`
   - `## Tính năng`
   - `## Ràng buộc đã xác nhận`
   - `## Giả định có thể sửa`
   - `## Tiêu chí nghiệm thu`
3. Trong `## Mục tiêu`: 1-2 câu nêu mục tiêu bản đầu (MVP) sát đúng yêu cầu.
4. Trong `## Nền tảng`: nêu nền tảng/thiết bị và chuẩn hiển thị phù hợp (ví dụ khung di động 360px nếu chạy trên điện thoại).
5. Trong `## Tính năng`: liệt kê gạch đầu dòng các tính năng cốt lõi đã xác nhận, không thêm tính năng bị loại trừ/chưa yêu cầu.
6. Trong `## Ràng buộc đã xác nhận`: nêu rõ các ràng buộc và điều phủ định (ví dụ không thanh toán trực tuyến, không trang quản trị).
7. Trong `## Giả định có thể sửa`: ghi các mặc định hợp lý (có lý do ngắn gọn) và bất kỳ câu hỏi nào người dùng bỏ qua phải bắt đầu bằng `[Cần xác nhận]`.
8. Trong `## Tiêu chí nghiệm thu`: đánh số 1., 2., 3... các bước kiểm tra quan sát được, cụ thể theo loại sản phẩm (thao tác + kết quả mong đợi), kết thúc bằng bước bàn giao/chạy local và kiểm tra lại.
9. Chỉ trả về trực tiếp nội dung bản Prompt Markdown (bắt đầu bằng `## Mục tiêu`); không bọc JSON, không thêm lời giải thích ngoài lề.
"""
)


def _build_model(
    cloud_model: str,
    cloud_api_key: str,
    session_id: str,
) -> OpenAIChatModel:
    key = (cloud_api_key or "").strip()
    if not key:
        raise ModelNotReadyError(
            "Chưa nhập API key OpenCode Go. Hãy mở mục 'Cài đặt mô hình AI (Nâng cao)' ở thanh bên và dán key vào."
        )
    chosen_model = (cloud_model or OPENCODE_GO_DEFAULT_MODEL).strip()
    if not chosen_model:
        raise ModelNotReadyError("Chưa chọn model OpenCode Go.")
    session = (session_id or "").strip()
    if not session:
        import uuid

        session = uuid.uuid4().hex

    client = AsyncOpenAI(
        api_key=key,
        base_url=OPENCODE_GO_BASE_URL,
        default_headers={
            "User-Agent": OPENCODE_GO_USER_AGENT,
            "x-opencode-session": session,
        },
        timeout=OPENCODE_GO_TIMEOUT,
    )
    provider = OpenAICompatibleProvider("opencode-go", openai_client=client)
    return OpenAIChatModel(chosen_model, provider=provider)


def _build_mcp_toolset() -> MCPToolset:
    return MCPToolset(
        MCP_FILESYSTEM_URL,
        init_timeout=10,
        read_timeout=60,
    )


def _model_name(cloud_model: str) -> str:
    return (cloud_model or OPENCODE_GO_DEFAULT_MODEL).strip() or OPENCODE_GO_DEFAULT_MODEL


async def _run_question_agent_async(
    raw_text: str,
    cloud_model: str,
    cloud_api_key: str,
    session_id: str,
) -> QuestionsTurn:
    agent = Agent(
        _build_model(cloud_model, cloud_api_key, session_id),
        output_type=QuestionsPayload,
        instructions=PHASE1_INSTRUCTIONS,
        toolsets=[_build_mcp_toolset()],
        retries=2,
        model_settings={"temperature": 0.2, "max_tokens": AGENT_PHASE1_MAX_TOKENS},
    )
    async with agent:
        result = await agent.run(
            raw_text,
            usage_limits=UsageLimits(request_limit=AGENT_MAX_REQUESTS),
        )
    return QuestionsTurn(payload=result.output, message_history=list(result.all_messages()))


async def _run_final_agent_async(
    raw_text: str,
    questions: list[dict[str, Any]],
    user_answers: dict[str, str],
    message_history: list[Any],
    cloud_model: str,
    cloud_api_key: str,
    session_id: str,
) -> FinalTurn:
    answer_message = format_answers_for_agent(raw_text, questions, user_answers)
    agent = Agent(
        _build_model(cloud_model, cloud_api_key, session_id),
        output_type=str,
        instructions=PHASE2_INSTRUCTIONS,
        toolsets=[_build_mcp_toolset()],
        retries=2,
        model_settings={"temperature": 0.3, "max_tokens": AGENT_PHASE2_MAX_TOKENS},
    )
    async with agent:
        result = await agent.run(
            answer_message,
            message_history=list(message_history) if message_history else None,
            usage_limits=UsageLimits(request_limit=AGENT_MAX_REQUESTS),
        )
    final_markdown = (result.output or "").strip()
    if not final_markdown:
        raise ModelNotReadyError("Agent OpenCode Go trả về bản Prompt rỗng. Vui lòng thử lại.")
    return FinalTurn(prompt=final_markdown, message_history=list(result.all_messages()))


def format_answers_for_agent(
    raw_text: str,
    questions: list[dict[str, Any]],
    user_answers: dict[str, str],
) -> str:
    lines = [
        f"Yêu cầu gốc của người dùng: {raw_text.strip()}",
        "",
        "Người dùng đã trả lời các câu hỏi làm rõ như sau:",
    ]
    if not questions:
        lines.append("- (Không có câu hỏi làm rõ)")
    for q in questions:
        qid = str(q.get("qid") or q.get("id") or "").strip()
        question_text = str(q.get("question") or "").strip()
        answer = user_answers.get(qid, SKIP_TOKEN)
        if answer == SKIP_TOKEN or not str(answer).strip():
            answer_text = (
                "Người dùng BỎ QUA / CHƯA QUYẾT ĐỊNH. "
                "Hãy ghi điểm này vào mục Giả định có thể sửa với nhãn [Cần xác nhận], "
                "và không đưa nó thành tính năng bắt buộc."
            )
        else:
            answer_text = str(answer).strip()
        lines.append(f"- Câu hỏi ({qid}): {question_text}")
        lines.append(f"  Trả lời: {answer_text}")
    lines += [
        "",
        "Hãy đọc lại kho tri thức nếu cần, tôn trọng mọi ràng buộc/điều phủ định đã nêu, "
        "và trả về bản Prompt cuối cùng đầy đủ 6 mục theo đúng hướng dẫn.",
    ]
    return "\n".join(lines)


_NOISE_EXCEPTION_SNIPPETS = (
    "no running event loop",
    "unhandled errors in a taskgroup",
    "unhandled error in a taskgroup",
    "cancelled via cancel scope",
    "cancelled by cancel scope",
)


def _is_noise_exception_text(text: str) -> bool:
    lowered = text.strip().lower()
    if not lowered:
        return True
    return any(snippet in lowered for snippet in _NOISE_EXCEPTION_SNIPPETS)


def _clean_exception_text(text: str) -> str:
    segments = [seg.strip() for seg in text.split("|")]
    kept = [seg for seg in segments if seg and not _is_noise_exception_text(seg)]
    return " | ".join(kept)


def _exception_text(exc: BaseException) -> str:
    parts: list[str] = []
    seen: set[int] = set()

    def walk(e: BaseException | None, depth: int = 0) -> None:
        if e is None or depth > 6 or id(e) in seen:
            return
        seen.add(id(e))
        text = str(e).strip()
        if text and not _is_noise_exception_text(text) and text not in parts:
            parts.append(text)
        if isinstance(e, BaseExceptionGroup):  # Python 3.11+
            for sub in e.exceptions:
                walk(sub, depth + 1)
        walk(e.__cause__, depth + 1)
        walk(e.__context__, depth + 1)

    walk(exc)
    return _clean_exception_text(" | ".join(parts))


def _to_model_error(exc: BaseException, cloud_model: str) -> ModelNotReadyError:
    if isinstance(exc, ModelNotReadyError):
        return exc
    model_name = _model_name(cloud_model)

    status = getattr(exc, "status_code", None)
    if not isinstance(status, int):
        # Some exception groups wrap an HTTP error deeper inside.
        def find_status(e: BaseException | None, depth: int = 0) -> BaseException | None:
            if e is None or depth > 6:
                return None
            if isinstance(getattr(e, "status_code", None), int):
                return e
            if isinstance(e, BaseExceptionGroup):
                for sub in e.exceptions:
                    found = find_status(sub, depth + 1)
                    if found is not None:
                        return found
            return find_status(e.__cause__, depth + 1) or find_status(e.__context__, depth + 1)

        nested = find_status(exc)
        if nested is not None:
            exc = nested
            status = getattr(exc, "status_code", None)

    if isinstance(status, int):
        headers = getattr(exc, "headers", None) or {}
        retry_after = None
        if isinstance(headers, dict):
            retry_after = headers.get("retry-after") or headers.get("Retry-After")
        body = getattr(exc, "body", None)
        detail = _exception_text(exc) if body is None else f"{body} | {_exception_text(exc)}"
        return ModelNotReadyError(
            opencode_http_error_message(
                status,
                model_name,
                detail=detail[:200],
                retry_after=str(retry_after) if retry_after else None,
            )
        )

    combined = _exception_text(exc) or type(exc).__name__
    lower = combined.lower()
    mcp_host = urlparse(MCP_FILESYSTEM_URL).netloc or MCP_FILESYSTEM_URL
    mcp_markers = [
        "client failed to connect",
        "connect call failed",
        "mcp",
        "server disconnected",
        mcp_host,
    ]
    if any(marker in lower for marker in mcp_markers):
        return ModelNotReadyError(
            f"Không kết nối được MCP filesystem tại {MCP_FILESYSTEM_URL}. "
            "Hãy chạy `docker compose up -d` để bật dịch vụ MCP rồi thử lại. "
            f"Chi tiết: {combined[:300]}"
        )
    api_connection_markers = ["connection error", "connecterror", "apiconnectionerror", "apitimeouterror"]
    if any(marker in lower for marker in api_connection_markers) or type(exc).__name__ in {
        "APIConnectionError",
        "APITimeoutError",
    }:
        return ModelNotReadyError(
            f"Không kết nối được tới OpenCode Go ({OPENCODE_GO_BASE_URL}). "
            f"Hãy kiểm tra kết nối mạng rồi thử lại. Chi tiết: {combined[:300]}"
        )

    token_limit_markers = (
        "token limit",
        "incomplete arguments",
        "incomplete json",
        "while generating a tool call",
        "generating a tool call",
        "finish_reason='length'",
        'finish_reason="length"',
        "finish reason: length",
    )
    if any(marker in lower for marker in token_limit_markers):
        return ModelNotReadyError(
            "Agent OpenCode Go viết bản Prompt vượt giới hạn token của lượt gọi và bị cắt giữa chừng. "
            "Vui lòng bấm thử lại; nếu vẫn lặp lại, hãy tăng biến môi trường AGENT_PHASE2_MAX_TOKENS."
        )
    if "outputretriesexceeded" in lower or "exceeded maximum output retries" in lower:
        return ModelNotReadyError(
            "Agent OpenCode Go không trả về đúng cấu trúc dữ liệu sau vài lần thử. "
            "Vui lòng bấm thử lại."
        )
    if "usagelimitexceeded" in lower or "request_limit" in lower or "usage limit" in lower:
        return ModelNotReadyError(
            "Agent đã vượt quá số bước tra cứu tối đa cho một lượt. Vui lòng thử lại."
        )
    return ModelNotReadyError(f"Agent OpenCode Go gặp lỗi: {combined[:400]}")


def _run_coroutine(coro_factory):
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(coro_factory())
    with ThreadPoolExecutor(max_workers=1) as pool:
        return pool.submit(lambda: asyncio.run(coro_factory())).result()


def ask_clarifying_questions(
    raw_text: str,
    cloud_model: str = OPENCODE_GO_DEFAULT_MODEL,
    cloud_api_key: str = "",
    session_id: str = "",
) -> QuestionsTurn:
    """Chạy Phase 1: agent đọc KB và trả về câu hỏi làm rõ có cấu trúc."""
    try:
        return _run_coroutine(
            lambda: _run_question_agent_async(raw_text, cloud_model, cloud_api_key, session_id)
        )
    except Exception as exc:
        raise _to_model_error(exc, cloud_model) from exc


def generate_final_prompt(
    raw_text: str,
    questions: list[dict[str, Any]],
    user_answers: dict[str, str],
    message_history: list[Any] | None = None,
    cloud_model: str = OPENCODE_GO_DEFAULT_MODEL,
    cloud_api_key: str = "",
    session_id: str = "",
) -> FinalTurn:
    """Chạy Phase 2 trên cùng lịch sử hội thoại, trả về bản Prompt cuối."""
    try:
        return _run_coroutine(
            lambda: _run_final_agent_async(
                raw_text,
                questions,
                user_answers,
                list(message_history or []),
                cloud_model,
                cloud_api_key,
                session_id,
            )
        )
    except Exception as exc:
        raise _to_model_error(exc, cloud_model) from exc
