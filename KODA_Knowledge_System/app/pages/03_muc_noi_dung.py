from __future__ import annotations

from datetime import date

import pandas as pd
import streamlit as st

from app.components.charts import render_bar_chart
from app.components.detail import (
    render_detail_grid,
    render_text_block,
)
from app.components.filters import (
    render_date_range_filter,
    render_filter_summary,
    render_search_filter,
    render_select_filter,
)
from app.components.kpi import (
    KpiItem,
    render_kpi_grid,
)
from app.components.table import (
    prepare_csv_download,
    render_data_table,
)
from app.components.workflow import (
    WorkflowStep,
    render_workflow,
)
from app.components.cards import render_panel_header
from app.components.header import render_page_header
from app.database import check_database_connection
from app.services.content_item_service import (
    get_content_by_activity,
    get_content_by_phase,
    get_content_item_date_range,
    get_content_item_detail,
    get_content_item_filter_options,
    get_content_item_statistics,
    get_content_items,
)


def format_date(value: str | None) -> str:
    if not value:
        return "—"

    try:
        return pd.to_datetime(value).strftime("%d/%m/%Y")
    except Exception:
        return value


if not check_database_connection():
    st.error("Không thể kết nối cơ sở dữ liệu KODA.")
    st.stop()

scope = st.session_state.get(
    "selected_game_scope",
    "Toàn hệ thống",
)

statistics = get_content_item_statistics(scope)
min_date_raw, max_date_raw = get_content_item_date_range(scope)
filter_options = get_content_item_filter_options(scope)

render_page_header(
    "Mục nội dung",
    "Tra cứu, phân tích và theo dõi toàn bộ mục nội dung được chuẩn hóa từ Community Plan.",
    breadcrumb=f"KODA / Quản lý nội dung / {scope}",
)

normalized_rate = (
    round(
        statistics["da_chuan_hoa"]
        / statistics["tong_muc"]
        * 100
    )
    if statistics["tong_muc"]
    else 0
)

hstt_rate = (
    round(
        statistics["da_tao_hstt"]
        / statistics["tong_muc"]
        * 100
    )
    if statistics["tong_muc"]
    else 0
)

render_kpi_grid(
    [
        KpiItem(
            "Tổng mục nội dung",
            f'{statistics["tong_muc"]:,}',
            "Dữ liệu Community Plan",
            "▤",
            "#EAF2FF",
            "#2467D9",
        ),
        KpiItem(
            "Đã chuẩn hóa",
            f'{statistics["da_chuan_hoa"]:,}',
            f"{normalized_rate}% tổng dữ liệu",
            "✓",
            "#DCFCE7",
            "#15803D",
        ),
        KpiItem(
            "Đã tạo HSTT",
            f'{statistics["da_tao_hstt"]:,}',
            f"{hstt_rate}% tổng dữ liệu",
            "◫",
            "#F1EDFF",
            "#7B5CF5",
        ),
        KpiItem(
            "Đã liên kết",
            f'{statistics["da_lien_ket"]:,}',
            "Liên kết tài nguyên đã xác nhận",
            "⇄",
            "#FEF3C7",
            "#B45309",
        ),
    ],
    columns=4,
)

with st.container(border=True):
    render_panel_header(
        "Bộ lọc nâng cao",
        "Kết hợp tìm kiếm, thời gian, nhóm nghiệp vụ và trạng thái xử lý.",
    )

    row_1 = st.columns([1.5, 1, 1], gap="small")

    with row_1[0]:
        search_text = render_search_filter(
            "Tìm kiếm",
            key="content_item_search",
            placeholder="Mã mục, nội dung, danh mục hoặc mốc OB...",
        )

    min_date = (
        pd.to_datetime(min_date_raw).date()
        if min_date_raw
        else date.today()
    )
    max_date = (
        pd.to_datetime(max_date_raw).date()
        if max_date_raw
        else date.today()
    )

    with row_1[1]:
        start_date, end_date = render_date_range_filter(
            start_key="content_item_start_date",
            end_key="content_item_end_date",
            min_date=min_date,
            max_date=max_date,
        )

    with row_1[2]:
        phase = render_select_filter(
            "Giai đoạn truyền thông",
            filter_options["giai_doan"],
            key="content_item_phase",
        )

    row_2 = st.columns(3, gap="small")

    with row_2[0]:
        session = render_select_filter(
            "Buổi",
            filter_options["buoi"],
            key="content_item_session",
        )

        activity = render_select_filter(
            "Nhóm hoạt động",
            filter_options["nhom_hoat_dong"],
            key="content_item_activity",
        )

    with row_2[1]:
        category = render_select_filter(
            "Danh mục gợi ý",
            filter_options["danh_muc"],
            key="content_item_category",
        )

        normalize_status = render_select_filter(
            "Trạng thái chuẩn hóa",
            filter_options["trang_thai_chuan_hoa"],
            key="content_item_normalize_status",
        )

    with row_2[2]:
        link_status = render_select_filter(
            "Trạng thái liên kết",
            filter_options["trang_thai_lien_ket"],
            key="content_item_link_status",
        )

        hstt_status = render_select_filter(
            "Trạng thái HSTT",
            ["Tất cả", "Đã tạo", "Chưa tạo"],
            key="content_item_hstt_status",
            include_all=False,
        )

