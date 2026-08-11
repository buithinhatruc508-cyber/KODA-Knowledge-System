from __future__ import annotations

import html
from typing import Iterable

import streamlit as st


def _escape(value: object) -> str:
    return html.escape(str(value))


def render_detail_grid(
    items: Iterable[tuple[str, object]],
    *,
    columns: int = 3,
) -> None:
    item_list = list(items)
    if not item_list:
        return

    columns = max(1, min(columns, 4))

    html_items = "".join(
        (
            '<div class="koda-library-detail-item">'
            f'<div class="koda-library-detail-label">{_escape(label)}</div>'
            f'<div class="koda-library-detail-value">'
            f'{_escape(value if value not in (None, "") else "—")}'
            '</div>'
            '</div>'
        )
        for label, value in item_list
    )

    st.markdown(
        (
            '<div class="koda-library-detail-grid" '
            f'style="grid-template-columns:repeat({columns},minmax(0,1fr));">'
            f'{html_items}</div>'
        ),
        unsafe_allow_html=True,
    )


def render_text_block(
    label: str,
    content: object,
) -> None:
    st.markdown(
        (
            f'<div class="koda-library-detail-label" '
            f'style="margin-top:14px;">{_escape(label)}</div>'
            '<div class="koda-library-text-block">'
            f'{_escape(content if content not in (None, "") else "—")}'
            '</div>'
        ),
        unsafe_allow_html=True,
    )
