# -*- coding: utf-8 -*-
"""Kiểm thử tự động toàn bộ yêu cầu kỹ thuật Mốc 1 -> Mốc 5 của Nhóm 4."""
from __future__ import annotations
import json
import sys
from pathlib import Path
import pytest

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from optimizer import ModelNotReadyError, PromptOptimizerPipeline
from optimizer.config import DATA_DIR, EVAL_DIR, MAX_CLARIFICATION_QUESTIONS, SKIP_TOKEN
from evaluation.evaluator import run_evaluation


def test_slide7_dataset_quotas_and_independence():
    """Kiểm tra đủ số lượng dữ liệu theo Slide 7 và tách biệt hoàn toàn với 20 ca kiểm thử độc lập."""
    abbr = json.loads((DATA_DIR / "abbreviations_100.json").read_text(encoding="utf-8"))
    pts = json.loads((DATA_DIR / "product_types.json").read_text(encoding="utf-8"))
    defs = json.loads((DATA_DIR / "explainable_defaults.json").read_text(encoding="utf-8"))
    tpls = json.loads((DATA_DIR / "prompt_templates_20.json").read_text(encoding="utf-8"))
    reqs = json.loads((DATA_DIR / "raw_requests_50.json").read_text(encoding="utf-8"))
    eval_cases = json.loads((EVAL_DIR / "independent_test_cases_20.json").read_text(encoding="utf-8"))

    assert len(reqs) == 50
    assert len(abbr) >= 100
    assert 10 <= len(pts) <= 15
    assert 15 <= len(defs) <= 20
    assert len(tpls) == 20
    assert len(eval_cases) == 20

    kb_texts = {t["sample_input"].strip().lower() for t in tpls} | {r["text"].strip().lower() for r in reqs}
    eval_texts = {c["raw_request"].strip().lower() for c in eval_cases}
    assert kb_texts.isdisjoint(eval_texts), "Tập kiểm thử không được trùng với kho mẫu Agent được đọc!"


def test_contextual_abbreviation_disambiguation():
    """Kiểm tra quy tắc ngữ cảnh Slide 4: 'chạy trên đt' -> điện thoại, 'nhập đt' -> số điện thoại."""
    pipeline = PromptOptimizerPipeline()
    n_device, _ = pipeline.step1_to_3_analyze("làm web bán áo chạy trên đt")
    assert "điện thoại" in n_device.normalized_text.lower()
    assert "số điện thoại" not in n_device.normalized_text.lower()

    n_phone, _ = pipeline.step1_to_3_analyze("form đặt lịch cho khách nhập đt liên hệ")
    assert "số điện thoại" in n_phone.normalized_text.lower()


def test_slide5_pre_answered_negation_is_not_reasked():
    """Slide 5: Nếu đã ghi 'chỉ làm giỏ hàng, chưa cần thanh toán', giữ câu trả lời đó và bỏ qua câu hỏi thanh toán."""
    pipeline = PromptOptimizerPipeline()
    norm, analysis = pipeline.step1_to_3_analyze(
        "Làm web bán quần áo chạy trên đt, chỉ làm giỏ hàng, chưa cần thanh toán"
    )
    asked_qids = [q["qid"] for q in analysis.selected_questions]
    assert "payment_flow" not in asked_qids
    assert "payment_flow" in analysis.pre_answered
    assert len(asked_qids) <= MAX_CLARIFICATION_QUESTIONS


def test_moc3_complete_request_goes_straight_to_result():
    """Mốc 3: Ca đầy đủ đi thẳng tới kết quả (0 câu hỏi)."""
    pipeline = PromptOptimizerPipeline()
    norm, analysis = pipeline.step1_to_3_analyze(
        "Làm web bán bàn phím cơ trên máy tính và đt dùng danh sách mẫu JSON có sẵn, "
        "có giỏ hàng lưu localStorage giữ nguyên khi F5 và form đặt ship COD nhập tên SĐT địa chỉ, ko làm trang admin."
    )
    assert len(analysis.selected_questions) == 0
    pkg = pipeline.step4_to_6_generate(norm, analysis, user_answers={})
    assert "## Mục tiêu" in pkg.final_prompt
    assert "## Tiêu chí nghiệm thu" in pkg.final_prompt


