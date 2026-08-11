from __future__ import annotations

import streamlit as st

from app.config import APP_VERSION
from app.database import check_database_connection


def render_sidebar_brand() -> None:
    st.markdown(
        """
        <div class="koda-brand">
            <div class="koda-brand-icon">🧠</div>
            <div>
                <div class="koda-brand-name">KODA</div>
                <div class="koda-brand-subtitle">Knowledge System</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar_context() -> str:
    st.markdown(
        '<div class="koda-sidebar-label">Phạm vi dữ liệu</div>',
        unsafe_allow_html=True,
    )

    selected_scope = st.selectbox(
        "Phạm vi dữ liệu",
        options=["Toàn hệ thống", "MG17", "MG19"],
        index=0,
        key="global_game_scope",
        label_visibility="collapsed",
    )
    return selected_scope


def render_database_status() -> None:
    is_connected = check_database_connection()

    if is_connected:
        content = (
            '<span class="koda-db-dot"></span>'
            "<strong>Database</strong><br>"
            '<span style="margin-left:14px;color:#7DE2A7;">Đã kết nối</span>'
        )
    else:
        content = (
            '<span class="koda-db-dot" '
            'style="background:#EF4444;box-shadow:0 0 8px rgba(239,68,68,.75);"></span>'
            "<strong>Database</strong><br>"
            '<span style="margin-left:14px;color:#FCA5A5;">Mất kết nối</span>'
        )

    st.markdown(
        f'<div class="koda-db-status">{content}</div>',
        unsafe_allow_html=True,
    )


def render_sidebar_footer() -> None:
    st.markdown(
        f"""
        <div class="koda-sidebar-footer">
            KODA Knowledge System<br>
            Phiên bản {APP_VERSION}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar_frame() -> str:
    """
    Hiển thị phần nhận diện, bộ lọc dùng chung và trạng thái hệ thống.

    Menu chính được Streamlit dựng bằng st.navigation trong main.py.
    """
    with st.sidebar:
        render_sidebar_brand()
        selected_scope = render_sidebar_context()
        render_database_status()
        render_sidebar_footer()

    return selected_scope
