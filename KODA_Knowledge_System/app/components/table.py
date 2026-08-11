from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import pandas as pd
import streamlit as st


@dataclass(frozen=True)
class TableToolbarResult:
    search_text: str
    page_size: int


def render_table_toolbar(
    *,
    search_key: str,
    page_size_key: str,
    search_placeholder: str = "Tìm kiếm trong bảng...",
    page_size_options: Iterable[int] = (10, 20, 50, 100),
    default_page_size: int = 20,
) -> TableToolbarResult:
    left, right = st.columns([3, 1], gap="small")

    with left:
        search_text = st.text_input(
            "Tìm kiếm trong bảng",
            key=search_key,
            placeholder=search_placeholder,
            label_visibility="collapsed",
        )

    options = list(page_size_options)
    default_index = (
        options.index(default_page_size)
        if default_page_size in options
        else 0
    )

    with right:
        page_size = st.selectbox(
            "Số dòng",
            options,
            index=default_index,
            key=page_size_key,
            label_visibility="collapsed",
        )

    return TableToolbarResult(
        search_text=search_text,
        page_size=int(page_size),
    )


def render_data_table(
    dataframe: pd.DataFrame,
    *,
    columns: list[str] | None = None,
    height: int = 380,
    empty_message: str = "Không có dữ liệu phù hợp.",
    column_config: dict | None = None,
) -> None:
    if dataframe.empty:
        st.info(empty_message)
        return

    display_df = dataframe[columns] if columns else dataframe

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        height=height,
        column_config=column_config,
    )


def prepare_csv_download(
    dataframe: pd.DataFrame,
    *,
    columns: list[str] | None = None,
) -> bytes:
    export_df = dataframe[columns] if columns else dataframe

    return export_df.to_csv(
        index=False,
    ).encode("utf-8-sig")
