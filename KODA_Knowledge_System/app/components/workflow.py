from __future__ import annotations

from dataclasses import dataclass
import html
from typing import Iterable

import streamlit as st


@dataclass(frozen=True)
class WorkflowStep:
    label: str
    status: str = "pending"
    description: str = ""


VALID_STATUSES = {"done", "current", "pending", "error"}


def _escape(value: object) -> str:
    return html.escape(str(value))


def render_workflow(
    steps: Iterable[WorkflowStep],
    *,
    title: str = "Workflow",
) -> None:
    step_list = list(steps)
    if not step_list:
        return

    step_html: list[str] = []

    for index, step in enumerate(step_list, start=1):
        status = (
            step.status
            if step.status in VALID_STATUSES
            else "pending"
        )

        description = (
            f'<div class="koda-library-workflow-description">'
            f'{_escape(step.description)}</div>'
            if step.description
            else ""
        )

        step_html.append(
            (
                f'<div class="koda-library-workflow-step {status}">'
                f'<div class="koda-library-workflow-number">{index}</div>'
                f'<div class="koda-library-workflow-label">'
                f'{_escape(step.label)}</div>'
                f'{description}'
                '</div>'
            )
        )

    st.markdown(
        (
            '<div class="koda-library-workflow-wrap">'
            f'<div class="koda-library-workflow-title">{_escape(title)}</div>'
            '<div class="koda-library-workflow">'
            + "".join(step_html)
            + '</div></div>'
        ),
        unsafe_allow_html=True,
    )
