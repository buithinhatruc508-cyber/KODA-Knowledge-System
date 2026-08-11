from __future__ import annotations

import json
from datetime import datetime
from typing import Any
from uuid import uuid4

from app.database import database_connection
from app.services.retrieval_service import retrieve, summarize_collection


def _format_pairs(pairs: list[tuple[str, int]]) -> str:
    if not pairs:
        return "Chưa có dữ liệu"
    return ", ".join(f"{name} ({count})" for name, count in pairs)


def _topic_name(retrieval: dict[str, Any]) -> str:
    if retrieval.get("concept_label"):
        topic = str(retrieval["concept_label"])
    elif retrieval.get("terms"):
        topic = ", ".join(retrieval["terms"])
    else:
        topic = "nội dung được hỏi"

    if retrieval.get("date_terms"):
        topic += " " + " ".join(retrieval["date_terms"])

    return topic


def _answer_summary(retrieval: dict[str, Any]) -> str:
    summary = summarize_collection(retrieval["all_records"])

    if summary["total"] == 0:
        return "Kho tri thức hiện chưa có dữ liệu phù hợp."

    date_text = "chưa xác định"
    if summary["date_from"] and summary["date_to"]:
        date_text = f"{summary['date_from']} đến {summary['date_to']}"

    return (
        f"Trong phạm vi **{retrieval['scope']}**, hệ thống có "
        f"**{summary['total']:,} Hồ sơ tri thức** từ **{date_text}**.\n\n"
        f"- Trò chơi: {_format_pairs(summary['games'])}.\n"
        f"- Danh mục nổi bật: {_format_pairs(summary['categories'])}.\n"
        f"- Giai đoạn truyền thông: {_format_pairs(summary['phases'])}.\n"
        f"- Chủ đề nổi bật: {_format_pairs(summary['topics'])}."
    )


def _answer_count(retrieval: dict[str, Any]) -> str:
    total = int(retrieval["total_matches"])
    topic = _topic_name(retrieval)

    if total == 0:
        return (
            f"Trong phạm vi **{retrieval['scope']}**, tôi chưa tìm thấy "
            f"Hồ sơ tri thức nào khớp trực tiếp với **{topic}**."
        )

    return (
        f"Trong phạm vi **{retrieval['scope']}**, tôi tìm thấy "
        f"**{total:,} Hồ sơ tri thức** khớp trực tiếp với "
        f"**{topic}**.\n\n"
        "Kết quả chỉ bao gồm các bản ghi thỏa điều kiện cụ thể của câu hỏi, "
        "không đếm toàn bộ dữ liệu cùng danh mục rộng."
    )


def _answer_recommendation(retrieval: dict[str, Any]) -> str:
    results = retrieval["results"]
    topic = _topic_name(retrieval)

    if not results:
        return (
            f"Kho tri thức KODA **không có đủ bằng chứng trực tiếp** để kết luận "
            f"màu sắc nào phù hợp với **{topic}**.\n\n"
            "Các Hồ sơ tri thức hiện có chủ yếu mô tả kế hoạch và nội dung đăng, "
            "không chứa quy chuẩn màu hoặc đánh giá thiết kế. Vì vậy hệ thống "
            "không nên tự suy đoán một màu cụ thể.\n\n"
            "Để trả lời đáng tin cậy, cần bổ sung guideline thương hiệu, "
            "key visual hoặc các thiết kế đã được duyệt cho sự kiện này."
        )

    return (
        f"Tôi tìm thấy **{len(results)} nguồn** có đề cập trực tiếp đến màu sắc "
        f"và **{topic}**. Tuy nhiên đây chỉ là bằng chứng nội bộ, không phải "
        "quy chuẩn thiết kế chính thức. Hãy mở nguồn tham chiếu để kiểm tra "
        "trước khi quyết định."
    )


def _answer_search(
    question: str,
    retrieval: dict[str, Any],
) -> str:
    results = retrieval["results"]
    total = int(retrieval["total_matches"])
    topic = _topic_name(retrieval)

    if not results:
        return (
            f"Tôi chưa tìm thấy Hồ sơ tri thức khớp trực tiếp với "
            f"**{topic}** trong phạm vi **{retrieval['scope']}**.\n\n"
            "Hệ thống không mở rộng sang toàn bộ danh mục rộng để tránh "
            "trả về các kết quả không liên quan."
        )

    examples = "\n".join(
        f"- **{item['ma_hstt']}** — {item['tieu_de_chuan_hoa']} "
        f"({item['ma_tro_choi']}, {item['ngay_ke_hoach']})"
        for item in results[:5]
    )

    return (
        f"Tôi tìm thấy **{total:,} kết quả khớp trực tiếp** với "
        f"**{topic}** trong phạm vi **{retrieval['scope']}**.\n\n"
        f"**Các kết quả phù hợp nhất:**\n{examples}"
    )


