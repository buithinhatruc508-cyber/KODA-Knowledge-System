from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from typing import Any

from app.database import database_connection


def normalize_text(value: str | None) -> str:
    text = unicodedata.normalize("NFD", (value or "").lower())
    text = "".join(
        character
        for character in text
        if unicodedata.category(character) != "Mn"
    )
    text = re.sub(r"[^a-z0-9\s\-/]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


STOPWORDS = {
    normalize_text(word)
    for word in {
        "và", "là", "có", "các", "những", "của", "cho", "trong", "về",
        "đến", "từ", "một", "này", "đó", "hãy", "giúp", "tôi", "tao",
        "mình", "nào", "gì", "ở", "theo", "với", "được", "đang", "sẽ",
        "thì", "bao", "nhiêu", "bài", "viết", "nội", "dung", "tìm",
        "cho biết", "liên quan", "thuộc", "phù hợp", "hồ sơ", "tri thức",
        "màu", "sắc", "nên", "dùng", "chọn",
    }
}


CONCEPTS: dict[str, dict[str, Any]] = {
    "giftcode": {
        "label": "mã quà tặng",
        "phrases": [
            "giftcode", "gift code", "mã quà tặng", "ma qua tang",
            "mã thưởng", "ma thuong", "code thưởng", "code thuong",
            "redeem code",
        ],
        "generic": False,
    },
    "update": {
        "label": "cập nhật game",
        "phrases": [
            "cập nhật game", "cap nhat game", "update game",
            "phiên bản mới", "phien ban moi", "big update", "patch note",
        ],
        "generic": False,
    },
    "server": {
        "label": "máy chủ mới",
        "phrases": [
            "máy chủ mới", "may chu moi", "server mới", "server moi",
            "khai mở server", "khai mo server",
        ],
        "generic": False,
    },
    "livestream": {
        "label": "livestream",
        "phrases": [
            "livestream", "live stream", "phát trực tiếp", "phat truc tiep",
        ],
        "generic": False,
    },
    "minigame": {
        "label": "minigame",
        "phrases": ["minigame", "mini game", "mini-game"],
        "generic": False,
    },
    "event": {
        "label": "sự kiện",
        "phrases": ["sự kiện", "su kien", "event"],
        "generic": True,
    },
    "guide": {
        "label": "hướng dẫn",
        "phrases": ["hướng dẫn", "huong dan", "guide", "cách chơi", "cach choi"],
        "generic": True,
    },
}


@dataclass(frozen=True)
class QueryAnalysis:
    intent: str
    scope: str
    concept_key: str | None
    concept_label: str | None
    concept_phrases: list[str]
    required_terms: list[str]
    date_terms: list[str]
    asks_color_advice: bool


def detect_scope(question: str, default_scope: str) -> str:
    normalized = normalize_text(question)

    if "mg17" in normalized or "hao khi chien hon" in normalized:
        return "MG17"

    if "mg19" in normalized or "hao khi du hiep" in normalized:
        return "MG19"

    return default_scope


def detect_intent(question: str) -> str:
    normalized = normalize_text(question)

    if any(
        phrase in normalized
        for phrase in (
            "mau sac nao", "mau nao", "nen dung mau", "nen chon mau",
            "goi y mau", "phu hop voi",
        )
    ):
        return "recommendation"

    if any(
        phrase in normalized
        for phrase in ("bao nhieu", "so luong", "dem", "thong ke")
    ):
        return "count"

    if any(
        phrase in normalized
        for phrase in (
            "tom tat", "tong quan", "ke hoach truyen thong",
            "phan tich ke hoach",
        )
    ):
        return "summary"

    if any(
        phrase in normalized
        for phrase in ("moi nhat", "gan nhat", "gan day")
    ):
        return "latest"

    return "search"


def detect_concept(question: str) -> tuple[str | None, str | None, list[str]]:
    normalized = normalize_text(question)
    best: tuple[str | None, str | None, list[str], int] = (
        None,
        None,
        [],
        0,
    )

    for key, concept in CONCEPTS.items():
        phrases = sorted(
            {normalize_text(phrase) for phrase in concept["phrases"]},
            key=len,
            reverse=True,
        )
        matches = [phrase for phrase in phrases if phrase in normalized]

        if matches and len(matches[0]) > best[3]:
            best = (
                key,
                str(concept["label"]),
                phrases,
                len(matches[0]),
            )

    return best[0], best[1], best[2]


def extract_date_terms(question: str) -> list[str]:
    normalized = normalize_text(question)

    dates = set(
        re.findall(r"\b\d{1,2}[/-]\d{1,2}\b", normalized)
    )

    # Thêm các biến thể thường xuất hiện trong dữ liệu.
    expanded: set[str] = set()
    for value in dates:
        expanded.add(value)
        expanded.add(value.replace("-", "/"))
        expanded.add(value.replace("/", "-"))

    return sorted(expanded)


def extract_required_terms(
    question: str,
    scope: str,
    concept_phrases: list[str],
) -> list[str]:
    normalized = normalize_text(question)

    for phrase in sorted(concept_phrases, key=len, reverse=True):
        normalized = normalized.replace(phrase, " ")

    normalized = normalized.replace(scope.lower(), " ")
    normalized = normalized.replace("hao khi chien hon", " ")
    normalized = normalized.replace("hao khi du hiep", " ")

    for date_term in extract_date_terms(question):
        normalized = normalized.replace(date_term, " ")

    return sorted(
        {
            token
            for token in normalized.split()
            if len(token) >= 3 and token not in STOPWORDS
        }
    )


def analyze_question(
    question: str,
    default_scope: str = "Toàn hệ thống",
) -> QueryAnalysis:
    intent = detect_intent(question)
    scope = detect_scope(question, default_scope)
    concept_key, concept_label, concept_phrases = detect_concept(question)
    date_terms = extract_date_terms(question)
    required_terms = extract_required_terms(
        question,
        scope,
        concept_phrases,
    )

    normalized = normalize_text(question)
    asks_color_advice = any(
        phrase in normalized
        for phrase in (
            "mau sac nao", "mau nao", "nen dung mau", "nen chon mau",
            "goi y mau",
        )
    )

    return QueryAnalysis(
        intent=intent,
        scope=scope,
        concept_key=concept_key,
        concept_label=concept_label,
        concept_phrases=concept_phrases,
        required_terms=required_terms,
        date_terms=date_terms,
        asks_color_advice=asks_color_advice,
    )


def fetch_hstt(scope: str = "Toàn hệ thống") -> list[dict[str, Any]]:
    condition = ""
    params: tuple[Any, ...] = ()

    if scope in {"MG17", "MG19"}:
        condition = "WHERE h.ma_tro_choi = ?"
        params = (scope,)

    query = f"""
        SELECT
            h.ma_hstt,
            h.ma_tro_choi,
            g.ten_tro_choi,
            h.ngay_ke_hoach,
            h.tieu_de_chuan_hoa,
            h.chu_de_chinh,
            h.tu_khoa_tim_kiem,
            h.tom_tat_ho_so,
            h.noi_dung_goc,
            h.muc_tieu_truyen_thong,
            h.doi_tuong_huong_den,
            h.giai_doan_truyen_thong,
            h.trang_thai_ho_so,
            h.trang_thai_xac_thuc,
            h.trang_thai_ckp,
            COALESCE(d.ten_danh_muc, 'Chưa phân loại') AS ten_danh_muc
        FROM ho_so_tri_thuc_noi_dung h
        JOIN tro_choi g
            ON g.ma_tro_choi = h.ma_tro_choi
        LEFT JOIN danh_muc_noi_dung d
            ON d.ma_danh_muc = h.ma_danh_muc
        {condition}
        ORDER BY h.ngay_ke_hoach DESC, h.ma_hstt DESC
    """

    with database_connection() as connection:
        rows = connection.execute(query, params).fetchall()

    return [dict(row) for row in rows]


def build_document(record: dict[str, Any]) -> dict[str, str]:
    return {
        "title": normalize_text(record.get("tieu_de_chuan_hoa")),
        "topic": normalize_text(record.get("chu_de_chinh")),
        "keywords": normalize_text(record.get("tu_khoa_tim_kiem")),
        "category": normalize_text(record.get("ten_danh_muc")),
        "summary": normalize_text(record.get("tom_tat_ho_so")),
        "content": normalize_text(record.get("noi_dung_goc")),
        "phase": normalize_text(record.get("giai_doan_truyen_thong")),
        "objective": normalize_text(record.get("muc_tieu_truyen_thong")),
    }


def any_field_contains(document: dict[str, str], term: str) -> bool:
    return any(term in text for text in document.values())


def score_record(
    record: dict[str, Any],
    analysis: QueryAnalysis,
) -> tuple[float, list[str], list[str]]:
    document = build_document(record)
    score = 0.0
    matched: list[str] = []
    reasons: list[str] = []

    concept_generic = (
        bool(analysis.concept_key)
        and bool(CONCEPTS[analysis.concept_key]["generic"])
    )

    concept_matches = [
        phrase
        for phrase in analysis.concept_phrases
        if any_field_contains(document, phrase)
    ]

    # Khái niệm cụ thể bắt buộc phải khớp.
    if analysis.concept_key and not concept_generic:
        if not concept_matches:
            return 0.0, [], []
        score += 20
        matched.extend(concept_matches)
        reasons.append(
            f'Khớp khái niệm “{analysis.concept_label}”'
        )

    # Khái niệm quá rộng như “sự kiện” không đủ để kết luận.
    # Phải có thêm ngày hoặc từ khóa cụ thể.
    if concept_generic:
        if not concept_matches:
            return 0.0, [], []

        if not analysis.required_terms and not analysis.date_terms:
            return 0.0, [], []

        score += 6
        matched.extend(concept_matches)
        reasons.append(
            f'Khớp nhóm rộng “{analysis.concept_label}”'
        )

    # Ngày cụ thể là điều kiện bắt buộc nếu câu hỏi có ngày.
    for date_term in analysis.date_terms:
        if not any_field_contains(document, date_term):
            return 0.0, [], []
        score += 12
        matched.append(date_term)
        reasons.append(f'Khớp mốc ngày “{date_term}”')

    # Với câu hỏi khuyến nghị màu sắc, nguồn phải thực sự có
    # dấu hiệu màu sắc chứ không chỉ có từ “sự kiện”.
    if analysis.asks_color_advice:
        color_terms = {
            "mau", "mau sac", "do", "vang", "xanh", "trang", "den",
            "cam", "tim", "hong", "gold", "red", "blue", "green",
        }

        color_found = any(
            any_field_contains(document, term)
            for term in color_terms
        )

        if not color_found:
            return 0.0, [], []

        score += 15
        reasons.append("Nguồn có đề cập trực tiếp đến màu sắc")

    field_weights = {
        "title": 6.0,
        "topic": 5.0,
        "keywords": 4.5,
        "category": 3.5,
        "summary": 3.0,
        "content": 1.5,
        "phase": 1.5,
        "objective": 1.0,
    }

    for term in analysis.required_terms:
        found = False
        for field, weight in field_weights.items():
            if term in document[field]:
                score += weight
                matched.append(term)
                reasons.append(f'Khớp “{term}” trong {field}')
                found = True

        # Truy vấn recommendation hoặc generic concept cần nghiêm ngặt hơn:
        # mọi từ khóa cụ thể phải xuất hiện.
        if (analysis.intent == "recommendation" or concept_generic) and not found:
            return 0.0, [], []

    if not analysis.concept_key and not analysis.required_terms and not analysis.date_terms:
        return 0.0, [], []

    return (
        round(score, 2),
        sorted(set(matched)),
        list(dict.fromkeys(reasons)),
    )


def calculate_confidence(
    results: list[dict[str, Any]],
    analysis: QueryAnalysis,
) -> int:
    if not results:
        return 0

    top_score = float(results[0]["diem_phu_hop"])
    source_count = len(results)

    confidence = min(
        90,
        int(round(
            min(top_score / 45 * 60, 60)
            + min(source_count / 10 * 20, 20)
            + (10 if analysis.date_terms else 0)
        )),
    )

    # Khuyến nghị không dùng LLM và chỉ dựa trên dữ liệu nội bộ:
    # không cho confidence quá cao.
    if analysis.intent == "recommendation":
        confidence = min(confidence, 70)

    return confidence


def retrieve(
    question: str,
    scope: str = "Toàn hệ thống",
    *,
    limit: int = 10,
) -> dict[str, Any]:
    analysis = analyze_question(question, scope)
    records = fetch_hstt(analysis.scope)

    ranked: list[dict[str, Any]] = []

    for record in records:
        score, terms, reasons = score_record(record, analysis)
        if score > 0:
            ranked.append(
                {
                    **record,
                    "diem_phu_hop": score,
                    "tu_khoa_khop": terms,
                    "ly_do_xep_hang": reasons,
                }
            )

    ranked.sort(
        key=lambda item: (
            item["diem_phu_hop"],
            item["ngay_ke_hoach"] or "",
        ),
        reverse=True,
    )

    if analysis.intent == "latest":
        ranked.sort(
            key=lambda item: item["ngay_ke_hoach"] or "",
            reverse=True,
        )

    visible = ranked[:limit]

    return {
        "intent": analysis.intent,
        "scope": analysis.scope,
        "concept_key": analysis.concept_key,
        "concept_label": analysis.concept_label,
        "phrases": analysis.concept_phrases,
        "terms": analysis.required_terms,
        "date_terms": analysis.date_terms,
        "asks_color_advice": analysis.asks_color_advice,
        "results": visible,
        "total_matches": len(ranked),
        "all_records": records,
        "confidence": calculate_confidence(visible, analysis),
    }


def summarize_collection(
    records: list[dict[str, Any]],
) -> dict[str, Any]:
    from collections import Counter

    if not records:
        return {
            "total": 0,
            "games": [],
            "categories": [],
            "phases": [],
            "topics": [],
            "date_from": None,
            "date_to": None,
        }

    games = Counter(item["ten_tro_choi"] for item in records)
    categories = Counter(item["ten_danh_muc"] for item in records)
    phases = Counter(item["giai_doan_truyen_thong"] for item in records)
    topics = Counter(item["chu_de_chinh"] for item in records)

    dates = sorted(
        item["ngay_ke_hoach"]
        for item in records
        if item.get("ngay_ke_hoach")
    )

    return {
        "total": len(records),
        "games": games.most_common(5),
        "categories": categories.most_common(5),
        "phases": phases.most_common(5),
        "topics": topics.most_common(5),
        "date_from": dates[0] if dates else None,
        "date_to": dates[-1] if dates else None,
    }
