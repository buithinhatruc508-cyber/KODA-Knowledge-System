from __future__ import annotations

import html
from datetime import date

import pandas as pd
import plotly.express as px
import streamlit as st

from app.components.cards import render_panel_header
from app.components.header import render_page_header
from app.components.plan_styles import apply_plan_styles
from app.database import check_database_connection
from app.services.plan_service import (
    get_filter_options,
    get_item_detail,
    get_items_by_game,
    get_plan_date_range,
    get_plan_items,
    get_plan_statistics,
    get_plans,
)


def esc(value: object) -> str:
    return html.escape(str(value))


def kpi_card(
    icon: str,
    background: str,
    color: str,
    label: str,
    value: object,
    note: str,
) -> str:
    return (
        '<div class="plan-kpi-card">'
        f'<div class="plan-kpi-icon" style="background:{background};color:{color};">'
        f'{esc(icon)}</div>'
        '<div>'
        f'<div class="plan-kpi-label">{esc(label)}</div>'
        f'<div class="plan-kpi-value">{esc(value)}</div>'
        f'<div class="plan-kpi-note">{esc(note)}</div>'
        '</div>'
        '</div>'
    )


def format_date(value: str | None) -> str:
    if not value:
        return "—"
    try:
        return pd.to_datetime(value).strftime("%d/%m/%Y")
    except Exception:
        return value


def apply_chart_style(fig) -> None:
    fig.update_layout(
        height=265,
        margin=dict(l=8, r=8, t=8, b=8),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Roboto", color="#4B5870", size=10),
        hoverlabel=dict(bgcolor="#172033", font_color="#FFFFFF"),
        showlegend=False,
    )


if not check_database_connection():
    st.error("Không thể kết nối cơ sở dữ liệu KODA.")
    st.stop()

apply_plan_styles()

scope = st.session_state.get("selected_game_scope", "Toàn hệ thống")
stats = get_plan_statistics(scope)
min_date_raw, max_date_raw = get_plan_date_range(scope)
filter_options = get_filter_options(scope)
plans = get_plans(scope)
game_chart_data = pd.DataFrame(get_items_by_game(scope))

render_page_header(
    "Kế hoạch nội dung",
    "Quản lý Community Plan, tra cứu các mục nội dung và theo dõi luồng hình thành tri thức.",
    breadcrumb=f"KODA / Quản lý nội dung / {scope}",
)

normalized_rate = (
    round(stats["da_chuan_hoa"] / stats["muc_noi_dung"] * 100)
    if stats["muc_noi_dung"]
    else 0
)

linked_rate = (
    round(stats["da_lien_ket"] / stats["muc_noi_dung"] * 100)
    if stats["muc_noi_dung"]
    else 0
)

kpis = [
    ("▣", "#EAF2FF", "#2467D9", "Community Plan", stats["ke_hoach"], "Đang quản lý"),
    ("▤", "#E8F8F0", "#23B26D", "Mục nội dung", f'{stats["muc_noi_dung"]:,}', "Dữ liệu kế hoạch"),
    ("✓", "#DCFCE7", "#15803D", "Đã chuẩn hóa", f'{stats["da_chuan_hoa"]:,}', f"{normalized_rate}% tổng dữ liệu"),
    ("⇄", "#FEF3C7", "#B45309", "Đã liên kết", f'{stats["da_lien_ket"]:,}', f"{linked_rate}% tổng dữ liệu"),
]

st.markdown(
    '<div class="plan-kpi-grid">'
    + "".join(kpi_card(*item) for item in kpis)
    + '</div>',
    unsafe_allow_html=True,
)

