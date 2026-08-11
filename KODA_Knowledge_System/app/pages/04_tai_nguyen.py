from __future__ import annotations

import pandas as pd
import streamlit as st

from app.components.charts import render_bar_chart
from app.components.detail import render_detail_grid, render_text_block
from app.components.filters import (
    render_filter_summary,
    render_search_filter,
    render_select_filter,
)
from app.components.header import render_page_header
from app.components.kpi import KpiItem, render_kpi_grid
from app.components.table import prepare_csv_download, render_data_table
from app.components.workflow import WorkflowStep, render_workflow
from app.components.cards import render_panel_header
from app.database import check_database_connection
from app.services.resource_service import (
    get_resource_by_format,
    get_resource_by_ratio,
    get_resource_detail,
    get_resource_filter_options,
    get_resource_statistics,
    get_resources,
)


def format_size(value: float) -> str:
    if value >= 1024:
        return f"{value / 1024:.2f} GB"
    return f"{value:.2f} MB"


if not check_database_connection():
    st.error("Không thể kết nối cơ sở dữ liệu KODA.")
    st.stop()

scope = st.session_state.get("selected_game_scope", "Toàn hệ thống")
statistics = get_resource_statistics(scope)
filter_options = get_resource_filter_options(scope)

render_page_header(
    "Tài nguyên truyền thông",
    "Quản lý metadata, thông số kỹ thuật và trạng thái liên kết của kho hình ảnh đã đăng.",
    breadcrumb=f"KODA / Quản lý nội dung / {scope}",
)

published_rate = (
    round(statistics["da_dang"] / statistics["tong_tai_nguyen"] * 100)
    if statistics["tong_tai_nguyen"]
    else 0
)

metadata_rate = (
    round(statistics["da_co_metadata"] / statistics["tong_tai_nguyen"] * 100)
    if statistics["tong_tai_nguyen"]
    else 0
)

render_kpi_grid(
    [
        KpiItem(
            "Tổng tài nguyên",
            f'{statistics["tong_tai_nguyen"]:,}',
            "Ảnh PNG, JPG và JPEG",
            "▧",
            "#EAF2FF",
            "#2467D9",
        ),
        KpiItem(
            "Đã đăng",
            f'{statistics["da_dang"]:,}',
            f"{published_rate}% tổng tài nguyên",
            "✓",
            "#DCFCE7",
            "#15803D",
        ),
        KpiItem(
            "Đã có metadata",
            f'{statistics["da_co_metadata"]:,}',
            f"{metadata_rate}% tổng tài nguyên",
            "◫",
            "#F1EDFF",
            "#7B5CF5",
        ),
        KpiItem(
            "Đã liên kết HSTT",
            f'{statistics["da_lien_ket"]:,}',
            "Liên kết đã xác nhận",
            "⇄",
            "#FEF3C7",
            "#B45309",
        ),
        KpiItem(
            "Tổng dung lượng",
            format_size(float(statistics["tong_dung_luong_mb"])),
            "Dung lượng metadata",
            "◉",
            "#FFEDF0",
            "#ED5364",
        ),
    ],
    columns=5,
)

with st.container(border=True):
    render_panel_header(
        "Bộ lọc tài nguyên",
        "Tìm kiếm theo tên file, định dạng, tỷ lệ ảnh, metadata và trạng thái liên kết.",
    )

    row_1 = st.columns([1.6, 1, 1, 1], gap="small")

    with row_1[0]:
        search_text = render_search_filter(
            "Tìm kiếm",
            key="resource_search",
            placeholder="Mã tài nguyên, tên file hoặc đường dẫn...",
        )

    with row_1[1]:
        file_format = render_select_filter(
            "Định dạng",
            filter_options["dinh_dang"],
            key="resource_format",
        )

    with row_1[2]:
        aspect_ratio = render_select_filter(
            "Tỷ lệ ảnh",
            filter_options["ty_le_anh"],
            key="resource_ratio",
        )

    with row_1[3]:
        resource_type = render_select_filter(
            "Loại tài nguyên",
            filter_options["loai_tai_nguyen"],
            key="resource_type",
        )

    row_2 = st.columns(4, gap="small")

    with row_2[0]:
        metadata_status = render_select_filter(
            "Trạng thái metadata",
            filter_options["trang_thai_metadata"],
            key="resource_metadata_status",
        )

    with row_2[1]:
        link_status = render_select_filter(
            "Trạng thái liên kết",
            filter_options["trang_thai_lien_ket"],
            key="resource_link_status",
        )

    with row_2[2]:
        published_status = render_select_filter(
            "Trạng thái đăng",
            ["Tất cả", "Đã đăng", "Chưa đăng"],
            key="resource_published_status",
            include_all=False,
        )

    with row_2[3]:
        min_width = st.number_input(
            "Chiều rộng tối thiểu",
            min_value=0,
            value=0,
            step=100,
            key="resource_min_width",
        )

    row_3 = st.columns([1, 3], gap="small")

    with row_3[0]:
        min_height = st.number_input(
            "Chiều cao tối thiểu",
            min_value=0,
            value=0,
            step=100,
            key="resource_min_height",
        )

    with row_3[1]:
        st.caption(
            "Lưu ý: database hiện chỉ lưu metadata và đường dẫn tương đối. "
            "Ảnh gốc cần được đặt đúng cấu trúc thư mục để hiển thị thumbnail."
        )

