from __future__ import annotations

import streamlit as st


def apply_global_styles() -> None:
    """Áp dụng KODA Design System v1.0 cho toàn bộ ứng dụng."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;600;700;800&display=swap');

        :root {
            --koda-navy: #0F1F3D;
            --koda-navy-dark: #0A162D;
            --koda-blue: #2467D9;
            --koda-blue-hover: #1D55B5;
            --koda-gold: #D6A84B;
            --koda-gold-light: #F6E7C1;

            --koda-page: #F5F7FB;
            --koda-card: #FFFFFF;
            --koda-border: #E5EAF1;
            --koda-divider: #E8EDF3;

            --koda-title: #172033;
            --koda-text: #334155;
            --koda-muted: #64748B;
            --koda-faint: #94A3B8;

            --koda-success: #15803D;
            --koda-success-bg: #DCFCE7;
            --koda-info: #1D4ED8;
            --koda-info-bg: #DBEAFE;
            --koda-warning: #B45309;
            --koda-warning-bg: #FEF3C7;
            --koda-danger: #B91C1C;
            --koda-danger-bg: #FEE2E2;
            --koda-neutral: #475569;
            --koda-neutral-bg: #F1F5F9;

            --koda-radius-card: 12px;
            --koda-radius-small: 8px;
            --koda-shadow: 0 6px 20px rgba(20, 36, 69, 0.06);
        }

        html, body, [class*="css"], .stApp, button, input, select, textarea {
            font-family: "Roboto", sans-serif !important;
        }

        .stApp {
            background: var(--koda-page);
            color: var(--koda-text);
        }

        [data-testid="stHeader"] {
            background: transparent;
        }

        [data-testid="stSidebar"] {
            background:
                linear-gradient(
                    180deg,
                    var(--koda-navy-dark) 0%,
                    var(--koda-navy) 100%
                );
            border-right: none;
        }

        [data-testid="stSidebar"] * {
            color: #DCE6F5;
        }

        [data-testid="stSidebarNav"] {
            padding-top: 0.35rem;
        }

        [data-testid="stSidebarNav"] span {
            font-size: 13px;
            font-weight: 500;
        }

        [data-testid="stSidebarNav"] a {
            min-height: 42px;
            margin: 3px 10px;
            padding: 9px 12px;
            border-radius: 9px;
        }

        [data-testid="stSidebarNav"] a:hover {
            background: rgba(255, 255, 255, 0.07);
        }

        [data-testid="stSidebarNav"] a[aria-current="page"] {
            background:
                linear-gradient(
                    90deg,
                    var(--koda-blue) 0%,
                    #3176E7 100%
                );
            box-shadow: 0 8px 20px rgba(36, 103, 217, 0.24);
        }

        [data-testid="stSidebarNavSeparator"] {
            border-color: rgba(255,255,255,0.08);
        }

        [data-testid="stSidebar"] [data-baseweb="select"] > div {
            background: rgba(255,255,255,0.08);
            border-color: rgba(255,255,255,0.12);
            border-radius: 8px;
        }

        .block-container {
            max-width: 1560px;
            padding-top: 1.45rem;
            padding-bottom: 3rem;
        }

        h1, h2, h3, h4 {
            color: var(--koda-title) !important;
            letter-spacing: -0.015em;
        }

        p, label {
            color: var(--koda-text);
        }

        .koda-brand {
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 23px 20px 15px;
        }

        .koda-brand-icon {
            width: 43px;
            height: 43px;
            display: grid;
            place-items: center;
            border-radius: 50%;
            color: var(--koda-gold);
            font-size: 22px;
            border: 1px solid rgba(214,168,75,0.55);
            background: rgba(214,168,75,0.08);
        }

        .koda-brand-name {
            color: #FFFFFF;
            font-size: 21px;
            font-weight: 800;
            line-height: 1.05;
        }

        .koda-brand-subtitle {
            color: #8FA3BF;
            font-size: 10px;
            margin-top: 4px;
        }

        .koda-sidebar-label {
            margin: 13px 20px 7px;
            color: #8094B0;
            font-size: 10px;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
        }

        .koda-db-status {
            margin: 17px 15px 10px;
            padding: 12px 13px;
            border-radius: 9px;
            border: 1px solid rgba(34,197,94,0.22);
            background: rgba(34,197,94,0.09);
            color: #D8F8E4;
            font-size: 11px;
            line-height: 1.55;
        }

        .koda-db-dot {
            display: inline-block;
            width: 7px;
            height: 7px;
            margin-right: 7px;
            border-radius: 50%;
            background: #22C55E;
            box-shadow: 0 0 8px rgba(34,197,94,0.75);
        }

        .koda-sidebar-footer {
            padding: 13px 18px 22px;
            color: #7186A5;
            font-size: 10px;
            line-height: 1.55;
            text-align: center;
        }

        .koda-page-header {
            display: flex;
            align-items: flex-start;
            justify-content: space-between;
            gap: 20px;
            margin-bottom: 20px;
        }

        .koda-page-title {
            color: var(--koda-title);
            font-size: 28px;
            line-height: 1.15;
            font-weight: 700;
        }

        .koda-page-description {
            max-width: 900px;
            margin-top: 7px;
            color: var(--koda-muted);
            font-size: 13px;
            line-height: 1.55;
        }

        .koda-breadcrumb {
            margin-bottom: 7px;
            color: var(--koda-faint);
            font-size: 11px;
            font-weight: 500;
        }

        .koda-update-pill {
            flex: 0 0 auto;
            display: inline-flex;
            align-items: center;
            gap: 7px;
            padding: 8px 12px;
            border-radius: 999px;
            color: var(--koda-info);
            background: var(--koda-info-bg);
            font-size: 11px;
            font-weight: 600;
        }

        .koda-section-header {
            display: flex;
            align-items: flex-end;
            justify-content: space-between;
            margin: 22px 0 10px;
        }

        .koda-section-title {
            color: var(--koda-title);
            font-size: 16px;
            font-weight: 700;
        }

        .koda-section-description {
            margin-top: 4px;
            color: var(--koda-muted);
            font-size: 11px;
        }

        .koda-card {
            height: 100%;
            padding: 16px;
            border: 1px solid var(--koda-border);
            border-radius: var(--koda-radius-card);
            background: var(--koda-card);
            box-shadow: var(--koda-shadow);
        }

        .koda-metric-card {
            min-height: 105px;
            display: flex;
            align-items: center;
            gap: 13px;
        }

        .koda-metric-icon {
            width: 44px;
            height: 44px;
            flex: 0 0 auto;
            display: grid;
            place-items: center;
            border-radius: 12px;
            font-size: 20px;
        }

        .koda-metric-label {
            color: var(--koda-faint);
            font-size: 10px;
            font-weight: 700;
            letter-spacing: 0.04em;
            text-transform: uppercase;
        }

        .koda-metric-value {
            margin-top: 3px;
            color: var(--koda-title);
            font-size: 27px;
            line-height: 1.1;
            font-weight: 700;
        }

        .koda-metric-note {
            margin-top: 5px;
            color: var(--koda-muted);
            font-size: 11px;
        }

        .koda-panel-title {
            color: var(--koda-title);
            font-size: 14px;
            font-weight: 700;
        }

        .koda-panel-description {
            margin-top: 4px;
            color: var(--koda-muted);
            font-size: 11px;
        }

        .koda-badge {
            display: inline-flex;
            align-items: center;
            min-height: 24px;
            padding: 4px 9px;
            border-radius: 999px;
            font-size: 11px;
            font-weight: 500;
            white-space: nowrap;
        }

        .koda-empty {
            padding: 38px 24px;
            border: 1px dashed #D7DFE9;
            border-radius: 12px;
            background: #FBFCFE;
            text-align: center;
        }

        .koda-empty-icon {
            font-size: 28px;
        }

        .koda-empty-title {
            margin-top: 10px;
            color: var(--koda-title);
            font-size: 14px;
            font-weight: 700;
        }

        .koda-empty-description {
            max-width: 540px;
            margin: 7px auto 0;
            color: var(--koda-muted);
            font-size: 12px;
            line-height: 1.55;
        }

        .koda-progress-row {
            display: grid;
            grid-template-columns: minmax(170px, 250px) 1fr 48px;
            align-items: center;
            gap: 12px;
            padding: 8px 0;
        }

        .koda-progress-label {
            color: var(--koda-text);
            font-size: 11px;
        }

        .koda-progress-track {
            height: 7px;
            overflow: hidden;
            border-radius: 999px;
            background: #E7ECF3;
        }

        .koda-progress-fill {
            height: 100%;
            border-radius: 999px;
            background: var(--koda-blue);
        }

        .koda-progress-value {
            color: var(--koda-muted);
            font-size: 10px;
            font-weight: 700;
            text-align: right;
        }

        [data-testid="stVerticalBlockBorderWrapper"] {
            border-color: var(--koda-border) !important;
            border-radius: var(--koda-radius-card) !important;
            background: var(--koda-card);
            box-shadow: var(--koda-shadow);
        }

        [data-testid="stVerticalBlockBorderWrapper"] > div {
            padding: 15px 16px 13px;
        }

        [data-testid="stDataFrame"] {
            overflow: hidden;
            border: 1px solid var(--koda-border);
            border-radius: 10px;
        }

        .stButton > button,
        .stDownloadButton > button {
            min-height: 38px;
            border-radius: 8px;
            font-size: 12px;
            font-weight: 600;
        }

        .stButton > button[kind="primary"],
        .stDownloadButton > button[kind="primary"] {
            background: var(--koda-blue);
            border-color: var(--koda-blue);
        }

        .stButton > button[kind="primary"]:hover,
        .stDownloadButton > button[kind="primary"]:hover {
            background: var(--koda-blue-hover);
            border-color: var(--koda-blue-hover);
        }

        div[data-baseweb="input"] > div,
        div[data-baseweb="select"] > div {
            border-radius: 8px;
        }

        #MainMenu, footer {
            visibility: hidden;
        }

        @media (max-width: 900px) {
            .koda-page-header {
                flex-direction: column;
            }

            .koda-update-pill {
                align-self: flex-start;
            }

            .koda-progress-row {
                grid-template-columns: 1fr;
                gap: 5px;
            }

            .koda-progress-value {
                text-align: left;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