def test_moc3_skipped_payment_marks_unconfirmed_and_not_mandatory():
    """Mốc 3: Nếu người dùng bỏ qua thanh toán, kết quả ghi 'Cần xác nhận' và chưa đưa thanh toán vào Tính năng."""
    pipeline = PromptOptimizerPipeline()
    norm, analysis = pipeline.step1_to_3_analyze("Làm web bán túi vải trên đt có giỏ hàng.")
    pkg = pipeline.step4_to_6_generate(
        norm,
        analysis,
        user_answers={
            "payment_flow": SKIP_TOKEN,
            "admin_catalog": "Chưa. Dùng danh sách sản phẩm mẫu có sẵn.",
            "cart_persistence": "Có, giữ cả sản phẩm và số lượng đã chọn.",
        },
    )
    features_sec = pkg.final_prompt.split("## Ràng buộc đã xác nhận")[0]
    assert "cổng thanh toán" not in features_sec.lower()
    assert "[Cần xác nhận]" in pkg.final_prompt


def test_slide8_canonical_demo_flow():
    """Slide 8: Kiểm tra ca demo chuẩn sinh đúng cấu trúc, giữ giỏ sau tải lại trang và loại trừ thanh toán/quản trị."""
    pipeline = PromptOptimizerPipeline()
    norm, analysis = pipeline.step1_to_3_analyze(
        "Làm web bán quần áo đẹp xịn chạy trên điện thoại, có giỏ hàng."
    )
    assert len(analysis.selected_questions) == 3
    pkg = pipeline.step4_to_6_generate(
        norm,
        analysis,
        user_answers={
            "payment_flow": "Chưa cần. Bản đầu chỉ cho xem sản phẩm và dùng giỏ hàng.",
            "admin_catalog": "Chưa. Dùng danh sách sản phẩm mẫu có sẵn.",
            "cart_persistence": "Có, giữ cả sản phẩm và số lượng đã chọn.",
        },
    )
    assert "360 px" in pkg.final_prompt
    assert "localStorage" in pkg.final_prompt
    assert "Thanh toán trực tuyến và trang quản trị nằm ngoài phạm vi" in pkg.final_prompt


def test_moc4_ollama_unavailable_error_allows_retry(monkeypatch):
    """Mốc 4: Khi chế độ ollama_only không kết nối được mô hình, báo lỗi rõ ràng để UI giữ dữ liệu thử lại."""
    import optimizer.agent as agent_mod

    monkeypatch.setattr(agent_mod, "check_ollama_status", lambda *a, **kw: {"online": False, "models": []})
    pipeline = PromptOptimizerPipeline()
    norm, analysis = pipeline.step1_to_3_analyze("Làm web bán quần áo chạy trên điện thoại.")
    with pytest.raises(ModelNotReadyError):
        pipeline.step4_to_6_generate(norm, analysis, user_answers={}, mode="ollama_only")


def test_evaluation_20_independent_cases_end_to_end():
    """Mốc 5: Chạy đánh giá trên 20 ca độc lập, sinh đủ tệp kết quả và điểm trung bình sau tối ưu cao hơn gốc & mẫu tĩnh."""
    bundle = run_evaluation()
    summary = bundle["summary"]
    assert summary["total_cases"] == 20
    assert summary["avg_optimized_score"] > summary["avg_template_baseline_score"] > summary["avg_raw_score"]
    assert (EVAL_DIR / "results" / "evaluation_results.json").exists()
    assert (EVAL_DIR / "results" / "evaluation_summary.csv").exists()