resources = get_resources(
    scope,
    search_text=search_text,
    file_format=file_format,
    aspect_ratio=aspect_ratio,
    resource_type=resource_type,
    metadata_status=metadata_status,
    link_status=link_status,
    published_status=published_status,
    min_width=int(min_width),
    min_height=int(min_height),
)

resource_df = pd.DataFrame(resources)

render_filter_summary(
    total_records=len(resource_df),
    scope=scope,
    extra_text="Kho tài nguyên truyền thông",
)

chart_left, chart_right = st.columns(2, gap="small")

with chart_left:
    with st.container(border=True):
        render_panel_header(
            "Phân bố theo định dạng",
            "Số lượng tài nguyên PNG, JPG và JPEG.",
        )

        format_df = pd.DataFrame(get_resource_by_format(scope))

        render_bar_chart(
            format_df,
            x="dinh_dang",
            y="tong_so",
            text="tong_so",
            color="dinh_dang",
            labels={
                "dinh_dang": "Định dạng",
                "tong_so": "Số tài nguyên",
            },
            height=285,
        )

with chart_right:
    with st.container(border=True):
        render_panel_header(
            "Tỷ lệ ảnh phổ biến",
            "Các tỷ lệ kích thước xuất hiện nhiều nhất.",
        )

        ratio_df = pd.DataFrame(get_resource_by_ratio(scope))

        if not ratio_df.empty:
            ratio_df = ratio_df.sort_values("tong_so", ascending=True)

        render_bar_chart(
            ratio_df,
            x="tong_so",
            y="ty_le_anh",
            orientation="h",
            text="tong_so",
            labels={
                "tong_so": "Số tài nguyên",
                "ty_le_anh": "",
            },
            height=285,
            color_sequence=["#7B5CF5"],
        )

with st.container(border=True):
    render_panel_header(
        "Danh sách tài nguyên",
        f"Hiển thị {len(resource_df):,} tài nguyên phù hợp với bộ lọc.",
    )

    if resource_df.empty:
        st.info("Không tìm thấy tài nguyên phù hợp.")
        selected_resource = None
    else:
        table_df = resource_df.copy()

        table_df["Đã đăng"] = table_df["da_dang"].map({1: "Có", 0: "Không"})
        table_df["Kích thước"] = (
            table_df["chieu_rong_px"].astype(str)
            + " × "
            + table_df["chieu_cao_px"].astype(str)
        )
        table_df["Dung lượng"] = table_df["dung_luong_mb"].map(
            lambda value: f"{float(value):.2f} MB"
        )

        table_df = table_df.rename(
            columns={
                "ma_tai_nguyen": "Mã tài nguyên",
                "ma_tro_choi": "Game",
                "ten_tep_goc": "Tên file",
                "dinh_dang": "Định dạng",
                "ty_le_anh": "Tỷ lệ ảnh",
                "loai_tai_nguyen": "Loại tài nguyên",
                "trang_thai_sieu_du_lieu": "Metadata",
                "trang_thai_lien_ket": "Liên kết",
                "so_lien_ket_hstt": "Số HSTT",
                "so_lien_ket_ckp": "Số CKP",
            }
        )

        display_columns = [
            "Mã tài nguyên",
            "Game",
            "Tên file",
            "Định dạng",
            "Kích thước",
            "Tỷ lệ ảnh",
            "Dung lượng",
            "Loại tài nguyên",
            "Đã đăng",
            "Metadata",
            "Liên kết",
            "Số HSTT",
            "Số CKP",
        ]

        render_data_table(
            table_df,
            columns=display_columns,
            height=430,
        )

        action_left, action_right = st.columns([2, 1], gap="small")

        with action_left:
            selected_resource = st.selectbox(
                "Chọn tài nguyên để xem chi tiết",
                options=table_df["Mã tài nguyên"].tolist(),
                key="selected_resource",
            )

        with action_right:
            csv_data = prepare_csv_download(
                table_df,
                columns=display_columns,
            )

            st.download_button(
                "Xuất CSV",
                data=csv_data,
                file_name="tai_nguyen_da_loc.csv",
                mime="text/csv",
                use_container_width=True,
            )

