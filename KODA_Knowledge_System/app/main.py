from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.components.library_styles import apply_component_library_styles
from app.components.sidebar import render_sidebar_frame
from app.components.styles import apply_global_styles
from app.navigation import create_navigation


st.set_page_config(
    page_title="KODA Knowledge System",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Nạp toàn bộ Design System và Component Library
apply_global_styles()
apply_component_library_styles()

current_page = create_navigation()

selected_scope = render_sidebar_frame()
st.session_state["selected_game_scope"] = selected_scope

current_page.run()