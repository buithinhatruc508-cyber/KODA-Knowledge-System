from __future__ import annotations

import streamlit as st

from app.components.cards import render_empty_state
from app.components.header import render_page_header


render_page_header(
    'Thẻ tri thức',
    'Quản lý bộ thuật ngữ kiểm soát và các quan hệ giữa HSTT với thẻ tri thức.',
    breadcrumb='KODA / Quản lý tri thức / Thẻ',
)

render_empty_state(
    'Module Thẻ tri thức',
    'Trang sẽ hiển thị từ đồng nghĩa, nhóm thẻ, trạng thái và số hồ sơ đang sử dụng.',
    icon='◇',
)