if selected_resource:
    detail = get_resource_detail(selected_resource)

    if detail:
        with st.container(border=True):
            render_panel_header(
                "Chi tiết tài nguyên",
                "Metadata kỹ thuật, nguồn dữ liệu và trạng thái sử dụng.",
            )

            render_detail_grid(
                [
                    ("Mã tài nguyên", detail["ma_tai_nguyen"]),
                    (
                        "Trò chơi",
                        f'{detail["ma_tro_choi"]} — {detail["ten_tro_choi"]}',
                    ),
                    ("Tên file", detail["ten_tep_goc"]),
                    ("Định dạng", detail["dinh_dang"]),
                    (
                        "Kích thước",
                        f'{detail["chieu_rong_px"]} × {detail["chieu_cao_px"]} px',
                    ),
                    ("Tỷ lệ ảnh", detail["ty_le_anh"]),
                    (
                        "Dung lượng",
                        f'{float(detail["dung_luong_mb"]):.2f} MB',
                    ),
                    ("Loại tài nguyên", detail["loai_tai_nguyen"]),
                    (
                        "Đã đăng",
                        "Có" if detail["da_dang"] else "Không",
                    ),
                    (
                        "Trạng thái metadata",
                        detail["trang_thai_sieu_du_lieu"],
                    ),
                    (
                        "Trạng thái liên kết",
                        detail["trang_thai_lien_ket"],
                    ),
                    ("Số liên kết HSTT", detail["so_lien_ket_hstt"]),
                    ("Số liên kết CKP", detail["so_lien_ket_ckp"]),
                    ("Nguồn dữ liệu", detail["nguon_du_lieu"]),
                ],
                columns=4,
            )

            render_text_block(
                "Đường dẫn tương đối",
                detail["duong_dan_tuong_doi"],
            )

            render_text_block(
                "Ghi chú",
                detail.get("ghi_chu") or "Chưa có ghi chú.",
            )

            render_workflow(
                [
                    WorkflowStep(
                        "Nhập tài nguyên",
                        "done",
                        "Đã ghi nhận trong database",
                    ),
                    WorkflowStep(
                        "Trích xuất metadata",
                        (
                            "done"
                            if detail["trang_thai_sieu_du_lieu"]
                            in {"Đã trích xuất", "Đã xác minh"}
                            else "current"
                        ),
                        detail["trang_thai_sieu_du_lieu"],
                    ),
                    WorkflowStep(
                        "Gợi ý liên kết",
                        (
                            "done"
                            if detail["trang_thai_lien_ket"]
                            in {"Được gợi ý", "Đã xác nhận"}
                            else "current"
                        ),
                        detail["trang_thai_lien_ket"],
                    ),
                    WorkflowStep(
                        "Xác nhận HSTT",
                        (
                            "done"
                            if detail["so_lien_ket_hstt"] > 0
                            else "pending"
                        ),
                        f'{detail["so_lien_ket_hstt"]} liên kết',
                    ),
                    WorkflowStep(
                        "Đưa vào CKP",
                        (
                            "done"
                            if detail["so_lien_ket_ckp"] > 0
                            else "pending"
                        ),
                        f'{detail["so_lien_ket_ckp"]} CKP',
                    ),
                ],
                title="Workflow sử dụng tài nguyên",
            )
