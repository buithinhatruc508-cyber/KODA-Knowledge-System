from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from app.services.ai_service import answer_question


@dataclass(frozen=True)
class DemoQuestion:
    code: str
    group: str
    question: str
    expected_scope: str | None = None
    minimum_sources: int = 1


DEMO_QUESTIONS: list[DemoQuestion] = [
    DemoQuestion(
        code="AI-DEMO-01",
        group="Tóm tắt",
        question="Tóm tắt kế hoạch truyền thông của MG19",
        expected_scope="MG19",
        minimum_sources=1,
    ),
    DemoQuestion(
        code="AI-DEMO-02",
        group="Thống kê",
        question="Có bao nhiêu nội dung liên quan đến mã quà tặng của MG17?",
        expected_scope="MG17",
        minimum_sources=1,
    ),
    DemoQuestion(
        code="AI-DEMO-03",
        group="Tìm kiếm",
        question="Tìm các nội dung mới nhất về cập nhật game",
        expected_scope=None,
        minimum_sources=1,
    ),
    DemoQuestion(
        code="AI-DEMO-04",
        group="Tìm kiếm",
        question="Tìm các bài liên quan đến máy chủ mới của Hào Khí Chiến Hồn",
        expected_scope="MG17",
        minimum_sources=1,
    ),
    DemoQuestion(
        code="AI-DEMO-05",
        group="Tìm kiếm",
        question="Tìm nội dung về livestream",
        expected_scope=None,
        minimum_sources=1,
    ),
]


def evaluate_one(
    item: DemoQuestion,
    default_scope: str = "Toàn hệ thống",
) -> dict[str, Any]:
    result = answer_question(
        item.question,
        default_scope,
    )

    scope_pass = (
        item.expected_scope is None
        or result["detected_scope"] == item.expected_scope
    )

    source_pass = (
        len(result["sources"]) >= item.minimum_sources
    )

    answer_pass = bool(
        result["answer"]
        and len(result["answer"].strip()) >= 40
    )

    passed = (
        scope_pass
        and source_pass
        and answer_pass
    )

    return {
        "Mã kiểm thử": item.code,
        "Nhóm": item.group,
        "Câu hỏi": item.question,
        "Phạm vi mong đợi": item.expected_scope or "Không bắt buộc",
        "Phạm vi nhận diện": result["detected_scope"],
        "Số nguồn": len(result["sources"]),
        "Độ tin cậy": result["confidence"],
        "Thời gian phản hồi (ms)": result["elapsed_ms"],
        "Kết quả": "Đạt" if passed else "Chưa đạt",
        "Trả lời": result["answer"],
    }


def run_demo_evaluation(
    default_scope: str = "Toàn hệ thống",
) -> list[dict[str, Any]]:
    return [
        evaluate_one(
            item,
            default_scope,
        )
        for item in DEMO_QUESTIONS
    ]


def summarize_evaluation(
    rows: list[dict[str, Any]],
) -> dict[str, int | float]:
    total = len(rows)
    passed = sum(
        1
        for row in rows
        if row["Kết quả"] == "Đạt"
    )

    average_confidence = (
        round(
            sum(
                float(row["Độ tin cậy"])
                for row in rows
            ) / total,
            1,
        )
        if total
        else 0.0
    )

    average_time = (
        round(
            sum(
                float(row["Thời gian phản hồi (ms)"])
                for row in rows
            ) / total,
            1,
        )
        if total
        else 0.0
    )

    return {
        "tong_kiem_thu": total,
        "dat": passed,
        "ty_le_dat": (
            round(passed / total * 100, 1)
            if total
            else 0.0
        ),
        "confidence_trung_binh": average_confidence,
        "phan_hoi_trung_binh": average_time,
    }
