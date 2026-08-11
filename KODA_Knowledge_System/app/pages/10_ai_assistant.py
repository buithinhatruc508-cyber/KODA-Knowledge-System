from __future__ import annotations

import html
from uuid import uuid4

import pandas as pd
import streamlit as st

from app.components.ai_styles import apply_ai_styles
from app.components.cards import render_panel_header
from app.components.charts import render_bar_chart
from app.components.header import render_page_header
from app.components.kpi import KpiItem, render_kpi_grid
from app.database import check_database_connection
from app.services.ai_service import (
    answer_question,
    get_recent_ai_history,
    save_query_history,
)
from app.services.ai_analytics_service import (
    get_ai_game_breakdown,
    get_ai_query_breakdown,
    get_ai_statistics,
)


def esc(value: object) -> str:
    return html.escape(str(value))


def reset_chat() -> None:
    st.session_state["ai_messages"] = [
        {
            "role": "assistant",
            "content": (
                "Xin chào. Tôi là **KODA AI Assistant**. "
                "Tôi có thể tìm kiếm, đếm, giải thích và "
                "tóm tắt dữ liệu từ Kho Hồ sơ tri thức nội bộ."
            ),
            "sources": [],
            "follow_ups": [],
            "confidence": None,
        }
    ]
    st.session_state["ai_session_id"] = (
        f"SESSION-{uuid4().hex[:10].upper()}"
    )


def confidence_color(value: int) -> str:
    if value >= 75:
        return "#22B36D"
    if value >= 45:
        return "#F59E0B"
    return "#EF4444"


if not check_database_connection():
    st.error("Không thể kết nối cơ sở dữ liệu KODA.")
    st.stop()

apply_ai_styles()

scope = st.session_state.get(
    "selected_game_scope",
    "Toàn hệ thống",
)

if "ai_session_id" not in st.session_state:
    st.session_state["ai_session_id"] = (
        f"SESSION-{uuid4().hex[:10].upper()}"
    )

if "ai_messages" not in st.session_state:
    reset_chat()

render_page_header(
    "AI Assistant",
    "Trợ lý truy xuất tri thức có giải thích, chấm điểm tin cậy và thống kê hoạt động.",
    breadcrumb=f"KODA / AI Assistant / {scope}",
)

