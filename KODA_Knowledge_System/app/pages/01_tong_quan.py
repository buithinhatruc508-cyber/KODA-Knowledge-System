from __future__ import annotations

import html

import pandas as pd
import plotly.express as px
import streamlit as st

from app.components.dashboard_styles import apply_dashboard_styles
from app.components.header import render_page_header
from app.components.cards import render_panel_header
from app.database import check_database_connection
from app.services.dashboard_service import (
    get_dashboard_category_summary,
    get_dashboard_content_by_month,
    get_dashboard_game_statistics,
    get_dashboard_progress,
    get_dashboard_recent_hstt,
    get_dashboard_statistics,
)


def esc(value: object) -> str:
    return html.escape(str(value))


def metric_card(
    icon: str,
    background: str,
    color: str,
    label: str,
    value: object,
    note: str,
) -> str:
    return (
        '<div class="dashboard-metric-card">'
        f'<div class="dashboard-metric-icon" '
        f'style="background:{background};color:{color};">{esc(icon)}</div>'
        '<div>'
        f'<div class="dashboard-metric-label">{esc(label)}</div>'
        f'<div class="dashboard-metric-value">{esc(value)}</div>'
        f'<div class="dashboard-metric-note">{esc(note)}</div>'
        '</div>'
        '</div>'
    )


def apply_chart_style(fig, height: int = 280) -> None:
    fig.update_layout(
        height=height,
        margin=dict(l=8, r=18, t=8, b=18),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Roboto",
            color="#334155",
            size=12,
        ),
        hoverlabel=dict(
            bgcolor="#172033",
            font_color="#FFFFFF",
        ),
        showlegend=False,
    )

    fig.update_xaxes(
        tickfont=dict(
            family="Roboto",
            color="#334155",
            size=11,
        ),
        title_font=dict(
            family="Roboto",
            color="#475569",
            size=11,
        ),
        linecolor="#CBD5E1",
        gridcolor="#E2E8F0",
        zeroline=False,
    )

    fig.update_yaxes(
        tickfont=dict(
            family="Roboto",
            color="#334155",
            size=11,
        ),
        title_font=dict(
            family="Roboto",
            color="#475569",
            size=11,
        ),
        linecolor="#CBD5E1",
        gridcolor="#E2E8F0",
        zeroline=False,
    )
    fig.update_layout(
        height=height,
        margin=dict(l=8, r=8, t=8, b=8),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Roboto",
            color="#4B5870",
            size=10,
        ),
        hoverlabel=dict(
            bgcolor="#172033",
            font_color="#FFFFFF",
        ),
        showlegend=False,
    )


if not check_database_connection():
    st.error("Không thể kết nối cơ sở dữ liệu KODA.")
    st.stop()

apply_dashboard_styles()

scope = st.session_state.get("selected_game_scope", "Toàn hệ thống")

statistics = get_dashboard_statistics(scope)
game_statistics = get_dashboard_game_statistics(scope)
category_df = pd.DataFrame(get_dashboard_category_summary(scope))
month_df = pd.DataFrame(get_dashboard_content_by_month(scope))
recent_df = pd.DataFrame(get_dashboard_recent_hstt(scope, 8))
progress = get_dashboard_progress(scope)

render_page_header(
    "Tổng quan hệ thống",
    "Theo dõi quy mô dữ liệu, xu hướng nội dung và tiến độ xây dựng Kho tri thức KODA.",
    breadcrumb=f"KODA / {scope}",
)