items = get_content_items(
    scope,
    search_text=search_text,
    start_date=start_date.isoformat(),
    end_date=end_date.isoformat(),
    phase=phase,
    session=session,
    activity=activity,
    category=category,
    normalize_status=normalize_status,
    link_status=link_status,
    hstt_status=hstt_status,
    limit=2000,
)

items_df = pd.DataFrame(items)

render_filter_summary(
    total_records=len(items_df),
    scope=scope,
    extra_text=f"Từ {start_date.strftime('%d/%m/%Y')} đến {end_date.strftime('%d/%m/%Y')}",
)

chart_left, chart_right = st.columns(2, gap="small")

with chart_left:
    with st.container(border=True):
        render_panel_header(
            "Phân bố theo giai đoạn truyền thông",
            "Số lượng mục nội dung ở từng giai đoạn.",
        )

        phase_df = pd.DataFrame(
            get_content_by_phase(scope)
        )

        if not phase_df.empty:
            phase_df = phase_df.sort_values(
                "tong_so",
                ascending=True,
            )

        render_bar_chart(
            phase_df,
            x="tong_so",
            y="giai_doan_truyen_thong",
            orientation="h",
            text="tong_so",
            labels={
                "tong_so": "Số mục nội dung",
                "giai_doan_truyen_thong": "",
            },
            height=295,
        )

with chart_right:
    with st.container(border=True):
        render_panel_header(
            "Nhóm hoạt động nổi bật",
            "Các nhóm hoạt động có số mục nội dung lớn nhất.",
        )

        activity_df = pd.DataFrame(
            get_content_by_activity(scope)
        )

        if not activity_df.empty:
            activity_df = activity_df.sort_values(
                "tong_so",
                ascending=True,
            )

        render_bar_chart(
            activity_df,
            x="tong_so",
            y="nhom_hoat_dong",
            orientation="h",
            text="tong_so",
            labels={
                "tong_so": "Số mục nội dung",
                "nhom_hoat_dong": "",
            },
            height=295,
            color_sequence=["#7B5CF5"],
        )

with st.container(border=True):
    render_panel_header(
        "Danh sách mục nội dung",
        f"Hiển thị {len(items_df):,} bản ghi theo bộ lọc hiện tại.",
    )

    if items_df.empty:
        st.info("Không tìm thấy mục nội dung phù hợp.")
        selected_item = None
    else:
        table_df = items_df.copy()

        table_df["HSTT"] = table_df["ma_hstt"].apply(
            lambda value: "Đã tạo" if value else "Chưa tạo"
        )

        table_df = table_df.rename(
            columns={
                "ma_muc_ke_hoach": "Mã mục",
                "ma_tro_choi": "Game",
                "ngay_ke_hoach": "Ngày",
                "moc_ob": "Mốc OB",
                "giai_doan_truyen_thong": "Giai đoạn",
                "buoi": "Buổi",
                "khung_gio": "Khung giờ",
                "nhom_hoat_dong": "Nhóm hoạt động",
                "danh_muc_goi_y": "Danh mục gợi ý",
                "trang_thai_chuan_hoa": "Chuẩn hóa",
                "trang_thai_lien_ket": "Liên kết",
            }
        )

        display_columns = [
            "Mã mục",
            "Game",
            "Ngày",
            "Mốc OB",
            "Giai đoạn",
            "Buổi",
            "Khung giờ",
            "Nhóm hoạt động",
            "Danh mục gợi ý",
            "Chuẩn hóa",
            "Liên kết",
            "HSTT",
        ]

        render_data_table(
            table_df,
            columns=display_columns,
            height=420,
        )

        action_left, action_right = st.columns(
            [2, 1],
            gap="small",
        )

        with action_left:
            selected_item = st.selectbox(
                "Chọn mục để xem chi tiết",
                options=table_df["Mã mục"].tolist(),
                key="selected_content_item",
            )

        with action_right:
            csv_data = prepare_csv_download(
                table_df,
                columns=display_columns,
            )

            st.download_button(
                "Xuất CSV",
                data=csv_data,
                file_name="muc_noi_dung_da_loc.csv",
                mime="text/csv",
                use_container_width=True,
            )

