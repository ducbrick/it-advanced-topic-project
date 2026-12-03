# -*- coding: utf-8 -*-
"""Bước 1: Giữ nguyên văn câu gốc và chuẩn hóa từ viết tắt / thuật ngữ theo ngữ cảnh."""
from __future__ import annotations
import json
import re
from dataclasses import dataclass, field
from typing import Any
from .config import DATA_DIR


@dataclass
class NormalizationResult:
    raw_text: str
    normalized_text: str
    applied_rules: list[dict[str, str]] = field(default_factory=list)
    aesthetic_terms: list[str] = field(default_factory=list)


class ContextualNormalizer:
    """Chuẩn hóa từ viết tắt đời thường tiếng Việt có xét ngữ cảnh xung quanh."""

    # Các từ cảm tính không thay trực tiếp làm hỏng câu, mà đánh dấu để chuyển sang mục Giả định giao diện
    AESTHETIC_CATEGORIES = {"thẩm_mỹ", "mơ_hồ"}

    def __init__(self, abbreviations_path=None):
        path = abbreviations_path or (DATA_DIR / "abbreviations_100.json")
        self.rules: list[dict[str, Any]] = json.loads(path.read_text(encoding="utf-8"))

    def normalize(self, raw_text: str) -> NormalizationResult:
        cleaned_raw = (raw_text or "").strip()
        working = cleaned_raw
        lower_full = working.lower()
        applied: list[dict[str, str]] = []
        aesthetics: list[str] = []

        # Nhóm các quy tắc theo từ viết tắt (ưu tiên cụm nhiều từ trước, từ đơn sau)
        grouped: dict[str, list[dict[str, Any]]] = {}
        for rule in self.rules:
            term = rule["term"].strip().lower()
            grouped.setdefault(term, []).append(rule)

        sorted_terms = sorted(grouped.keys(), key=lambda t: (-len(t.split()), -len(t)))

        for term in sorted_terms:
            pattern = re.compile(rf"(?<!\w){re.escape(term)}(?!\w)", flags=re.IGNORECASE | re.UNICODE)
            if not pattern.search(working):
                continue

            candidates = grouped[term]
            chosen_rule = self._pick_contextual_rule(term, candidates, lower_full)
            if not chosen_rule:
                continue

            if chosen_rule.get("category") in self.AESTHETIC_CATEGORIES:
                aesthetics.append(term)
                applied.append({
                    "id": chosen_rule["id"],
                    "term": term,
                    "replacement": f"[Cảm tính → Giả định: {chosen_rule['replacement']}]",
                    "category": chosen_rule["category"],
                })
                continue

            replacement = chosen_rule["replacement"]
            working = pattern.sub(replacement, working)
            lower_full = working.lower()
            applied.append({
                "id": chosen_rule["id"],
                "term": term,
                "replacement": replacement,
                "category": chosen_rule.get("category", ""),
            })

        # Dọn khoảng trắng thừa
        working = re.sub(r"\s+", " ", working).strip()
        return NormalizationResult(
            raw_text=cleaned_raw,
            normalized_text=working,
            applied_rules=applied,
            aesthetic_terms=aesthetics,
        )

    def _pick_contextual_rule(
        self, term: str, candidates: list[dict[str, Any]], lower_text: str
    ) -> dict[str, Any] | None:
        # 1. Kiểm tra quy tắc có context_keywords khớp trực tiếp trước
        contextual = [r for r in candidates if r.get("context_keywords")]
        unconditional = [r for r in candidates if not r.get("context_keywords")]

        for rule in contextual:
            for kw in rule["context_keywords"]:
                if kw.lower() in lower_text:
                    return rule

        # 2. Phân giải thông minh cho các từ đa nghĩa phổ biến khi người dùng viết biến thể ngữ cảnh
        if term == "đt":
            contact_hints = ["số đt", "nhập đt", "xin đt", "lưu đt", "gọi đt", "liên hệ đt"]
            if any(h in lower_text for h in contact_hints):
                return next((r for r in candidates if r["id"] == "ABBR-002"), None)
            return next((r for r in candidates if r["id"] == "ABBR-001"), None)

        if term == "cv":
            portfolio_hints = ["portfolio", "xin việc", "tuyển dụng", "pdf", "cá nhân", "năm cuối"]
            if any(h in lower_text for h in portfolio_hints):
                return next((r for r in candidates if r["id"] == "ABBR-050"), None)
            return next((r for r in candidates if r["id"] == "ABBR-051"), None)

        if term == "tk":
            stats_hints = ["báo cáo", "dashboard", "khảo sát", "biểu đồ", "doanh thu", "tỷ lệ"]
            if any(h in lower_text for h in stats_hints):
                return next((r for r in candidates if r["id"] == "ABBR-009"), None)
            return next((r for r in candidates if r["id"] == "ABBR-008"), None)

        if term == "tt":
            pay_hints = ["online", "trực tuyến", "tiền", "momo", "ngân hàng", "đơn hàng", "giỏ hàng"]
            if any(h in lower_text for h in pay_hints):
                return next((r for r in candidates if r["id"] == "ABBR-003"), None)
            return next((r for r in candidates if r["id"] == "ABBR-004"), None)

        if unconditional:
            return unconditional[0]
        return None
