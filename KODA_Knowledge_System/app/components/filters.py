from __future__ import annotations

from datetime import date
from typing import Iterable

import streamlit as st


def render_search_filter(
    label: str,
    *,
    key: str,
    placeholder: str = "Nhập từ khóa...",
) -> str:
    return st.text_input(
        label,
        key=key,
        placeholder=placeholder,
    )


def render_select_filter(
    label: str,
    options: Iterable[str],
    *,
    key: str,
    include_all: bool = True,
    all_label: str = "Tất cả",
) -> str:
    option_list = list(options)

    if include_all and all_label not in option_list:
        option_list.insert(0, all_label)

    return st.selectbox(
        label,
        option_list,
        key=key,
    )


def render_date_range_filter(
    *,
    start_label: str = "Từ ngày",
    end_label: str = "Đến ngày",
    start_key: str,
    end_key: str,
    min_date: date,
    max_date: date,
) -> tuple[date, date]:
    left, right = st.columns(2, gap="small")

    with left:
        start_date = st.date_input(
            start_label,
            value=min_date,
            min_value=min_date,
            max_value=max_date,
            key=start_key,
        )

    with right:
        end_date = st.date_input(
            end_label,
            value=max_date,
            min_value=min_date,
            max_value=max_date,
            key=end_key,
        )

    if start_date > end_date:
        st.warning("Ngày bắt đầu đang lớn hơn ngày kết thúc.")

    return start_date, end_date


def render_filter_summary(
    *,
    total_records: int,
    scope: str,
    extra_text: str = "",
) -> None:
    suffix = f" · {extra_text}" if extra_text else ""

    st.markdown(
        (
            '<div class="koda-library-filter-summary">'
            f'Phạm vi: <strong>{scope}</strong> · '
            f'Kết quả: <strong>{total_records:,}</strong> bản ghi'
            f'{suffix}'
            '</div>'
        ),
        unsafe_allow_html=True,
    )
