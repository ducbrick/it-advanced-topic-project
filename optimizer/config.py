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
