from __future__ import annotations

import streamlit as st


def create_navigation() -> st.navigation:
    pages = {
        "Quản lý nội dung": [
            st.Page(
                "pages/01_tong_quan.py",
                title="Tổng quan",
                icon=":material/home:",
                url_path="tong-quan",
                default=True,
            ),
            st.Page(
                "pages/02_ke_hoach.py",
                title="Kế hoạch nội dung",
                icon=":material/calendar_month:",
                url_path="ke-hoach",
            ),
            st.Page(
                "pages/03_muc_noi_dung.py",
                title="Mục nội dung",
                icon=":material/article:",
                url_path="muc-noi-dung",
            ),
            st.Page(
                "pages/04_tai_nguyen.py",
                title="Tài nguyên truyền thông",
                icon=":material/image:",
                url_path="tai-nguyen",
            ),
        ],
        "Quản lý tri thức": [
            st.Page(
                "pages/05_ho_so_tri_thuc.py",
                title="Hồ sơ tri thức",
                icon=":material/menu_book:",
                url_path="ho-so-tri-thuc",
            ),
            st.Page(
                "pages/06_ckp.py",
                title="Gói tri thức CKP",
                icon=":material/verified:",
                url_path="ckp",
            ),
            st.Page(
                "pages/07_the_tri_thuc.py",
                title="Thẻ tri thức",
                icon=":material/sell:",
                url_path="the-tri-thuc",
            ),
            st.Page(
                "pages/08_quan_he_tri_thuc.py",
                title="Quan hệ tri thức",
                icon=":material/hub:",
                url_path="quan-he-tri-thuc",
            ),
        ],
        "AI & Phân tích": [
            st.Page(
                "pages/10_ai_assistant.py",
                title="AI Assistant",
                icon=":material/smart_toy:",
                url_path="ai-assistant",
            ),
            st.Page(
                "pages/11_ai_evaluation.py",
                title="Đánh giá AI Demo",
                icon=":material/fact_check:",
                url_path="ai-evaluation",
            ),
            st.Page(
                "pages/09_bao_cao.py",
                title="Báo cáo",
                icon=":material/bar_chart:",
                url_path="bao-cao",
            ),
        ],
    }

    return st.navigation(
        pages,
        position="sidebar",
        expanded=True,
    )
