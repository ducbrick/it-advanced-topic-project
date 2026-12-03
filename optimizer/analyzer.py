# -*- coding: utf-8 -*-
"""Bước 2 & Bước 3: Nhận diện loại sản phẩm, trích xuất ràng buộc đã có (kể cả phủ định) và chọn tối đa 3 câu hỏi."""
from __future__ import annotations
import json
import re
from dataclasses import dataclass, field
from typing import Any
from .config import DATA_DIR, MAX_CLARIFICATION_QUESTIONS
from .normalizer import NormalizationResult


@dataclass
class AnalysisResult:
    product_type: dict[str, Any]
    secondary_domains: list[str]
    subject_phrase: str
    detected_platforms: list[str]
    explicit_features: list[str]
    explicit_exclusions: list[str]
    pre_answered: dict[str, str]
    selected_questions: list[dict[str, Any]]
    missing_points_count: int = 0
    blocked: bool = False
    block_type: str = ""
    block_message: str = ""
    exception_warnings: list[str] = field(default_factory=list)
    is_out_of_catalog: bool = False


class RequestAnalyzer:
    """Phân tích ngữ nghĩa yêu cầu gốc để giữ đúng ý người dùng và chỉ hỏi tối đa 3 câu quan trọng nhất."""

    GENERIC_FALLBACK_TYPE: dict[str, Any] = {
        "id": "PT-GEN",
        "name": "Ứng dụng / Công cụ phần mềm tùy chỉnh theo yêu cầu",
        "keywords": [],
        "default_platform": "Ứng dụng web chạy trên trình duyệt máy tính và điện thoại.",
        "core_rules": [
            {
                "rule_id": "R-GN-01",
                "condition": "Áp dụng cho yêu cầu mở / ngắn gọn",
                "suggestion": "Cung cấp giao diện nhập đầu vào rõ ràng, kiểm tra dữ liệu hợp lệ và hiển thị trực quan kết quả đầu ra.",
            }
        ],
        "clarification_questions": [
            {
                "qid": "generic_io_flow",
                "impact_weight": 100,
                "question": "Người dùng sẽ đưa dữ liệu gì vào và nhận kết quả đầu ra như thế nào?",
                "options": [
                    "Nhập nội dung văn bản / thông số trên giao diện và xem kết quả xử lý ngay trên màn hình.",
                    "Tải tệp từ máy lên (ảnh, tài liệu, bảng biểu...), xử lý và tải tệp kết quả mới về máy.",
                    "Quản lý thêm, xem, sửa, xóa và tìm kiếm danh sách dữ liệu theo nhu cầu riêng."
                ],
                "detect_answered_keywords": ["tải tệp", "xuất tệp", "thêm sửa xóa", "crud"],
                "unconfirmed_note": "Chưa chốt rõ định dạng dữ liệu đầu vào và kết quả đầu ra.",
            },
            {
                "qid": "generic_platform",
                "impact_weight": 90,
                "question": "Bạn muốn sử dụng công cụ này trên nền tảng thiết bị nào?",
                "options": [
                    "Website mở trực tiếp trên trình duyệt máy tính và điện thoại.",
                    "Ứng dụng chạy nội bộ trên máy tính cá nhân (Desktop / Công cụ dòng lệnh)."
                ],
                "detect_answered_keywords": ["điện thoại", "máy tính", "desktop", "dòng lệnh", "cli"],
                "unconfirmed_note": "Chưa chốt thiết bị ưu tiên; đề xuất làm giao diện Web chạy cục bộ.",
            },
            {
                "qid": "generic_external_dep",
                "impact_weight": 80,
                "question": "Công cụ chạy độc lập hoàn toàn trên máy hay có kết nối dịch vụ AI / API bên ngoài?",
                "options": [
                    "Chạy độc lập 100% trên máy cục bộ, không cần tài khoản hay API trả phí bên ngoài.",
                    "Có kết nối mô hình AI hoặc dịch vụ API ngoài (đọc khóa cấu hình từ tệp .env)."
                ],
                "detect_answered_keywords": ["api", "offline", "cục bộ", "không cần mạng"],
                "unconfirmed_note": "Chưa xác nhận việc kết nối API bên ngoài; mặc định ưu tiên chạy cục bộ độc lập.",
            },
        ],
    }

    NEGATION_PATTERNS = [
        r"(?:chưa cần|không cần|ko cần|khg cần|không làm|ko làm|chưa làm|không có|ko có|không thu|ko thu|không bắt|miễn)\s+([^,.;]+)",
        r"(?:bỏ qua|loại trừ|ngoài phạm vi)\s+([^,.;]+)",
    ]

    ONLY_PATTERNS = [
        r"(?:chỉ làm|chỉ cần|chỉ cho|bản đầu chỉ)\s+([^,.;]+)",
    ]

    def __init__(self, product_types_path=None, exception_rules_path=None):
        path = product_types_path or (DATA_DIR / "product_types.json")
        ex_path = exception_rules_path or (DATA_DIR / "exception_rules.json")
        self.product_types: list[dict[str, Any]] = json.loads(path.read_text(encoding="utf-8"))
        self.exception_db: dict[str, Any] = (
            json.loads(ex_path.read_text(encoding="utf-8")) if ex_path.exists() else {}
        )

    def _check_hard_exceptions(self, raw_text: str, normalized_text: str) -> tuple[bool, str, str]:
        raw_clean = raw_text.strip()
        lower_raw = raw_clean.lower().strip("?!.,; ")
        combined = f"{lower_raw} || {normalized_text.lower()}"

        # Kiểm tra ký tự vô nghĩa / quá ngắn / chỉ toàn số hoặc ký hiệu
        letters_only = re.sub(r"[^a-zA-ZÀ-ỹ]", "", raw_clean)
        hard_rules = self.exception_db.get("hard_block_exceptions", [])

        # 1. An toàn / cấm trước tiên
        for rule in hard_rules:
            if rule["type"] == "unsafe_or_prohibited":
                if any(pat in combined for pat in rule.get("patterns", [])):
                    return True, rule["type"], rule["user_message"]

        # 2. Chào hỏi xã giao / gõ thử bàn phím / chuỗi vô nghĩa không có nguyên âm tiếng Việt
        noise_rule = next((r for r in hard_rules if r["type"] == "greeting_or_noise"), None)
        if noise_rule:
            has_vn_vowel = bool(re.search(r"[aeiouyăâêôơưáàảãạấầẩẫậắằẳẵặéèẻẽẹếềểễệíìỉĩịóòỏõọốồổỗộớờởỡợúùủũụứừửữựýỳỷỹỵ]", lower_raw))
            has_gibberish_cluster = bool(re.search(r"[bcdfghjklmnpqrstvwxz]{4,}", lower_raw)) or (
                len(letters_only) >= 4 and len(set(letters_only.lower())) == 1
            )
            if (
                len(letters_only) < noise_rule.get("min_meaningful_chars", 4)
                or not has_vn_vowel
                or has_gibberish_cluster
                or lower_raw in {m.lower() for m in noise_rule.get("exact_matches", [])}
            ):
                return True, "greeting_or_noise", noise_rule["user_message"]

        # 3. Yêu cầu đời sống / nhờ viết văn / dịch thuật KHÔNG có dấu hiệu làm phần mềm
        nonsw_rule = next((r for r in hard_rules if r["type"] == "non_software_chat"), None)
        if nonsw_rule:
            sw_indicators = nonsw_rule.get("software_intent_indicators", [])
            has_sw_word = any(
                re.search(rf"(?<!\w){re.escape(ind)}(?!\w)", combined, flags=re.UNICODE)
                for ind in sw_indicators
            )
            if not has_sw_word and any(p in combined for p in nonsw_rule.get("non_software_prefixes", [])):
                return True, "non_software_chat", nonsw_rule["user_message"]

        return False, "", ""

    def _collect_soft_warnings_and_overrides(
        self, raw_text: str, normalized_text: str
    ) -> tuple[list[str], list[dict[str, Any]] | None]:
        warnings: list[str] = []
        override_qs: list[dict[str, Any]] | None = None
        lower_raw = raw_text.lower().strip("?!.,; ")
        combined = f"{lower_raw} || {normalized_text.lower()}"

        for rule in self.exception_db.get("soft_warning_exceptions", []):
            rtype = rule["type"]
            if rtype == "ultra_vague_software":
                if lower_raw in {m.lower() for m in rule.get("exact_or_near_matches", [])}:
                    warnings.append(rule["warning_banner"])
                    override_qs = list(rule.get("override_questions", []))
            elif rtype == "contradiction_detected":
                for pair in rule.get("condition_pairs", []):
                    if any(a in combined for a in pair["side_a"]) and any(b in combined for b in pair["side_b"]):
                        warnings.append(pair["message"])
            elif rtype == "oversized_superapp":
                if any(k in combined for k in rule.get("keywords", [])):
                    warnings.append(rule["message"])
            elif rtype == "direct_media_confusion":
                has_explicit_app = any(w in lower_raw for w in ["web", "app", "ứng dụng", "phần mềm", "công cụ", "tool", "trang"])
                if not has_explicit_app and any(t in lower_raw for t in rule.get("triggers", [])):
                    warnings.append(rule["message"])

        return warnings, override_qs

    def _score_domain_list(self, items: list[dict[str, Any]], combined_lower: str) -> list[tuple[int, dict[str, Any]]]:
        scored: list[tuple[int, dict[str, Any]]] = []
        for pt in items:
            score = 0
            for kw in pt.get("keywords", []):
                kw_l = kw.lower().strip()
                if " " in kw_l:
                    if kw_l in combined_lower:
                        score += 3
                else:
                    if re.search(rf"(?<!\w){re.escape(kw_l)}(?!\w)", combined_lower, flags=re.UNICODE):
                        score += 1
            scored.append((score, pt))
        scored.sort(key=lambda item: item[0], reverse=True)
        return scored

    def analyze(self, norm: NormalizationResult) -> AnalysisResult:
        # 0. Kiểm tra ngoại lệ chặn cứng (gõ thử / câu chào / phi phần mềm / vi phạm an toàn)
        is_blocked, b_type, b_msg = self._check_hard_exceptions(norm.raw_text, norm.normalized_text)
        if is_blocked:
            return AnalysisResult(
                product_type=self.GENERIC_FALLBACK_TYPE,
                secondary_domains=[],
                subject_phrase=norm.raw_text,
                detected_platforms=[],
                explicit_features=[],
                explicit_exclusions=[],
                pre_answered={},
                selected_questions=[],
                missing_points_count=0,
                blocked=True,
                block_type=b_type,
                block_message=b_msg,
            )

        soft_warnings, override_questions = self._collect_soft_warnings_and_overrides(
            norm.raw_text, norm.normalized_text
        )
        combined_lower = f"{norm.raw_text} || {norm.normalized_text}".lower()

        # 1. Xếp hạng 14 loại sản phẩm chính; nếu không khớp (score=0), dò tiếp kho Archetype ngoài danh mục (OOC)
        scored = self._score_domain_list(self.product_types, combined_lower)
        is_out_of_catalog = False

        if scored and scored[0][0] > 0:
            primary_pt = scored[0][1]
        else:
            is_out_of_catalog = True
            ooc_list = self.exception_db.get("out_of_catalog_archetypes", [])
            ooc_scored = self._score_domain_list(ooc_list, combined_lower)
            if ooc_scored and ooc_scored[0][0] > 0:
                primary_pt = ooc_scored[0][1]
            else:
                primary_pt = self.GENERIC_FALLBACK_TYPE
        secondary_domains = [
            pt["name"] for sc, pt in scored[1:4] if sc >= 3 and pt["id"] != primary_pt["id"]
        ]

        # 2. Trích xuất chủ thể sản phẩm ngắn gọn từ câu chuẩn hóa
        subject_phrase = self._extract_subject_phrase(norm.normalized_text, primary_pt["name"])

        # 3. Nhận diện nền tảng đã nêu rõ
        platforms = self._detect_platforms(combined_lower)

        # 4. Phát hiện các ràng buộc phủ định / giới hạn phạm vi đã nêu ngay từ đầu (Slide 5)
        explicit_exclusions = self._extract_exclusions(norm.normalized_text)
        explicit_features = self._extract_explicit_features(norm.normalized_text)

        # 5. Nếu rơi vào ngoại lệ câu quá chung ('làm web', 'viết app'), ưu tiên bộ câu hỏi định hình chủ đề
        pre_answered: dict[str, str] = {}
        remaining_questions: list[dict[str, Any]] = []

        if override_questions is not None:
            remaining_questions = override_questions
        else:
            candidates = sorted(
                primary_pt.get("clarification_questions", []),
                key=lambda q: q.get("impact_weight", 50),
                reverse=True,
            )
            for q in candidates:
                detected_summary = self._check_question_already_answered(q, norm.normalized_text, explicit_exclusions)
                if detected_summary:
                    pre_answered[q["qid"]] = detected_summary
                else:
                    # Cá nhân hóa câu hỏi PT-GEN theo đúng chủ thể người dùng nhập để không bị chung chung
                    if primary_pt["id"] == "PT-GEN" and q["qid"] == "generic_io_flow":
                        q_copy = dict(q)
                        q_copy["question"] = (
                            f"Với ý tưởng '{subject_phrase}', người dùng sẽ đưa dữ liệu gì vào và nhận kết quả đầu ra như thế nào?"
                        )
                        remaining_questions.append(q_copy)
                    else:
                        remaining_questions.append(q)

        selected_questions = remaining_questions[:MAX_CLARIFICATION_QUESTIONS]

        return AnalysisResult(
            product_type=primary_pt,
            secondary_domains=secondary_domains,
            subject_phrase=subject_phrase,
            detected_platforms=platforms,
            explicit_features=explicit_features,
            explicit_exclusions=explicit_exclusions,
            pre_answered=pre_answered,
            selected_questions=selected_questions,
            missing_points_count=len(remaining_questions),
            blocked=False,
            exception_warnings=soft_warnings,
            is_out_of_catalog=is_out_of_catalog,
        )

    def _extract_subject_phrase(self, normalized_text: str, fallback_name: str) -> str:
        text = normalized_text.strip().rstrip(".")
        # Lược bỏ cụm dẫn đầu quen thuộc
        text = re.sub(
            r"^(?:làm giúp mình|tạo giúp mình|xây dựng|viết giúp|làm giúp|làm|tạo|viết)\s+(?:một\s+|1\s+)?",
            "",
            text,
            flags=re.IGNORECASE,
        )
        # Cắt trước mệnh đề phụ dài
        first_clause = re.split(r"[,;.]|\b(?:chưa cần|không cần|chỉ làm|có giỏ hàng|dùng danh sách)\b", text, maxsplit=1)[0].strip()
        # Lược bỏ các từ cảm tính còn sót để mục tiêu trang trọng, rõ nghĩa
        first_clause = re.sub(r"\b(?:đẹp xịn|đẹp sang|đẹp|xịn|cute|dễ xài|nhanh gọn|đơn giản)\b", "", first_clause, flags=re.IGNORECASE)
        first_clause = re.sub(r"\s+", " ", first_clause).strip()
        return first_clause if len(first_clause) >= 6 else fallback_name

    def _detect_platforms(self, lower_text: str) -> list[str]:
        found: list[str] = []
        if any(k in lower_text for k in ["điện thoại", "di động", "mobile"]):
            found.append("mobile")
        if any(k in lower_text for k in ["máy tính", "laptop", "desktop", "pc"]):
            found.append("desktop")
        if "responsive" in lower_text or "tự co giãn" in lower_text:
            found.extend(["mobile", "desktop"])
        return list(dict.fromkeys(found))

    def _extract_exclusions(self, normalized_text: str) -> list[str]:
        exclusions: list[str] = []
        for pat in self.NEGATION_PATTERNS:
            for match in re.finditer(pat, normalized_text, flags=re.IGNORECASE):
                phrase = match.group(1).strip(" .,-")
                if phrase:
                    exclusions.append(f"Không bao gồm / chưa yêu cầu: {phrase}")

        # Nhận diện mẫu "chỉ làm X" khi đi kèm ngữ cảnh thương mại / đặt món
        for pat in self.ONLY_PATTERNS:
            for match in re.finditer(pat, normalized_text, flags=re.IGNORECASE):
                phrase = match.group(1).strip(" .,-")
                if phrase:
                    exclusions.append(f"Giới hạn phạm vi bản đầu: chỉ tập trung {phrase}")
        return list(dict.fromkeys(exclusions))

    def _extract_explicit_features(self, normalized_text: str) -> list[str]:
        features: list[str] = []
        lower = normalized_text.lower()
        feature_map = [
            (["giỏ hàng"], "Cho khách thêm sản phẩm vào giỏ, đổi số lượng và xóa sản phẩm."),
            (["lọc size", "chọn size"], "Hỗ trợ chọn hoặc lọc kích cỡ (size) mặt hàng."),
            (["topping"], "Hỗ trợ chọn topping kèm tính cộng giá tự động."),
            (["ghi chú", "không hành", "ít đá", "ít đường"], "Cho phép nhập ghi chú yêu cầu riêng trên từng món."),
            (["số bàn", "tại bàn"], "Cho phép chọn/nhập số bàn phục vụ tại quán."),
            (["màn hình cho nhân viên", "nhân viên bếp", "màn hình quầy"], "Có màn hình riêng cho bộ phận bếp/quầy xem và cập nhật trạng thái đơn mới."),
            (["khóa khung giờ", "khóa slot"], "Tự động khóa khung giờ ngay sau khi đã có khách đặt thành công."),
            (["kanban", "3 cột"], "Hiển thị bảng công việc 3 cột trạng thái: Cần làm - Đang làm - Hoàn thành."),
            (["thành viên", "phân công"], "Gắn tên thành viên phụ trách và lọc công việc theo người thực hiện."),
            (["hạn chót", "deadline", "quá hạn"], "Gắn ngày hạn hoàn thành và làm nổi bật đầu việc quá hạn."),
            (["đếm ngược", "hết giờ tự nộp"], "Hiển thị đồng hồ đếm ngược và tự động nộp bài khi thời gian về 00:00."),
            (["lịch sử điểm", "câu làm sai", "câu sai"], "Lưu lịch sử điểm các lượt làm và cho lọc xem lại danh sách câu làm sai."),
            (["từ chưa thuộc"], "Đánh dấu Đã thuộc / Chưa thuộc và lọc ôn tập riêng nhóm thẻ chưa thuộc."),
            (["markdown"], "Đọc và hiển thị nội dung bài viết định dạng Markdown kèm lọc chủ đề và tìm kiếm."),
            (["tải tệp tài liệu pdf", "cv pdf", "hồ sơ năng lực cá nhân (cv) tệp tài liệu pdf"], "Cung cấp nút tải trực tiếp tệp CV định dạng PDF."),
            (["dark mode", "nền tối"], "Hỗ trợ nút chuyển đổi giao diện Sáng / Tối (Dark Mode)."),
            (["đặt lịch workshop", "workshop"], "Cho phép khách xem lịch và đăng ký khung giờ tham gia workshop cuối tuần."),
            (["tích điểm", "đổi quà", "hạng thành viên"], "Hỗ trợ tính điểm tích lũy theo đơn mua và hiển thị mốc đổi quà / hạng thành viên."),
        ]
        for triggers, desc in feature_map:
            if any(t in lower for t in triggers):
                features.append(desc)
        return features

    def _check_question_already_answered(
        self, question: dict[str, Any], normalized_text: str, exclusions: list[str]
    ) -> str | None:
        lower = normalized_text.lower()
        qid = question["qid"]

        # Kiểm tra riêng các trường hợp nhạy cảm về phủ định / khẳng định (Slide 5)
        if qid == "payment_flow":
            if any(p in lower for p in ["chưa cần thanh toán", "không cần thanh toán", "chỉ làm giỏ hàng", "chỉ xem"]):
                return "Đã chốt từ yêu cầu gốc: Chưa tích hợp thanh toán trực tuyến ở bản đầu."
            if any(p in lower for p in ["thanh toán khi nhận hàng", "cod", "chuyển khoản", "thanh toán trực tuyến"]):
                return f"Đã nêu phương thức đặt/thanh toán trong yêu cầu gốc ({self._matched_snippet(lower, ['thanh toán khi nhận hàng', 'cod', 'chuyển khoản', 'thanh toán trực tuyến'])})."

        if qid == "admin_catalog":
            if any(p in lower for p in ["không làm trang quản trị", "không làm trang admin", "dữ liệu mẫu", "danh sách mẫu", "danh sách sản phẩm mẫu", "có sẵn"]):
                return "Đã chốt từ yêu cầu gốc: Dùng danh sách sản phẩm mẫu có sẵn, không làm trang quản trị."
            if any(p in lower for p in ["trang quản trị", "quản trị viên"]):
                return "Đã nêu yêu cầu có màn hình quản trị trong câu gốc."

        if qid == "cart_persistence":
            if any(p in lower for p in ["tải lại trang", "localstorage", "không mất món", "giữ nguyên"]):
                return "Đã chốt từ yêu cầu gốc: Giữ nguyên giỏ hàng sau khi tải lại trang trình duyệt."

        if qid == "deposit_payment":
            if any(p in lower for p in ["không cọc", "không thu tiền cọc", "không cần đặt cọc", "cọc tiền trước"]) and (
                "không" in lower or "chưa" in lower
            ):
                return "Đã chốt từ yêu cầu gốc: Không thu tiền đặt cọc trực tuyến."

        # Kiểm tra chung qua bộ từ khóa detect_answered_keywords của câu hỏi
        for kw in question.get("detect_answered_keywords", []):
            if kw.lower() in lower:
                return f"Đã được người dùng đề cập trực tiếp trong yêu cầu gốc ('{kw}')."
        return None

    @staticmethod
    def _matched_snippet(lower_text: str, candidates: list[str]) -> str:
        for c in candidates:
            if c in lower_text:
                return c
        return ""
