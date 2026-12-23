# -*- coding: utf-8 -*-
"""Cấu hình trung tâm cho Vietnamese AI Coding Prompt Optimizer (Nhóm 4)."""
from __future__ import annotations
import os
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
EVAL_DIR = ROOT_DIR / "evaluation"

MAX_CLARIFICATION_QUESTIONS = 3
SKIP_TOKEN = "__SKIP__"

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
DEFAULT_OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:1.5b")

OPENCODE_GO_BASE_URL = os.getenv(
    "OPENCODE_GO_BASE_URL", "https://opencode.ai/inference/go/openai/v1"
).rstrip("/")
OPENCODE_GO_MODELS_URL = os.getenv(
    "OPENCODE_GO_MODELS_URL", "https://opencode.ai/inference/go/v1/models"
)
OPENCODE_GO_DEFAULT_MODEL = os.getenv("OPENCODE_GO_MODEL", "deepseek-v4.1-flash")
OPENCODE_GO_USER_AGENT = "PromptCraftVN/1.0"
OPENCODE_GO_TIMEOUT = 45

KNOWLEDGE_DIR = ROOT_DIR / "knowledge"
MCP_FILESYSTEM_URL = os.getenv("MCP_FILESYSTEM_URL", "http://127.0.0.1:3001/mcp")
AGENT_MAX_REQUESTS = 12
AGENT_PHASE1_MAX_TOKENS = int(os.getenv("AGENT_PHASE1_MAX_TOKENS", "4000"))
AGENT_PHASE2_MAX_TOKENS = int(os.getenv("AGENT_PHASE2_MAX_TOKENS", "12000"))