metrics = [
    ("🎮", "#EAF2FF", "#2467D9", "Trò chơi", statistics["tro_choi"], "Đang quản lý"),
    ("▣", "#FFF3E4", "#F49A26", "Kế hoạch", statistics["ke_hoach_noi_dung"], "Community Plan"),
    ("▤", "#E8F8F0", "#23B26D", "Mục nội dung", f'{statistics["muc_ke_hoach_noi_dung"]:,}', "Đã chuẩn hóa"),
    ("▧", "#F1EDFF", "#7B5CF5", "Tài nguyên", f'{statistics["tai_nguyen_truyen_thong"]:,}', "Ảnh đã đăng"),
    ("◫", "#EAF2FF", "#2467D9", "Hồ sơ tri thức", f'{statistics["ho_so_tri_thuc_noi_dung"]:,}', "Đang xử lý"),
    ("◇", "#FFEDF0", "#ED5364", "CKP", statistics["goi_tri_thuc_noi_dung"], "Chờ xác thực"),
]

st.markdown(
    '<div class="dashboard-metric-grid">'
    + "".join(metric_card(*item) for item in metrics)
    + "</div>",
    unsafe_allow_html=True,
)

chart_left, chart_right = st.columns([1, 1.25], gap="small")

with chart_left:
    with st.container(border=True):
        render_panel_header(
            "Phân bố hồ sơ tri thức theo danh mục",
            "Các danh mục có số lượng HSTT lớn nhất.",
        )

        if category_df.empty:
            st.info("Chưa có dữ liệu danh mục.")
        else:
            category_df = category_df.sort_values(
                "tong_hstt",
                ascending=True,
            )

            fig = px.bar(
                category_df,
                x="tong_hstt",
                y="ten_danh_muc",
                orientation="h",
                text="tong_hstt",
                labels={
                    "tong_hstt": "Số hồ sơ tri thức",
                    "ten_danh_muc": "",
                },
            )
            fig.update_traces(
                marker_color="#5B86E5",
                textposition="outside",
                cliponaxis=False,
            )
            apply_chart_style(fig, 285)
            fig.update_xaxes(
                gridcolor="#EDF0F5",
                zeroline=False,
            )
            fig.update_yaxes(showgrid=False)

            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displayModeBar": False},
            )

with chart_right:
    with st.container(border=True):
        render_panel_header(
            "Xu hướng hồ sơ tri thức theo thời gian",
            "Số lượng HSTT theo tháng kế hoạch.",
        )

        if month_df.empty:
            st.info("Chưa có dữ liệu thời gian.")
        else:
            fig = px.area(
                month_df,
                x="thang",
                y="tong_hstt",
                markers=True,
                labels={
                    "thang": "",
                    "tong_hstt": "Số HSTT",
                },
            )
            fig.update_traces(
                line=dict(
                    color="#2467D9",
                    width=2.5,
                ),
                marker=dict(
                    color="#2467D9",
                    size=7,
                ),
                fillcolor="rgba(36,103,217,0.16)",
            )
            apply_chart_style(fig, 285)
            fig.update_xaxes(showgrid=False)
            fig.update_yaxes(
                gridcolor="#EDF0F5",
                zeroline=False,
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displayModeBar": False},
            )

bottom_left, bottom_right = st.columns([1, 1.25], gap="small")

with bottom_left:
    with st.container(border=True):
        render_panel_header(
            "Thống kê theo trò chơi",
            "Quy mô nội dung, tài nguyên và HSTT.",
        )

        game_cards: list[str] = []

        for game in game_statistics:
            game_cards.append(
                (
                    '<div class="dashboard-game-card">'
                    '<div class="dashboard-game-head">'
                    f'<div class="dashboard-game-avatar">{esc(game["ma_tro_choi"][-2:])}</div>'
                    '<div>'
                    f'<div class="dashboard-game-code">{esc(game["ma_tro_choi"])}</div>'
                    f'<div class="dashboard-game-name">{esc(game["ten_tro_choi"])}</div>'
                    '</div>'
                    '</div>'
                    '<div class="dashboard-game-body">'
                    '<div class="dashboard-game-stat">'
                    '<div class="dashboard-game-stat-label">Mục nội dung</div>'
                    f'<div class="dashboard-game-stat-value">{game["tong_muc_ke_hoach"]:,}</div>'
                    '</div>'
                    '<div class="dashboard-game-stat">'
                    '<div class="dashboard-game-stat-label">Tài nguyên</div>'
                    f'<div class="dashboard-game-stat-value">{game["tong_tai_nguyen"]:,}</div>'
                    '</div>'
                    '<div class="dashboard-game-stat">'
                    '<div class="dashboard-game-stat-label">Hồ sơ tri thức</div>'
                    f'<div class="dashboard-game-stat-value">{game["tong_hstt"]:,}</div>'
                    '</div>'
                    '</div>'
                    '</div>'
                )
            )

        grid_columns = 1 if len(game_statistics) == 1 else 2
        st.markdown(
            f'<div class="dashboard-game-grid" '
            f'style="grid-template-columns:repeat({grid_columns},minmax(0,1fr));">'
            + "".join(game_cards)
            + "</div>",
            unsafe_allow_html=True,
        )

