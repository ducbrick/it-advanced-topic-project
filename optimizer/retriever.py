# -*- coding: utf-8 -*-
"""Bước 4: Truy xuất quy tắc nghiệp vụ, mặc định có giải thích và prompt mẫu từ kho dữ liệu độc lập."""
from __future__ import annotations
import json
from dataclasses import dataclass
from typing import Any
from .config import DATA_DIR, SKIP_TOKEN
from .normalizer import NormalizationResult
from .analyzer import AnalysisResult


@dataclass
class RetrievedContext:
    core_rules: list[dict[str, str]]
    explainable_defaults: list[dict[str, str]]
    matched_templates: list[dict[str, Any]]


class KnowledgeRetriever:
    """Truy xuất tri thức từ thư mục data/ (tách biệt hoàn toàn với evaluation/)."""

    def __init__(self, defaults_path=None, templates_path=None):
        d_path = defaults_path or (DATA_DIR / "explainable_defaults.json")
        t_path = templates_path or (DATA_DIR / "prompt_templates_20.json")
        self.defaults: list[dict[str, str]] = json.loads(d_path.read_text(encoding="utf-8"))
        self.templates: list[dict[str, Any]] = json.loads(t_path.read_text(encoding="utf-8"))

    def retrieve(
        self,
        norm: NormalizationResult,
        analysis: AnalysisResult,
        user_answers: dict[str, str],
    ) -> RetrievedContext:
        pt_id = analysis.product_type["id"]
        core_rules = list(analysis.product_type.get("core_rules", []))
        matched_templates = [t for t in self.templates if t["product_type_id"] == pt_id][:2]

        lower_all = " ".join([
            norm.raw_text,
            norm.normalized_text,
            " ".join(v for v in user_answers.values() if v and v != SKIP_TOKEN),
        ]).lower()

        by_id = {d["id"]: d for d in self.defaults}
        selected_defaults: list[dict[str, str]] = []

        def add_def(did: str):
            if did in by_id and by_id[did] not in selected_defaults:
                selected_defaults.append(by_id[did])

        # Kích hoạt mặc định có giải thích dựa trên ngữ cảnh cụ thể
        if norm.aesthetic_terms or any(w in lower_all for w in ["đẹp", "xịn", "sang", "cute", "gọn"]):
            add_def("DEF-01")
        if any(w in lower_all for w in ["giữ cả sản phẩm", "tải lại trang", "localstorage", "lưu ngay trên trình duyệt", "chưa thuộc", "lịch sử"]):
            add_def("DEF-02")
        if any(w in lower_all for w in ["có sẵn", "dữ liệu mẫu", "cố định"]) or not any(
            w in lower_all for w in ["trang quản trị", "soạn thảo"]
        ):
            add_def("DEF-03")
        if "mobile" in analysis.detected_platforms or "điện thoại" in analysis.product_type.get("default_platform", "").lower():
            add_def("DEF-04")
        if pt_id in {"PT-01", "PT-02", "PT-05", "PT-07", "PT-10", "PT-12"}:
            add_def("DEF-05")
        if pt_id in {"PT-03", "PT-04", "PT-05", "PT-10", "PT-11"}:
            add_def("DEF-06")
        if "đăng nhập" not in lower_all or "không cần đăng nhập" in lower_all:
            add_def("DEF-07")
        add_def("DEF-08")
        if pt_id in {"PT-01", "PT-04"}:
            add_def("DEF-09")
        if pt_id == "PT-01" and "giỏ hàng" in lower_all:
            add_def("DEF-12")
        if "sqlite" in lower_all:
            add_def("DEF-15")
        if "csv" in lower_all or "excel" in lower_all:
            add_def("DEF-16")
        if any(v == SKIP_TOKEN or not str(v).strip() for v in user_answers.values()):
            add_def("DEF-18")
        add_def("DEF-13")

        return RetrievedContext(
            core_rules=core_rules,
            explainable_defaults=selected_defaults,
            matched_templates=matched_templates,
        )
