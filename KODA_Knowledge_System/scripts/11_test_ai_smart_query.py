from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.services.ai_service import answer_question
from app.services.retrieval_service import analyze_question


QUESTIONS = [
    "MÀU SẮC NÀO PHÙ HỢP VỚI SỰ KIỆN 30/4",
    "Có bao nhiêu nội dung về mã quà tặng của MG17?",
    "Tìm sự kiện 30/4",
]


def main() -> None:
    print("=" * 78)
    print("KODA AI V3 - STRICT QUERY TEST")
    print("=" * 78)

    for question in QUESTIONS:
        analysis = analyze_question(question)
        result = answer_question(question)

        print(f"\nCâu hỏi   : {question}")
        print(f"Intent    : {analysis.intent}")
        print(f"Scope     : {analysis.scope}")
        print(f"Concept   : {analysis.concept_label}")
        print(f"Dates     : {analysis.date_terms}")
        print(f"Terms     : {analysis.required_terms}")
        print(f"Sources   : {len(result['sources'])}")
        print(f"Confidence: {result['confidence']}%")
        print("Trả lời:")
        print(result["answer"])
        print("-" * 78)


if __name__ == "__main__":
    main()