with bottom_right:
    with st.container(border=True):
        render_panel_header(
            "Tiến độ xây dựng Kho tri thức",
            "Theo dõi các giai đoạn từ dữ liệu nguồn đến CKP.",
        )

        total = max(progress["total"], 1)
        progress_items = [
            (
                "Dữ liệu Community Plan đã chuẩn hóa",
                statistics["muc_ke_hoach_noi_dung"],
                statistics["muc_ke_hoach_noi_dung"],
            ),
            (
                "Hồ sơ tri thức đã hình thành",
                progress["total"],
                total,
            ),
            (
                "Hồ sơ đã liên kết tài nguyên",
                progress["linked"],
                total,
            ),
            (
                "Hồ sơ đã được xác thực",
                progress["verified"],
                total,
            ),
            (
                "Gói tri thức CKP đã tạo",
                progress["ckp"],
                total,
            ),
        ]

        rows = []

        for name, current, total_value in progress_items:
            percentage = (
                round(current / total_value * 100)
                if total_value
                else 0
            )
            fill_color = (
                "#22B36D"
                if percentage == 100
                else "#3478F6"
            )

            rows.append(
                (
                    '<div class="dashboard-progress-row">'
                    f'<div class="dashboard-progress-name">{esc(name)}</div>'
                    '<div class="dashboard-progress-track">'
                    f'<div class="dashboard-progress-fill" '
                    f'style="width:{percentage}%;background:{fill_color};"></div>'
                    '</div>'
                    f'<div class="dashboard-progress-percent">{percentage}%</div>'
                    f'<div class="dashboard-progress-count">{current:,}/{total_value:,}</div>'
                    '</div>'
                )
            )

        st.markdown(
            "".join(rows),
            unsafe_allow_html=True,
        )

with st.container(border=True):
    render_panel_header(
        "Hồ sơ tri thức gần nhất",
        "Các HSTT có ngày kế hoạch mới nhất trong phạm vi đang chọn.",
    )

    if recent_df.empty:
        st.info("Chưa có Hồ sơ tri thức.")
    else:
        recent_df = recent_df.rename(
            columns={
                "ma_hstt": "Mã HSTT",
                "ma_tro_choi": "Game",
                "ngay_ke_hoach": "Ngày kế hoạch",
                "tieu_de_chuan_hoa": "Tiêu đề",
                "chu_de_chinh": "Chủ đề",
                "ten_danh_muc": "Danh mục",
                "trang_thai_ho_so": "Trạng thái hồ sơ",
                "trang_thai_xac_thuc": "Xác thực",
            }
        )

        display_columns = [
            "Mã HSTT",
            "Game",
            "Ngày kế hoạch",
            "Tiêu đề",
            "Chủ đề",
            "Danh mục",
            "Trạng thái hồ sơ",
            "Xác thực",
        ]

        st.dataframe(
            recent_df[display_columns],
            use_container_width=True,
            hide_index=True,
            height=290,
        )
