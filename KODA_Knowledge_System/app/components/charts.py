from __future__ import annotations

from collections.abc import Sequence

import pandas as pd
import plotly.express as px
import streamlit as st


DEFAULT_COLORS = [
    "#2467D9",
    "#7B5CF5",
    "#23B26D",
    "#F49A26",
    "#ED5364",
]


def _apply_common_style(
    fig,
    *,
    height: int,
    show_legend: bool = False,
) -> None:
    fig.update_layout(
        height=height,
        margin=dict(l=8, r=8, t=8, b=8),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Roboto",
            color="#334155",
            size=12,
        ),
        hoverlabel=dict(
            bgcolor="#172033",
            font_color="#FFFFFF",
        ),
        showlegend=show_legend,
    )

    fig.update_xaxes(
        tickfont=dict(
            family="Roboto",
            color="#334155",
            size=11,
        ),
        title_font=dict(
            family="Roboto",
            color="#475569",
            size=11,
        ),
    )

    fig.update_yaxes(
        tickfont=dict(
            family="Roboto",
            color="#334155",
            size=11,
        ),
        title_font=dict(
            family="Roboto",
            color="#475569",
            size=11,
        ),
    )



def render_bar_chart(
    dataframe: pd.DataFrame,
    *,
    x: str,
    y: str,
    orientation: str = "v",
    text: str | None = None,
    color: str | None = None,
    labels: dict[str, str] | None = None,
    height: int = 280,
    color_sequence: Sequence[str] = DEFAULT_COLORS,
    empty_message: str = "Chưa có dữ liệu biểu đồ.",
) -> None:
    if dataframe.empty:
        st.info(empty_message)
        return

    fig = px.bar(
        dataframe,
        x=x,
        y=y,
        orientation=orientation,
        text=text,
        color=color,
        labels=labels or {},
        color_discrete_sequence=list(color_sequence),
    )

    fig.update_traces(
        textposition="outside" if text else None,
        cliponaxis=False,
    )

    _apply_common_style(
        fig,
        height=height,
        show_legend=color is not None,
    )

    fig.update_xaxes(
        gridcolor="#EDF0F5" if orientation == "v" else "#EDF0F5",
        zeroline=False,
    )
    fig.update_yaxes(
        gridcolor="#EDF0F5" if orientation == "v" else None,
        zeroline=False,
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False},
    )


def render_line_chart(
    dataframe: pd.DataFrame,
    *,
    x: str,
    y: str,
    labels: dict[str, str] | None = None,
    height: int = 280,
    color: str = "#2467D9",
    area: bool = False,
    empty_message: str = "Chưa có dữ liệu biểu đồ.",
) -> None:
    if dataframe.empty:
        st.info(empty_message)
        return

    if area:
        fig = px.area(
            dataframe,
            x=x,
            y=y,
            markers=True,
            labels=labels or {},
        )
        fig.update_traces(
            line=dict(color=color, width=2.5),
            marker=dict(color=color, size=7),
            fillcolor="rgba(36,103,217,0.16)",
        )
    else:
        fig = px.line(
            dataframe,
            x=x,
            y=y,
            markers=True,
            labels=labels or {},
        )
        fig.update_traces(
            line=dict(color=color, width=2.5),
            marker=dict(color=color, size=7),
        )

    _apply_common_style(fig, height=height)

    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(
        gridcolor="#EDF0F5",
        zeroline=False,
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False},
    )
