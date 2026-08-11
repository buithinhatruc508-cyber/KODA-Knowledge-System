from __future__ import annotations

import pandas as pd
import streamlit as st

from app.components.cards import render_panel_header
from app.components.header import render_page_header
from app.components.kpi import KpiItem, render_kpi_grid
from app.services.ai_evaluation_service import (
    run_demo_evaluation,
    summarize_evaluation,
)


render_page_header(
    "Đánh giá AI Demo",
    "Kiểm thử nhanh các câu hỏi đại diện trước khi trình bày hệ thống.",
    breadcrumb="KODA / AI Assistant / Đánh giá Demo",
)

if st.button(
    "Chạy bộ kiểm thử AI",
    type="primary",
):
    with st.spinner(
        "Đang chạy các câu hỏi kiểm thử..."
    ):
        rows = run_demo_evaluation()

    st.session_state[
        "ai_evaluation_rows"
    ] = rows

rows = st.session_state.get(
    "ai_evaluation_rows",
    [],
)

if not rows:
    st.info(
        "Nhấn “Chạy bộ kiểm thử AI” để đánh giá "
        "5 câu hỏi demo đại diện."
    )
    st.stop()

summary = summarize_evaluation(rows)

render_kpi_grid(
    [
        KpiItem(
            "Tổng kiểm thử",
            summary["tong_kiem_thu"],
            "Câu hỏi đại diện",
            "◉",
            "#EAF2FF",
            "#2467D9",
        ),
        KpiItem(
            "Kiểm thử đạt",
            summary["dat"],
            f'{summary["ty_le_dat"]}% tổng kiểm thử',
            "✓",
            "#DCFCE7",
            "#15803D",
        ),
        KpiItem(
            "Confidence TB",
            f'{summary["confidence_trung_binh"]}%',
            "Độ mạnh truy xuất",
            "◇",
            "#F1EDFF",
            "#7B5CF5",
        ),
        KpiItem(
            "Phản hồi TB",
            f'{summary["phan_hoi_trung_binh"]} ms',
            "Xử lý cục bộ",
            "⌁",
            "#FEF3C7",
            "#B45309",
        ),
    ],
    columns=4,
)

with st.container(border=True):
    render_panel_header(
        "Kết quả kiểm thử",
        "Mỗi câu hỏi được kiểm tra phạm vi, nguồn và câu trả lời.",
    )

    dataframe = pd.DataFrame(rows)

    display_columns = [
        "Mã kiểm thử",
        "Nhóm",
        "Câu hỏi",
        "Phạm vi nhận diện",
        "Số nguồn",
        "Độ tin cậy",
        "Thời gian phản hồi (ms)",
        "Kết quả",
    ]

    st.dataframe(
        dataframe[display_columns],
        use_container_width=True,
        hide_index=True,
        height=300,
    )

with st.container(border=True):
    render_panel_header(
        "Chi tiết câu trả lời",
        "Dùng để kiểm tra nội dung trước khi demo với giảng viên.",
    )

    selected_code = st.selectbox(
        "Chọn mã kiểm thử",
        dataframe["Mã kiểm thử"].tolist(),
    )

    selected = next(
        row
        for row in rows
        if row["Mã kiểm thử"] == selected_code
    )

    st.markdown(
        f"**Câu hỏi:** {selected['Câu hỏi']}"
    )
    st.markdown(
        f"**Kết quả:** {selected['Kết quả']}"
    )
    st.markdown("**Câu trả lời AI:**")
    st.markdown(selected["Trả lời"])

csv_data = dataframe.to_csv(
    index=False,
).encode("utf-8-sig")

st.download_button(
    "Xuất báo cáo kiểm thử CSV",
    data=csv_data,
    file_name="koda_ai_demo_evaluation.csv",
    mime="text/csv",
)
