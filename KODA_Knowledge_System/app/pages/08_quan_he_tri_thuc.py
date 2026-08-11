from __future__ import annotations

import streamlit as st

from app.components.cards import render_empty_state
from app.components.header import render_page_header


render_page_header(
    'Quan hệ tri thức',
    'Quản lý các liên kết giữa CKP và chuẩn bị dữ liệu cho Đồ thị tri thức.',
    breadcrumb='KODA / Quản lý tri thức / Quan hệ',
)

render_empty_state(
    'Module Quan hệ tri thức',
    'Quan hệ chính thức sẽ được tạo sau khi CKP được hình thành và xác nhận.',
    icon='⌘',
)
