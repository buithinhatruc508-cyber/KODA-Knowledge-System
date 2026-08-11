from __future__ import annotations

import html

import streamlit as st


STATUS_STYLES: dict[str, tuple[str, str]] = {
    "Đã hoàn thành": ("#15803D", "#DCFCE7"),
    "Đã chuẩn hóa": ("#15803D", "#DCFCE7"),
    "Đã xác thực": ("#15803D", "#DCFCE7"),
    "Đã xác nhận": ("#15803D", "#DCFCE7"),
    "Đang hoạt động": ("#15803D", "#DCFCE7"),
    "Đang xử lý": ("#1D4ED8", "#DBEAFE"),
    "Được gợi ý": ("#1D4ED8", "#DBEAFE"),
    "Đã gợi ý tài nguyên": ("#1D4ED8", "#DBEAFE"),
    "Cần xác nhận": ("#B45309", "#FEF3C7"),
    "Chưa liên kết": ("#475569", "#F1F5F9"),
    "Chưa tạo": ("#475569", "#F1F5F9"),
    "Chưa thực hiện": ("#475569", "#F1F5F9"),
    "Cần xem xét": ("#C2410C", "#FFEDD5"),
    "Cần chỉnh sửa": ("#C2410C", "#FFEDD5"),
    "Từ chối": ("#B91C1C", "#FEE2E2"),
    "Có lỗi": ("#B91C1C", "#FEE2E2"),
}


def _escape(value: object) -> str:
    return html.escape(str(value))


def render_metric_card(
    label: str,
    value: object,
    note: str = "",
    *,
    icon: str = "●",
    icon_background: str = "#EAF2FF",
    icon_color: str = "#2467D9",
) -> None:
    """Hiển thị một KPI card theo KODA Design System."""
    st.markdown(
        f"""
        <div class="koda-card koda-metric-card">
            <div
                class="koda-metric-icon"
                style="
                    background:{_escape(icon_background)};
                    color:{_escape(icon_color)};
                "
            >
                {_escape(icon)}
            </div>
            <div>
                <div class="koda-metric-label">{_escape(label)}</div>
                <div class="koda-metric-value">{_escape(value)}</div>
                <div class="koda-metric-note">{_escape(note)}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_panel_header(title: str, description: str = "") -> None:
    """Tiêu đề dùng chung cho card biểu đồ, bảng và bộ lọc."""
    description_html = (
        f'<div class="koda-panel-description">{_escape(description)}</div>'
        if description
        else ""
    )
    st.markdown(
        f"""
        <div>
            <div class="koda-panel-title">{_escape(title)}</div>
            {description_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_section_header(title: str, description: str = "") -> None:
    description_html = (
        f'<div class="koda-section-description">{_escape(description)}</div>'
        if description
        else ""
    )
    st.markdown(
        f"""
        <div class="koda-section-header">
            <div>
                <div class="koda-section-title">{_escape(title)}</div>
                {description_html}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_status_badge(status: str) -> str:
    """Trả về HTML badge để dùng trong st.markdown hoặc bảng HTML."""
    foreground, background = STATUS_STYLES.get(
        status,
        ("#475569", "#F1F5F9"),
    )
    return (
        '<span class="koda-badge" '
        f'style="color:{foreground};background:{background};">'
        f"{_escape(status)}"
        "</span>"
    )


def render_progress_bar(label: str, value: int, total: int) -> None:
    """Thanh tiến độ có nhãn và phần trăm."""
    percentage = round(value / total * 100) if total else 0
    percentage = max(0, min(percentage, 100))

    st.markdown(
        f"""
        <div class="koda-progress-row">
            <div class="koda-progress-label">{_escape(label)}</div>
            <div class="koda-progress-track">
                <div
                    class="koda-progress-fill"
                    style="width:{percentage}%;"
                ></div>
            </div>
            <div class="koda-progress-value">{percentage}%</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_empty_state(
    title: str,
    description: str,
    *,
    icon: str = "◫",
) -> None:
    """Trạng thái rỗng thống nhất cho các module chưa có dữ liệu."""
    st.markdown(
        f"""
        <div class="koda-empty">
            <div class="koda-empty-icon">{_escape(icon)}</div>
            <div class="koda-empty-title">{_escape(title)}</div>
            <div class="koda-empty-description">
                {_escape(description)}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
