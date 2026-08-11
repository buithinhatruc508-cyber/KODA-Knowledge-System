from __future__ import annotations

from dataclasses import dataclass
import html
from typing import Iterable

import streamlit as st


@dataclass(frozen=True)
class KpiItem:
    label: str
    value: object
    note: str = ""
    icon: str = "●"
    icon_background: str = "#EAF2FF"
    icon_color: str = "#2467D9"


def _escape(value: object) -> str:
    return html.escape(str(value))


def _card_html(item: KpiItem) -> str:
    return (
        '<div class="koda-library-kpi-card">'
        f'<div class="koda-library-kpi-icon" '
        f'style="background:{item.icon_background};color:{item.icon_color};">'
        f'{_escape(item.icon)}</div>'
        '<div>'
        f'<div class="koda-library-kpi-label">{_escape(item.label)}</div>'
        f'<div class="koda-library-kpi-value">{_escape(item.value)}</div>'
        f'<div class="koda-library-kpi-note">{_escape(item.note)}</div>'
        '</div>'
        '</div>'
    )


def render_kpi_grid(
    items: Iterable[KpiItem],
    *,
    columns: int | None = None,
) -> None:
    """
    Hiển thị một hàng KPI thống nhất.

    columns:
        Số cột mong muốn. Nếu không truyền, dùng đúng số KPI.
    """
    item_list = list(items)
    if not item_list:
        return

    column_count = columns or len(item_list)
    column_count = max(1, min(column_count, 6))

    st.markdown(
        f'<div class="koda-library-kpi-grid" '
        f'style="grid-template-columns:repeat({column_count},minmax(0,1fr));">'
        + "".join(_card_html(item) for item in item_list)
        + "</div>",
        unsafe_allow_html=True,
    )