def build_follow_up_questions(
    retrieval: dict[str, Any],
) -> list[str]:
    results = retrieval["results"]

    if not results:
        return [
            "Tóm tắt kế hoạch truyền thông của MG17",
            "Tóm tắt kế hoạch truyền thông của MG19",
            "Tìm các nội dung về cập nhật game",
        ]

    first = results[0]
    questions: list[str] = []

    if first.get("ten_danh_muc"):
        questions.append(
            f"Có bao nhiêu nội dung thuộc danh mục {first['ten_danh_muc']}?"
        )

    if first.get("chu_de_chinh"):
        questions.append(
            f"Tìm thêm các nội dung cùng chủ đề {first['chu_de_chinh']}"
        )

    if first.get("ma_tro_choi"):
        questions.append(
            f"Tóm tắt kế hoạch truyền thông của {first['ma_tro_choi']}"
        )

    return questions[:3]


def answer_question(
    question: str,
    scope: str = "Toàn hệ thống",
) -> dict[str, Any]:
    started_at = datetime.now()
    retrieval = retrieve(question, scope, limit=10)

    if retrieval["intent"] == "summary":
        answer = _answer_summary(retrieval)
        sources = retrieval["all_records"][:10]
        intent_label = "Tóm tắt nội dung"
    elif retrieval["intent"] == "count":
        answer = _answer_count(retrieval)
        sources = retrieval["results"]
        intent_label = "Phân tích dữ liệu"
    elif retrieval["intent"] == "recommendation":
        answer = _answer_recommendation(retrieval)
        sources = retrieval["results"]
        intent_label = "Khuyến nghị có kiểm soát"
    else:
        answer = _answer_search(question, retrieval)
        sources = retrieval["results"]
        intent_label = "Hỏi đáp tri thức"

    elapsed_ms = int(
        (datetime.now() - started_at).total_seconds() * 1000
    )

    return {
        "answer": answer,
        "sources": sources,
        "intent": intent_label,
        "elapsed_ms": elapsed_ms,
        "has_sources": bool(sources),
        "detected_scope": retrieval["scope"],
        "terms": retrieval["terms"],
        "concept_label": retrieval["concept_label"],
        "confidence": retrieval["confidence"],
        "follow_ups": build_follow_up_questions(retrieval),
    }


def ensure_demo_user() -> str:
    user_code = "USER-AI-DEMO"

    with database_connection() as connection:
        connection.execute(
            """
            INSERT OR IGNORE INTO nguoi_dung
            (
                ma_nguoi_dung,
                ten_dang_nhap,
                mat_khau_bam,
                ho_ten,
                bo_phan,
                chuc_danh,
                trang_thai_tai_khoan
            )
            VALUES (
                ?,
                'ai_demo',
                'DEMO_NOT_FOR_PRODUCTION',
                'Người dùng Demo AI',
                'Marketing',
                'Demo hệ thống',
                'Đang hoạt động'
            )
            """,
            (user_code,),
        )

    return user_code


def save_query_history(
    *,
    question: str,
    answer: str,
    sources: list[dict[str, Any]],
    intent: str,
    elapsed_ms: int,
    scope: str,
    session_id: str,
) -> str:
    query_id = f"AIQ-{uuid4().hex[:12].upper()}"
    user_code = ensure_demo_user()

    source_codes = [
        item["ma_hstt"]
        for item in sources
        if item.get("ma_hstt")
    ]

    evidence = [
        {
            "ma_hstt": item.get("ma_hstt"),
            "game": item.get("ma_tro_choi"),
            "ngay": item.get("ngay_ke_hoach"),
            "danh_muc": item.get("ten_danh_muc"),
            "diem": item.get("diem_phu_hop"),
        }
        for item in sources
    ]

    game_scope = scope if scope in {"MG17", "MG19"} else None

    with database_connection() as connection:
        connection.execute(
            """
            INSERT INTO lich_su_truy_van_ai
            (
                ma_truy_van,
                ma_nguoi_dung,
                ma_phien_hoi_thoai,
                cau_hoi,
                loai_yeu_cau,
                pham_vi_tro_choi,
                cau_tra_loi,
                danh_sach_ckp_truy_xuat,
                danh_sach_bang_chung,
                co_nguon_tham_chieu,
                trang_thai_xu_ly,
                thoi_gian_phan_hoi_ms,
                thoi_diem_hoan_tat,
                ghi_chu_he_thong
            )
            VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                CURRENT_TIMESTAMP, ?
            )
            """,
            (
                query_id,
                user_code,
                session_id,
                question,
                intent,
                game_scope,
                answer,
                json.dumps(source_codes, ensure_ascii=False),
                json.dumps(evidence, ensure_ascii=False),
                1 if sources else 0,
                "Hoàn thành" if sources else "Không tìm thấy tri thức",
                elapsed_ms,
                (
                    "AI demo v3: strict retrieval, generic concept guard "
                    "và khuyến nghị có kiểm soát."
                ),
            ),
        )

    return query_id


def get_recent_ai_history(
    limit: int = 10,
) -> list[dict[str, Any]]:
    with database_connection() as connection:
        rows = connection.execute(
            """
            SELECT
                ma_truy_van,
                cau_hoi,
                loai_yeu_cau,
                pham_vi_tro_choi,
                trang_thai_xu_ly,
                thoi_diem_hoi,
                thoi_gian_phan_hoi_ms
            FROM lich_su_truy_van_ai
            ORDER BY thoi_diem_hoi DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    return [dict(row) for row in rows]
