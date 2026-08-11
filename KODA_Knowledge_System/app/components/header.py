from __future__ import annotations

import html
from datetime import datetime

import streamlit as st


def render_page_header(
    title: str,
    description: str,
    *,
    breadcrumb: str = "KODA",
    show_update_time: bool = True,
) -> None:
    """Header chuẩn dùng cho mọi trang của KODA."""
    safe_title = html.escape(title)
    safe_description = html.escape(description)
    safe_breadcrumb = html.escape(breadcrumb)

    update_html = ""
    if show_update_time:
        timestamp = datetime.now().strftime("%H:%M · %d/%m/%Y")
        update_html = (
            '<div class="koda-update-pill">'
            f"◷ Cập nhật lúc {timestamp}"
            "</div>"
        )

    st.markdown(
        f"""
        <div class="koda-page-header">
            <div>
                <div class="koda-breadcrumb">{safe_breadcrumb}</div>
                <div class="koda-page-title">{safe_title}</div>
                <div class="koda-page-description">
                    {safe_description}
                </div>
            </div>
            {update_html}
        </div>
        """,
        unsafe_allow_html=True,
    )