if selected_item:
    detail = get_content_item_detail(selected_item)

    if detail:
        with st.container(border=True):
            render_panel_header(
                "Chi tiết mục nội dung",
                "Thông tin nguồn, nghiệp vụ và trạng thái xử lý tri thức.",
            )

            render_detail_grid(
                [
                    ("Mã mục", detail["ma_muc_ke_hoach"]),
                    (
                        "Trò chơi",
                        f'{detail["ma_tro_choi"]} — '
                        f'{detail["ten_tro_choi"]}',
                    ),
                    (
                        "Ngày kế hoạch",
                        format_date(detail["ngay_ke_hoach"]),
                    ),
                    ("Thứ trong tuần", detail["thu_trong_tuan"]),
                    ("Tuần", detail["tuan"]),
                    ("Mốc OB", detail["moc_ob"]),
                    (
                        "Giai đoạn truyền thông",
                        detail["giai_doan_truyen_thong"],
                    ),
                    ("Kênh/Nhóm", detail["kenh_nhom"]),
                    ("Buổi", detail["buoi"]),
                    ("Khung giờ", detail["khung_gio"]),
                    (
                        "Nhóm hoạt động",
                        detail["nhom_hoat_dong"],
                    ),
                    (
                        "Danh mục gợi ý",
                        detail["danh_muc_goi_y"],
                    ),
                    (
                        "Trạng thái chuẩn hóa",
                        detail["trang_thai_chuan_hoa"],
                    ),
                    (
                        "Trạng thái liên kết",
                        detail["trang_thai_lien_ket"],
                    ),
                    ("Nguồn dữ liệu", detail["nguon_du_lieu"]),
                    ("Vị trí nguồn", detail["vi_tri_nguon"]),
                ],
                columns=4,
            )

            render_text_block(
                "Nội dung gốc",
                detail["noi_dung_goc"],
            )

            render_text_block(
                "Thẻ tri thức gợi ý",
                detail["the_tri_thuc_goi_y"],
            )

            hstt_created = bool(detail.get("ma_hstt"))
            verified = (
                detail.get("trang_thai_xac_thuc")
                == "Đã xác thực"
            )
            linked = (
                detail.get("trang_thai_lien_ket_tai_nguyen")
                == "Đã xác nhận"
            )
            ckp_created = (
                detail.get("trang_thai_ckp")
                == "Đã tạo"
            )

            render_workflow(
                [
                    WorkflowStep(
                        "Community Plan",
                        "done",
                        "Dữ liệu nguồn",
                    ),
                    WorkflowStep(
                        "Chuẩn hóa",
                        (
                            "done"
                            if detail["trang_thai_chuan_hoa"]
                            == "Đã chuẩn hóa"
                            else "current"
                        ),
                        detail["trang_thai_chuan_hoa"],
                    ),
                    WorkflowStep(
                        "HSTT",
                        "done" if hstt_created else "current",
                        detail.get("ma_hstt") or "Chưa tạo",
                    ),
                    WorkflowStep(
                        "Liên kết tài nguyên",
                        (
                            "done"
                            if linked
                            else "current"
                            if hstt_created
                            else "pending"
                        ),
                        (
                            detail.get(
                                "trang_thai_lien_ket_tai_nguyen"
                            )
                            or "Chưa thực hiện"
                        ),
                    ),
                    WorkflowStep(
                        "Xác thực",
                        (
                            "done"
                            if verified
                            else "current"
                            if linked
                            else "pending"
                        ),
                        (
                            detail.get("trang_thai_xac_thuc")
                            or "Chưa thực hiện"
                        ),
                    ),
                    WorkflowStep(
                        "CKP",
                        (
                            "done"
                            if ckp_created
                            else "current"
                            if verified
                            else "pending"
                        ),
                        (
                            detail.get("trang_thai_ckp")
                            or "Chưa tạo"
                        ),
                    ),
                ],
                title="Workflow hình thành tri thức",
            )
