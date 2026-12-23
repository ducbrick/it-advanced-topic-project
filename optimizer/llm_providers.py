# -*- coding: utf-8 -*-
"""Kết nối LLM đám mây OpenCode Go (API tương thích OpenAI Chat Completions)."""
from __future__ import annotations
import uuid
from typing import Any
import requests
from .config import (
    OPENCODE_GO_BASE_URL,
    OPENCODE_GO_MODELS_URL,
    OPENCODE_GO_TIMEOUT,
    OPENCODE_GO_USER_AGENT,
)


class ModelNotReadyError(RuntimeError):
    """Ngoại lệ khi mô hình AI được chọn (cục bộ hoặc đám mây) chưa sẵn sàng."""


def _extract_error_detail(response: Any) -> str:
    try:
        data = response.json()
    except Exception:
        text = getattr(response, "text", "") or ""
        return " ".join(str(text).split())[:200]
    if isinstance(data, dict):
        err = data.get("error")
        if isinstance(err, dict):
            msg = err.get("message") or err.get("type") or ""
            return str(msg)[:200]
        if isinstance(err, str):
            return err[:200]
        msg = data.get("message") or data.get("detail") or ""
        return str(msg)[:200]
    return ""


def opencode_http_error_message(
    status_code: int,
    model: str,
    detail: str = "",
    retry_after: str | None = None,
) -> str:
    suffix = f" Chi tiết: {detail}" if detail else ""
    if status_code == 401:
        msg = (
            "API key OpenCode Go không hợp lệ hoặc đã hết hạn. "
            "Hãy kiểm tra lại key tại OpenCode Console → Account → Personal API keys."
        )
    elif status_code == 402:
        msg = "Tài khoản OpenCode Go không đủ số dư hoặc đã hết hạn mức sử dụng."
    elif status_code == 403:
        msg = (
            "API key OpenCode Go không có quyền dùng model này hoặc gói Go chưa kích hoạt. "
            "Hãy kiểm tra gói đăng ký và quyền truy cập model trong OpenCode Console."
        )
    elif status_code == 404:
        msg = f"Không tìm thấy model OpenCode Go '{model}'. Hãy chọn lại model trong danh sách."
    elif status_code == 429:
        wait_hint = (
            f" Vui lòng thử lại sau {retry_after} giây."
            if retry_after
            else " Vui lòng thử lại sau ít phút."
        )
        msg = f"Đã chạm giới hạn sử dụng OpenCode Go.{wait_hint}"
    elif status_code >= 500:
        msg = (
            f"Dịch vụ OpenCode Go đang gặp sự cố tạm thời (HTTP {status_code}). "
            "Vui lòng thử lại sau ít phút."
        )
    else:
        msg = f"OpenCode Go trả về lỗi HTTP {status_code}."
    return msg + suffix


def _raise_http_error(status_code: int, response: Any, model: str) -> None:
    detail = _extract_error_detail(response)
    retry_after = ""
    headers = getattr(response, "headers", {}) or {}
    try:
        retry_after = headers.get("Retry-After") or headers.get("retry-after") or ""
    except Exception:
        retry_after = ""
    raise ModelNotReadyError(
        opencode_http_error_message(
            status_code,
            model,
            detail=detail,
            retry_after=str(retry_after) if retry_after else None,
        )
    )


def list_opencode_go_models(timeout: float = 8.0) -> list[str]:
    """Lấy danh sách model chat khả dụng từ danh mục công khai của OpenCode Go."""
    resp = requests.get(OPENCODE_GO_MODELS_URL, timeout=timeout)
    resp.raise_for_status()
    payload = resp.json()
    items = payload.get("data", []) if isinstance(payload, dict) else payload
    models: list[str] = []
    for item in items or []:
        if not isinstance(item, dict) or item.get("type") != "chat":
            continue
        model_id = str(item.get("id") or "").strip()
        if model_id and model_id not in models:
            models.append(model_id)
    return models


def chat_opencode_go(
    model: str,
    api_key: str,
    messages: list[dict[str, str]],
    session_id: str = "",
    timeout: float = OPENCODE_GO_TIMEOUT,
) -> str:
    """Gọi một lượt Chat Completions tới OpenCode Go và trả về nội dung văn bản."""
    key = (api_key or "").strip()
    chosen_model = (model or "").strip()
    if not key:
        raise ModelNotReadyError(
            "Chưa nhập API key OpenCode Go. Hãy mở mục 'Cài đặt mô hình AI (Nâng cao)' ở thanh bên và dán key vào."
        )
    if not chosen_model:
        raise ModelNotReadyError("Chưa chọn model OpenCode Go.")

    headers = {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "User-Agent": OPENCODE_GO_USER_AGENT,
        "x-opencode-session": (session_id or "").strip() or uuid.uuid4().hex,
    }
    payload = {
        "model": chosen_model,
        "stream": False,
        "temperature": 0.1,
        "max_tokens": 220,
        "messages": messages,
    }

    try:
        resp = requests.post(
            f"{OPENCODE_GO_BASE_URL}/chat/completions",
            json=payload,
            headers=headers,
            timeout=timeout,
        )
    except requests.Timeout as exc:
        raise ModelNotReadyError(
            f"OpenCode Go không phản hồi trong {int(timeout)} giây. Vui lòng thử lại."
        ) from exc
    except requests.RequestException as exc:
        raise ModelNotReadyError(
            f"Không kết nối được tới OpenCode Go ({OPENCODE_GO_BASE_URL}). "
            "Hãy kiểm tra kết nối mạng rồi thử lại."
        ) from exc

    if resp.status_code >= 400:
        _raise_http_error(resp.status_code, resp, chosen_model)

    try:
        data = resp.json()
    except ValueError as exc:
        raise ModelNotReadyError("OpenCode Go trả về dữ liệu không phải JSON hợp lệ.") from exc

    choices = data.get("choices") if isinstance(data, dict) else None
    content = ""
    if choices:
        message = choices[0].get("message") or {}
        raw_content = message.get("content", "")
        if isinstance(raw_content, list):
            parts = []
            for item in raw_content:
                if isinstance(item, dict):
                    parts.append(str(item.get("text") or ""))
                elif isinstance(item, str):
                    parts.append(item)
            content = "".join(parts)
        else:
            content = str(raw_content or "")
    content = content.strip()
    if not content:
        raise ModelNotReadyError("OpenCode Go trả về nội dung rỗng. Vui lòng thử lại.")
    return content