with st.container(border=True):
    render_panel_header(
        "Bộ lọc dữ liệu",
        "Kết hợp tìm kiếm, thời gian, giai đoạn và trạng thái chuẩn hóa.",
    )

    filter_row_1 = st.columns([1.5, 1, 1, 1], gap="small")

    with filter_row_1[0]:
        search_text = st.text_input(
            "Tìm kiếm",
            placeholder="Mã mục, nội dung hoặc mốc OB...",
        )

    min_date = pd.to_datetime(min_date_raw).date() if min_date_raw else date.today()
    max_date = pd.to_datetime(max_date_raw).date() if max_date_raw else date.today()

    with filter_row_1[1]:
        start_date = st.date_input(
            "Từ ngày",
            value=min_date,
            min_value=min_date,
            max_value=max_date,
        )

    with filter_row_1[2]:
        end_date = st.date_input(
            "Đến ngày",
            value=max_date,
            min_value=min_date,
            max_value=max_date,
        )

    with filter_row_1[3]:
        phase = st.selectbox(
            "Giai đoạn truyền thông",
            ["Tất cả", *filter_options["giai_doan"]],
        )

    filter_row_2 = st.columns([1, 1, 2], gap="small")

    with filter_row_2[0]:
        activity = st.selectbox(
            "Nhóm hoạt động",
            ["Tất cả", *filter_options["nhom_hoat_dong"]],
        )

    with filter_row_2[1]:
        status = st.selectbox(
            "Trạng thái chuẩn hóa",
            ["Tất cả", *filter_options["trang_thai"]],
        )

    with filter_row_2[2]:
        st.caption(
            f"Phạm vi dữ liệu đang áp dụng: **{scope}**. "
            "Bộ lọc bên trái của hệ thống có hiệu lực trên toàn module."
        )

items = get_plan_items(
    scope,
    search_text=search_text,
    start_date=start_date.isoformat(),
    end_date=end_date.isoformat(),
    phase=phase,
    activity=activity,
    status=status,
    limit=1000,
)

items_df = pd.DataFrame(items)

top_left, top_right = st.columns([1, 1.1], gap="small")

with top_left:
    with st.container(border=True):
        render_panel_header(
            "Danh sách Community Plan",
            "Thông tin cấp kế hoạch được nhập từ file nguồn.",
        )

        plan_df = pd.DataFrame(plans)

        if plan_df.empty:
            st.info("Chưa có kế hoạch nội dung.")
        else:
            plan_df = plan_df.rename(
                columns={
                    "ma_ke_hoach": "Mã kế hoạch",
                    "ma_tro_choi": "Game",
                    "ten_ke_hoach": "Tên kế hoạch",
                    "tu_ngay": "Từ ngày",
                    "den_ngay": "Đến ngày",
                    "tong_so_muc": "Số mục",
                    "trang_thai_nhap": "Trạng thái",
                    "phien_ban_du_lieu": "Phiên bản",
                }
            )

            display_cols = [
                "Mã kế hoạch",
                "Game",
                "Tên kế hoạch",
                "Từ ngày",
                "Đến ngày",
                "Số mục",
                "Trạng thái",
            ]

            st.dataframe(
                plan_df[display_cols],
                use_container_width=True,
                hide_index=True,
                height=245,
            )

with top_right:
    with st.container(border=True):
        render_panel_header(
            "Phân bố mục nội dung theo trò chơi",
            "So sánh quy mô Community Plan giữa các game.",
        )

        if game_chart_data.empty:
            st.info("Chưa có dữ liệu biểu đồ.")
        else:
            fig = px.bar(
                game_chart_data,
                x="ma_tro_choi",
                y="tong_so",
                text="tong_so",
                color="ma_tro_choi",
                labels={
                    "ma_tro_choi": "",
                    "tong_so": "Số mục nội dung",
                },
                color_discrete_sequence=["#2467D9", "#7B5CF5"],
            )
            fig.update_traces(
                textposition="outside",
                cliponaxis=False,
            )
            apply_chart_style(fig)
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

