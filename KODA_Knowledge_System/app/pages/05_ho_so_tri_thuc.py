from __future__ import annotations

import streamlit as st

from app.components.cards import render_empty_state
from app.components.header import render_page_header


render_page_header(
    'Hồ sơ tri thức',
    'Quản lý Hồ sơ tri thức nội dung, dữ liệu gợi ý và quy trình xác thực.',
    breadcrumb='KODA / Quản lý tri thức / HSTT',
)

render_empty_state(
    'Module Hồ sơ tri thức',
    'Trang sẽ hỗ trợ lọc, xem chi tiết, xác thực và quản lý liên kết tài nguyên.',
    icon='◫',
)
