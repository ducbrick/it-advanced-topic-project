# -*- coding: utf-8 -*-
"""Điều phối trọn vẹn luồng 6 bước tối ưu hóa Prompt tiếng Việt (Slide 5) & Baseline so sánh."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any
from .config import OPENCODE_GO_DEFAULT_MODEL, DEFAULT_OLLAMA_MODEL
from .normalizer import ContextualNormalizer, NormalizationResult
from .analyzer import RequestAnalyzer, AnalysisResult
from .retriever import KnowledgeRetriever, RetrievedContext
from .agent import PromptSynthesisAgent
from .validator import PromptValidator, ValidationReport


@dataclass
class OptimizationPackage:
    normalization: NormalizationResult
    analysis: AnalysisResult
    retrieved: RetrievedContext
    user_answers: dict[str, str]
    final_prompt: str
    engine_used: str
    validation: ValidationReport


class PromptOptimizerPipeline:
    """Pipeline 6 bước từ mô tả tiếng Việt đời thường sang đặc tả lập trình có tiêu chí nghiệm thu."""

    def __init__(self):
        self.normalizer = ContextualNormalizer()
        self.analyzer = RequestAnalyzer()
        self.retriever = KnowledgeRetriever()
        self.agent = PromptSynthesisAgent()
        self.validator = PromptValidator()

    def step1_to_3_analyze(self, raw_request: str) -> tuple[NormalizationResult, AnalysisResult]:
        """Thực hiện Bước 1 (Chuẩn hóa ngữ cảnh), Bước 2 (Phân loại & tìm điểm thiếu), Bước 3 (Chọn <=3 câu hỏi)."""
        norm = self.normalizer.normalize(raw_request)
        analysis = self.analyzer.analyze(norm)
        return norm, analysis

    def step4_to_6_generate(
        self,
        norm: NormalizationResult,
        analysis: AnalysisResult,
        user_answers: dict[str, str] | None = None,
        mode: str = "no_llm",
        ollama_model: str = DEFAULT_OLLAMA_MODEL,
        cloud_model: str = OPENCODE_GO_DEFAULT_MODEL,
        cloud_api_key: str = "",
        session_id: str = "",
    ) -> OptimizationPackage:
        """Thực hiện Bước 4 (Tra quy tắc & mẫu), Bước 5 (Agent tổng hợp), Bước 6 (Hậu kiểm đối chiếu)."""
        answers = dict(user_answers or {})
        retrieved = self.retriever.retrieve(norm, analysis, answers)
        draft_prompt, engine_used = self.agent.synthesize(
            norm=norm,
            analysis=analysis,
            retrieved=retrieved,
            user_answers=answers,
            mode=mode,
            ollama_model=ollama_model,
            cloud_model=cloud_model,
            cloud_api_key=cloud_api_key,
            session_id=session_id,
        )
        validation = self.validator.validate_and_repair(
            prompt_text=draft_prompt,
            norm=norm,
            analysis=analysis,
            user_answers=answers,
        )
        return OptimizationPackage(
            normalization=norm,
            analysis=analysis,
            retrieved=retrieved,
            user_answers=answers,
            final_prompt=validation.validated_prompt,
            engine_used=engine_used,
            validation=validation,
        )

    @staticmethod
    def build_static_template_baseline(raw_request: str, user_answers: dict[str, str] | None = None) -> str:
        """
        Phương án đối chứng (Câu hỏi phản biện số 2):
        Chỉ điền nguyên văn yêu cầu gốc + các câu trả lời vào 1 biểu mẫu tĩnh chung duy nhất,
        không có chuẩn hóa từ viết tắt theo ngữ cảnh, không có tra cứu quy tắc theo miền và không có mặc định giải thích.
        """
        answers = user_answers or {}
        ans_lines = [
            f"- {k}: {v}" for k, v in answers.items() if v and v != "__SKIP__" and str(v).strip()
        ]
        joined_ans = "\n".join(ans_lines) if ans_lines else "- (Không có thông tin bổ sung)"
        return (
            f"## Yêu cầu chung\nHãy lập trình ứng dụng theo mô tả sau: {raw_request.strip()}\n\n"
            f"## Thông tin trả lời thêm\n{joined_ans}\n\n"
            "## Yêu cầu kỹ thuật chung\n"
            "- Giao diện đẹp, dễ nhìn, chạy ổn định.\n"
            "- Có đầy đủ các chức năng thường gặp của loại ứng dụng này.\n"
            "- Kiểm tra kỹ các nút bấm trước khi bàn giao."
        )