with st.container(border=True):
    render_panel_header(
        "Danh sách mục nội dung",
        f"Đang hiển thị {len(items):,} bản ghi phù hợp với bộ lọc.",
    )

    if items_df.empty:
        st.info("Không tìm thấy mục nội dung phù hợp.")
        selected_item = None
    else:
        items_df["Đã tạo HSTT"] = items_df["da_tao_hstt"].map(
            {1: "Có", 0: "Không"}
        )

        items_df = items_df.rename(
            columns={
                "ma_muc_ke_hoach": "Mã mục",
                "ma_tro_choi": "Game",
                "ngay_ke_hoach": "Ngày",
                "thu_trong_tuan": "Thứ",
                "moc_ob": "Mốc OB",
                "giai_doan_truyen_thong": "Giai đoạn",
                "buoi": "Buổi",
                "khung_gio": "Khung giờ",
                "nhom_hoat_dong": "Nhóm hoạt động",
                "danh_muc_goi_y": "Danh mục gợi ý",
                "noi_dung_goc": "Nội dung",
                "trang_thai_chuan_hoa": "Chuẩn hóa",
                "trang_thai_lien_ket": "Liên kết",
            }
        )

        display_cols = [
            "Mã mục",
            "Game",
            "Ngày",
            "Mốc OB",
            "Buổi",
            "Nhóm hoạt động",
            "Danh mục gợi ý",
            "Chuẩn hóa",
            "Liên kết",
            "Đã tạo HSTT",
        ]

        st.dataframe(
            items_df[display_cols],
            use_container_width=True,
            hide_index=True,
            height=380,
        )

        selection_options = items_df["Mã mục"].tolist()

        selected_item = st.selectbox(
            "Chọn mục nội dung để xem chi tiết",
            options=selection_options,
            index=0,
        )

        csv_data = items_df[display_cols].to_csv(
            index=False,
        ).encode("utf-8-sig")

        st.download_button(
            "Xuất dữ liệu đang lọc",
            data=csv_data,
            file_name="community_plan_da_loc.csv",
            mime="text/csv",
            use_container_width=False,
        )

if selected_item:
    detail = get_item_detail(selected_item)

    if detail:
        with st.container(border=True):
            render_panel_header(
                "Chi tiết mục nội dung",
                "Thông tin nguồn, phân loại và trạng thái trong pipeline tri thức.",
            )

            detail_items = [
                ("Mã mục", detail["ma_muc_ke_hoach"]),
                ("Trò chơi", f'{detail["ma_tro_choi"]} — {detail["ten_tro_choi"]}'),
                ("Ngày kế hoạch", format_date(detail["ngay_ke_hoach"])),
                ("Thứ trong tuần", detail["thu_trong_tuan"]),
                ("Mốc OB", detail["moc_ob"]),
                ("Giai đoạn", detail["giai_doan_truyen_thong"]),
                ("Buổi", detail["buoi"]),
                ("Khung giờ", detail["khung_gio"]),
                ("Nhóm hoạt động", detail["nhom_hoat_dong"]),
                ("Danh mục gợi ý", detail["danh_muc_goi_y"]),
                ("Trạng thái chuẩn hóa", detail["trang_thai_chuan_hoa"]),
                ("Trạng thái liên kết", detail["trang_thai_lien_ket"]),
            ]

            detail_html = "".join(
                (
                    '<div class="plan-detail-item">'
                    f'<div class="plan-detail-label">{esc(label)}</div>'
                    f'<div class="plan-detail-value">{esc(value or "—")}</div>'
                    '</div>'
                )
                for label, value in detail_items
            )

            st.markdown(
                f'<div class="plan-detail-grid">{detail_html}</div>',
                unsafe_allow_html=True,
            )

            st.markdown(
                '<div class="plan-detail-label" style="margin-top:14px;">Nội dung gốc</div>'
                f'<div class="plan-content-box">{esc(detail["noi_dung_goc"])}</div>',
                unsafe_allow_html=True,
            )

            hstt_exists = bool(detail.get("ma_hstt"))
            verified = detail.get("trang_thai_xac_thuc") == "Đã xác thực"
            ckp_created = detail.get("trang_thai_ckp") == "Đã tạo"

            steps = [
                ("Community Plan", True, False),
                ("Chuẩn hóa", detail["trang_thai_chuan_hoa"] == "Đã chuẩn hóa", False),
                ("HSTT", hstt_exists, hstt_exists and not verified),
                ("Xác thực", verified, verified and not ckp_created),
                ("CKP", ckp_created, ckp_created),
            ]

            workflow_html = []

            for label, done, current in steps:
                class_name = "plan-step"
                if done:
                    class_name += " done"
                elif current:
                    class_name += " current"

                workflow_html.append(
                    f'<div class="{class_name}">{esc(label)}</div>'
                )

            st.markdown(
                '<div class="plan-detail-label" style="margin-top:15px;">Workflow tri thức</div>'
                f'<div class="plan-workflow">{"".join(workflow_html)}</div>',
                unsafe_allow_html=True,
            )