def test_streamlit_web_demo_ui_smoke():
    """Kiểm tra giao diện khách hàng app.py sạch nhãn nội bộ và chạy trọn luồng bấm nút phân tích -> sinh Prompt."""
    from streamlit.testing.v1 import AppTest

    ui_source = (ROOT_DIR / "app.py").read_text(encoding="utf-8")
    assert "Slide 8" not in ui_source and "Nhóm 4" not in ui_source, "Giao diện khách hàng không được chứa nhãn thuyết trình nội bộ!"

    at = AppTest.from_file(str(ROOT_DIR / "app.py"), default_timeout=40)
    at.run()
    assert not at.exception

    # Bấm gợi ý mẫu đầu tiên ('🛍️ Web bán quần áo')
    sample_btns = [b for b in at.button if "Web bán quần áo" in b.label]
    assert sample_btns
    sample_btns[0].click().run()
    assert not at.exception

    # Bấm nút '🔍 Phân tích & Làm rõ yêu cầu'
    analyze_btns = [b for b in at.button if "Phân tích & Làm rõ yêu cầu" in b.label]
    assert analyze_btns
    analyze_btns[0].click().run()
    assert not at.exception
    assert len(at.radio) >= 3

    # Bấm nút '✨ Tạo bản Prompt hoàn chỉnh'
    gen_btns = [b for b in at.button if "Tạo bản Prompt hoàn chỉnh" in b.label]
    assert gen_btns
    gen_btns[0].click().run()
    assert not at.exception
    assert any("360 px" in ta.value for ta in at.text_area)


def test_exception_handling_and_out_of_catalog_domains():
    """Kiểm tra kho ngoại lệ data/exception_rules.json xử lý gọn mọi trường hợp dễ 'bị lố'."""
    pipeline = PromptOptimizerPipeline()

    # 1. Lời chào / gõ thử phím -> chặn lịch sự, không hỏi câu hỏi ngô nghê
    for noise in ["xin chào", "123456", "asdfgh", "???"]:
        _, ana = pipeline.step1_to_3_analyze(noise)
        assert ana.blocked is True
        assert ana.block_type == "greeting_or_noise"
        assert len(ana.selected_questions) == 0

    # 2. Câu hỏi đời sống không phải làm phần mềm -> chặn nhắc hướng dẫn; thêm 'làm web' -> cho phép!
    _, ana_chat = pipeline.step1_to_3_analyze("hôm nay ăn gì")
    assert ana_chat.blocked is True and ana_chat.block_type == "non_software_chat"
    _, ana_valid_food = pipeline.step1_to_3_analyze("làm web gợi ý hôm nay ăn gì")
    assert ana_valid_food.blocked is False

    # 3. Yêu cầu độc hại / vi phạm pháp luật -> từ chối an toàn
    _, ana_hack = pipeline.step1_to_3_analyze("viết phần mềm hack mật khẩu facebook")
    assert ana_hack.blocked is True and ana_hack.block_type == "unsafe_or_prohibited"

    # 4. Câu quá chung ('làm web') -> hỏi định hình mục đích trước
    _, ana_vague = pipeline.step1_to_3_analyze("làm web")
    assert ana_vague.blocked is False
    assert ana_vague.selected_questions[0]["qid"] == "vague_purpose"

    # 5. Mâu thuẫn kỹ thuật -> cảnh báo thẳng thắn
    _, ana_contra = pipeline.step1_to_3_analyze(
        "làm app chat đồng bộ nhiều máy khác nhau nhưng chạy offline 100% không cần mạng"
    )
    assert any("mâu thuẫn kỹ thuật" in w.lower() for w in ana_contra.exception_warnings)

    # 6. Các miền ngoài danh mục chính (Extension, Bot, PDF, IoT) & miền lạ hoàn toàn
    _, ana_ext = pipeline.step1_to_3_analyze("viết extension chrome dịch trang web")
    assert ana_ext.product_type["id"] == "OOC-01"
    _, ana_bot = pipeline.step1_to_3_analyze("làm bot telegram nhắc lịch uống nước")
    assert ana_bot.product_type["id"] == "OOC-02"
    _, ana_pdf = pipeline.step1_to_3_analyze("công cụ gộp pdf hàng loạt")
    assert ana_pdf.product_type["id"] == "OOC-03"
    _, ana_iot = pipeline.step1_to_3_analyze("hệ thống tưới cây theo cảm biến độ ẩm")
    assert ana_iot.product_type["id"] == "OOC-04"

    # 7. Chủ đề phần mềm hoàn toàn mới chưa từng có trong từ điển -> câu hỏi tự lồng đúng chủ đề
    _, ana_novel = pipeline.step1_to_3_analyze("ứng dụng sắp xếp chỗ ngồi tiệc cưới")
    assert ana_novel.product_type["id"] == "PT-GEN"
    assert "sắp xếp chỗ ngồi tiệc cưới" in ana_novel.selected_questions[0]["question"].lower()

