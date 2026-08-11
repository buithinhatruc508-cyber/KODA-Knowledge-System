from __future__ import annotations

import streamlit as st

from app.components.cards import render_empty_state
from app.components.header import render_page_header


render_page_header(
    'Báo cáo',
    'Tổng hợp báo cáo dữ liệu, chất lượng tri thức và quá trình vận hành hệ thống.',
    breadcrumb='KODA / Phân tích / Báo cáo',
)

render_empty_state(
    'Module Báo cáo',
    'Trang sẽ hỗ trợ biểu đồ, thống kê theo game và xuất Excel hoặc PDF.',
    icon='▥',
)
