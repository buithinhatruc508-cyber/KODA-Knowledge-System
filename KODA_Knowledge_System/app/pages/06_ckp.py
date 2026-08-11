from __future__ import annotations

import streamlit as st

from app.components.cards import render_empty_state
from app.components.header import render_page_header


render_page_header(
    'Gói tri thức CKP',
    'Quản lý các Gói tri thức nội dung đã được xác thực và đưa vào Kho tri thức.',
    breadcrumb='KODA / Quản lý tri thức / CKP',
)

render_empty_state(
    'Module Gói tri thức CKP',
    'Hiện chưa có CKP vì dữ liệu chưa qua bước liên kết và xác thực tài nguyên.',
    icon='◇',
)
