from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.services.ai_service import answer_question
from app.services.retrieval_service import analyze_question


QUESTIONS = [
    "Có bao nhiêu nội dung về mã quà tặng của MG17?",
    "Tìm các nội dung về cập nhật game của MG19",
    "Tìm bài liên quan đến máy chủ mới của MG17",
]


def main() -> None:
    print("=" * 76)
    print("KODA AI V2 - KIỂM TRA ENTITY / COUNT")
    print("=" * 76)

    for question in QUESTIONS:
        analysis = analyze_question(question)
        result = answer_question(question)

        print(f"\nCâu hỏi: {question}")
        print(f"Intent : {analysis.intent}")
        print(f"Scope  : {analysis.scope}")
        print(f"Concept: {analysis.concept_label}")
        print(f"Terms  : {analysis.free_terms}")
        print(f"Sources: {len(result['sources'])}")
        print(f"Conf.  : {result['confidence']}%")
        print("Trả lời:")
        print(result["answer"])
        print("-" * 76)


if __name__ == "__main__":
    main()