st.markdown(
    """
    <div class="koda-ai-hero">
        <div class="koda-ai-kicker">
            Enterprise Knowledge Assistant
        </div>
        <div class="koda-ai-title">
            Hỏi đáp tri thức nội bộ có nguồn và giải thích
        </div>
        <div class="koda-ai-description">
            Hệ thống nhận diện ý định, phạm vi trò chơi,
            mở rộng từ đồng nghĩa, xếp hạng nguồn và tính
            độ tin cậy truy xuất trước khi tạo câu trả lời.
        </div>
        <div class="koda-ai-note">
            Đây là bản AI chạy cục bộ. Confidence Score phản ánh
            độ mạnh của kết quả truy xuất, không phải xác suất đúng tuyệt đối.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

stats = get_ai_statistics()

render_kpi_grid(
    [
        KpiItem(
            "Tổng truy vấn",
            f'{stats["tong_truy_van"]:,}',
            "Đã lưu trong SQLite",
            "◉",
            "#EAF2FF",
            "#2467D9",
        ),
        KpiItem(
            "Tỷ lệ hoàn thành",
            f'{stats["ty_le_thanh_cong"]}%',
            "Truy vấn có kết quả",
            "✓",
            "#DCFCE7",
            "#15803D",
        ),
        KpiItem(
            "Phản hồi trung bình",
            f'{stats["phan_hoi_trung_binh"]} ms',
            "Xử lý cục bộ",
            "⌁",
            "#FEF3C7",
            "#B45309",
        ),
        KpiItem(
            "Kho tri thức",
            f'{stats["tong_hstt"]:,}',
            "Hồ sơ tri thức khả dụng",
            "◫",
            "#F1EDFF",
            "#7B5CF5",
        ),
    ],
    columns=4,
)

tabs = st.tabs(
    [
        "Hỏi đáp",
        "Phân tích AI",
        "Quy trình AI",
    ]
)

with tabs[0]:
    toolbar_left, toolbar_right = st.columns([4, 1])

    with toolbar_left:
        suggestions = [
            "Tóm tắt kế hoạch truyền thông của MG19",
            "Có bao nhiêu nội dung về mã quà tặng của MG17?",
            "Tìm nội dung mới nhất về cập nhật game",
            "Tìm bài liên quan đến máy chủ mới",
        ]

        suggestion_columns = st.columns(len(suggestions))

        selected_suggestion = None

        for column, suggestion in zip(
            suggestion_columns,
            suggestions,
        ):
            with column:
                if st.button(
                    suggestion,
                    key=f"ai3_suggestion_{suggestion}",
                    use_container_width=True,
                ):
                    selected_suggestion = suggestion

    with toolbar_right:
        if st.button(
            "Cuộc trò chuyện mới",
            use_container_width=True,
        ):
            reset_chat()
            st.rerun()

    chat_column, history_column = st.columns([2.2, 1])

    with chat_column:
        with st.container(border=True):
            render_panel_header(
                "Hội thoại",
                f"Phạm vi sidebar: {scope}. Tên game trong câu hỏi được ưu tiên.",
            )

            for message_index, message in enumerate(
                st.session_state["ai_messages"]
            ):
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])

                    confidence = message.get("confidence")

                    if confidence is not None:
                        color = confidence_color(confidence)

                        st.markdown(
                            (
                                '<div class="koda-ai-confidence">'
                                '<div class="koda-ai-confidence-label">'
                                '<span>Độ tin cậy truy xuất</span>'
                                f'<span>{confidence}%</span>'
                                '</div>'
                                '<div class="koda-ai-confidence-track">'
                                f'<div class="koda-ai-confidence-fill" '
                                f'style="width:{confidence}%;background:{color};"></div>'
                                '</div>'
                                '</div>'
                            ),
                            unsafe_allow_html=True,
                        )

                    sources = message.get("sources", [])

                    if sources:
                        with st.expander(
                            f"Nguồn tham chiếu ({len(sources)})",
                            expanded=False,
                        ):
                            for rank, source in enumerate(sources, start=1):
                                matched_terms = ", ".join(
                                    source.get("tu_khoa_khop", [])
                                )
                                reasons = "; ".join(
                                    source.get("ly_do_xep_hang", [])
                                )

                                st.markdown(
                                    (
                                        '<div class="koda-ai-source">'
                                        f'<div class="koda-ai-source-rank">#{rank}</div>'
                                        f'<div class="koda-ai-source-code">'
                                        f'{esc(source["ma_hstt"])} · '
                                        f'{esc(source["ma_tro_choi"])}'
                                        '</div>'
                                        f'<div class="koda-ai-source-title">'
                                        f'{esc(source["tieu_de_chuan_hoa"])}'
                                        '</div>'
                                        f'<div class="koda-ai-source-meta">'
                                        f'{esc(source["ngay_ke_hoach"])} · '
                                        f'{esc(source["ten_danh_muc"])} · '
                                        f'Điểm {esc(source.get("diem_phu_hop", "—"))}'
                                        '</div>'
                                        f'<div class="koda-ai-source-reason">'
                                        f'Từ khóa khớp: {esc(matched_terms or "Tổng hợp")}<br>'
                                        f'Lý do chọn: {esc(reasons or "Nguồn tổng hợp")}'
                                        '</div>'
                                        '</div>'
                                    ),
                                    unsafe_allow_html=True,
                                )

                    follow_ups = message.get("follow_ups", [])

                    if follow_ups:
                        follow_columns = st.columns(len(follow_ups))

                        for follow_index, (
                            follow_column,
                            follow_question,
                        ) in enumerate(zip(follow_columns, follow_ups)):
                            with follow_column:
                                if st.button(
                                    follow_question,
                                    key=f"ai3_follow_{message_index}_{follow_index}",
                                    use_container_width=True,
                                ):
                                    st.session_state[
                                        "pending_ai_question"
                                    ] = follow_question
                                    st.rerun()

            prompt = st.chat_input(
                "Nhập câu hỏi về MG17, MG19 hoặc Hồ sơ tri thức..."
            )

    with history_column:
        with st.container(border=True):
            render_panel_header(
                "Lịch sử truy vấn",
                "Các câu hỏi gần nhất lưu trong SQLite.",
            )

            history = get_recent_ai_history(12)

            if not history:
                st.caption("Chưa có lịch sử truy vấn.")
            else:
                for item in history:
                    st.markdown(
                        (
                            '<div class="koda-ai-history-row">'
                            f'<div class="koda-ai-history-question">'
                            f'{esc(item["cau_hoi"])}'
                            '</div>'
                            f'<div class="koda-ai-history-meta">'
                            f'{esc(item["thoi_diem_hoi"])} · '
                            f'{esc(item["loai_yeu_cau"])} · '
                            f'{esc(item["thoi_gian_phan_hoi_ms"] or 0)} ms'
                            '</div>'
                            '</div>'
                        ),
                        unsafe_allow_html=True,
                    )

    pending_question = st.session_state.pop(
        "pending_ai_question",
        None,
    )

    question = pending_question or selected_suggestion or prompt

    if question:
        st.session_state["ai_messages"].append(
            {
                "role": "user",
                "content": question,
                "sources": [],
                "follow_ups": [],
                "confidence": None,
            }
        )

        result = answer_question(question, scope)

        save_query_history(
            question=question,
            answer=result["answer"],
            sources=result["sources"],
            intent=result["intent"],
            elapsed_ms=result["elapsed_ms"],
            scope=result["detected_scope"],
            session_id=st.session_state["ai_session_id"],
        )

        st.session_state["ai_messages"].append(
            {
                "role": "assistant",
                "content": result["answer"],
                "sources": result["sources"],
                "follow_ups": result["follow_ups"],
                "confidence": result["confidence"],
            }
        )

        st.rerun()

with tabs[1]:
    left, right = st.columns(2)

    with left:
        with st.container(border=True):
            render_panel_header(
                "Truy vấn theo loại yêu cầu",
                "Phân bố lịch sử AI theo ý định xử lý.",
            )

            query_df = pd.DataFrame(
                get_ai_query_breakdown()
            )

            render_bar_chart(
                query_df,
                x="loai_yeu_cau",
                y="tong_so",
                text="tong_so",
                color="loai_yeu_cau",
                labels={
                    "loai_yeu_cau": "",
                    "tong_so": "Số truy vấn",
                },
                height=290,
            )

    with right:
        with st.container(border=True):
            render_panel_header(
                "Truy vấn theo phạm vi",
                "Số câu hỏi theo MG17, MG19 và toàn hệ thống.",
            )

            game_df = pd.DataFrame(
                get_ai_game_breakdown()
            )

            render_bar_chart(
                game_df,
                x="pham_vi",
                y="tong_so",
                text="tong_so",
                color="pham_vi",
                labels={
                    "pham_vi": "",
                    "tong_so": "Số truy vấn",
                },
                height=290,
            )

with tabs[2]:
    with st.container(border=True):
        render_panel_header(
            "Quy trình xử lý AI",
            "Luồng xử lý từ câu hỏi người dùng đến bằng chứng và lịch sử.",
        )

        st.markdown(
            """
            **1. Nhận câu hỏi**  
            Người dùng nhập câu hỏi tiếng Việt.

            **2. Nhận diện ý định**  
            Hệ thống phân loại câu hỏi thành tìm kiếm, thống kê, tóm tắt hoặc nội dung mới nhất.

            **3. Nhận diện phạm vi**  
            Nếu câu hỏi có MG17, MG19 hoặc tên game, phạm vi này được ưu tiên hơn bộ lọc sidebar.

            **4. Mở rộng từ khóa**  
            Từ đồng nghĩa như giftcode, mã quà tặng, code hoặc server, máy chủ được mở rộng.

            **5. Truy xuất và xếp hạng**  
            HSTT được chấm điểm theo tiêu đề, chủ đề, từ khóa, danh mục, tóm tắt và nội dung gốc.

            **6. Tính Confidence Score**  
            Điểm tin cậy dựa trên điểm nguồn tốt nhất, số từ khóa khớp và số lượng nguồn.

            **7. Sinh câu trả lời có nguồn**  
            Kết quả được tổng hợp kèm mã HSTT, điểm phù hợp và lý do lựa chọn.

            **8. Lưu lịch sử**  
            Câu hỏi, câu trả lời, nguồn và thời gian phản hồi được ghi vào SQLite.
            """
        )
