# -*- coding: utf-8 -*-
"""Bước 6: Kiểm tra hậu kiểm (Post-generation Validator) chống tự bịa tính năng và sót ràng buộc."""
from __future__ import annotations
import re
from dataclasses import dataclass, field
from typing import Any
from .config import SKIP_TOKEN
from .normalizer import NormalizationResult
from .analyzer import AnalysisResult


@dataclass
class ValidationReport:
    passed: bool
    warnings: list[str] = field(default_factory=list)
    auto_fixes_applied: list[str] = field(default_factory=list)
    validated_prompt: str = ""


class PromptValidator:
    """Đối chiếu prompt sinh ra với yêu cầu gốc, câu trả lời phủ định và các câu hỏi bỏ qua."""

    def validate_and_repair(
        self,
        prompt_text: str,
        norm: NormalizationResult,
        analysis: AnalysisResult,
        user_answers: dict[str, str],
    ) -> ValidationReport:
        warnings: list[str] = []
        fixes: list[str] = []
        working = prompt_text.strip()

        # Tách phần Tính năng để kiểm tra xem LLM có lỡ tự thêm tính năng đã bị loại trừ không
        features_block = self._extract_section(working, "## Tính năng")
        assumptions_block = self._extract_section(working, "## Giả định có thể sửa")

        # 1. Kiểm tra nếu thanh toán trực tuyến bị loại trừ hoặc bỏ qua mà lại nằm trong ## Tính năng
        payment_ans = user_answers.get("payment_flow", "")
        payment_excluded = (
            any("thanh toán" in ex.lower() for ex in analysis.explicit_exclusions)
            or "chưa tích hợp thanh toán" in " ".join(analysis.pre_answered.values()).lower()
            or "chưa cần" in payment_ans.lower()
            or payment_ans == SKIP_TOKEN
        )
        if payment_excluded and any(
            bad in features_block.lower()
            for bad in ["cổng thanh toán", "vnpay", "momo", "thanh toán trực tuyến", "thanh toán thẻ"]
        ):
            warnings.append("Phát hiện mục Tính năng chứa cổng thanh toán trái với xác nhận của người dùng.")
            cleaned_features = "\n".join(
                line for line in features_block.splitlines()
                if not any(b in line.lower() for b in ["cổng thanh toán", "vnpay", "momo", "thanh toán trực tuyến"])
            )
            working = working.replace(features_block, cleaned_features)
            fixes.append("Đã loại bỏ dòng thanh toán trực tuyến tự thêm khỏi mục Tính năng.")

        # 2. Kiểm tra nếu câu hỏi bị bỏ qua (__SKIP__) nhưng chưa có nhãn [Cần xác nhận]
        skipped_questions = [
            q for q in analysis.selected_questions
            if user_answers.get(q["qid"]) == SKIP_TOKEN or not str(user_answers.get(q["qid"], "")).strip()
        ]
        if skipped_questions and "cần xác nhận" not in assumptions_block.lower():
            note_lines = "\n".join(
                f"- [Cần xác nhận] {q.get('unconfirmed_note', q['question'])}" for q in skipped_questions
            )
            working = working.replace(
                "## Giả định có thể sửa\n",
                f"## Giả định có thể sửa\n{note_lines}\n",
            )
            fixes.append("Đã bổ sung nhãn [Cần xác nhận] cho câu hỏi người dùng bỏ qua.")

        # 3. Đảm bảo có đủ mục Tiêu chí nghiệm thu có bước kiểm tra
        acceptance_block = self._extract_section(working, "## Tiêu chí nghiệm thu")
        if not re.search(r"^\s*\d+\.", acceptance_block, flags=re.MULTILINE):
            warnings.append("Mục Tiêu chí nghiệm thu chưa đánh số từng bước kiểm thử rõ ràng.")

        return ValidationReport(
            passed=len(warnings) == 0,
            warnings=warnings,
            auto_fixes_applied=fixes,
            validated_prompt=working,
        )

    @staticmethod
    def _extract_section(markdown_text: str, heading: str) -> str:
        if heading not in markdown_text:
            return ""
        after = markdown_text.split(heading, 1)[1]
        next_sec = re.split(r"\n##\s+", after, maxsplit=1)[0]
        return next_sec.strip()
