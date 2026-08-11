from __future__ import annotations

import streamlit as st


def apply_component_library_styles() -> None:
    st.markdown(
        """
        <style>
        .koda-library-kpi-grid {
            display:grid;
            gap:12px;
            margin-bottom:14px;
        }

        .koda-library-kpi-card {
            min-height:98px;
            display:flex;
            align-items:center;
            gap:13px;
            padding:16px;
            border:1px solid var(--koda-border);
            border-radius:12px;
            background:#FFFFFF;
            box-shadow:var(--koda-shadow);
        }

        .koda-library-kpi-icon {
            width:42px;
            height:42px;
            flex:0 0 auto;
            display:grid;
            place-items:center;
            border-radius:12px;
            font-size:20px;
        }

        .koda-library-kpi-label {
            color:var(--koda-faint);
            font-size:9px;
            font-weight:700;
            letter-spacing:.05em;
            text-transform:uppercase;
        }

        .koda-library-kpi-value {
            margin-top:4px;
            color:var(--koda-title);
            font-size:25px;
            line-height:1;
            font-weight:800;
        }

        .koda-library-kpi-note {
            margin-top:6px;
            color:var(--koda-muted);
            font-size:10px;
        }

        .koda-library-filter-summary {
            margin-top:8px;
            padding:9px 12px;
            border-radius:8px;
            color:var(--koda-muted);
            background:#F8FAFC;
            font-size:10px;
        }

        .koda-library-workflow-wrap {
            margin-top:14px;
        }

        .koda-library-workflow-title {
            margin-bottom:8px;
            color:var(--koda-faint);
            font-size:9px;
            font-weight:700;
            letter-spacing:.05em;
            text-transform:uppercase;
        }

        .koda-library-workflow {
            display:grid;
            grid-template-columns:repeat(auto-fit,minmax(120px,1fr));
            gap:8px;
        }

        .koda-library-workflow-step {
            min-height:78px;
            padding:10px;
            border:1px solid var(--koda-border);
            border-radius:9px;
            background:#F8FAFC;
            color:var(--koda-muted);
        }

        .koda-library-workflow-step.done {
            border-color:#BBF7D0;
            background:#DCFCE7;
            color:#15803D;
        }

        .koda-library-workflow-step.current {
            border-color:#BFDBFE;
            background:#DBEAFE;
            color:#1D4ED8;
        }

        .koda-library-workflow-step.error {
            border-color:#FECACA;
            background:#FEE2E2;
            color:#B91C1C;
        }

        .koda-library-workflow-number {
            width:22px;
            height:22px;
            display:grid;
            place-items:center;
            border-radius:50%;
            background:rgba(255,255,255,.65);
            font-size:10px;
            font-weight:800;
        }

        .koda-library-workflow-label {
            margin-top:7px;
            font-size:10px;
            font-weight:700;
        }

        .koda-library-workflow-description {
            margin-top:4px;
            font-size:9px;
            line-height:1.4;
        }

        .koda-library-detail-grid {
            display:grid;
            gap:10px;
            margin-top:10px;
        }

        .koda-library-detail-item {
            padding:11px 12px;
            border:1px solid var(--koda-border);
            border-radius:9px;
            background:#FBFCFE;
        }

        .koda-library-detail-label {
            color:var(--koda-faint);
            font-size:9px;
            font-weight:700;
            letter-spacing:.03em;
            text-transform:uppercase;
        }

        .koda-library-detail-value {
            margin-top:5px;
            color:var(--koda-title);
            font-size:12px;
            font-weight:600;
            word-break:break-word;
        }

        .koda-library-text-block {
            margin-top:6px;
            padding:14px;
            border:1px solid var(--koda-border);
            border-radius:10px;
            background:#FFFFFF;
            color:var(--koda-text);
            font-size:12px;
            line-height:1.65;
            white-space:pre-wrap;
        }

        @media (max-width:1100px) {
            .koda-library-kpi-grid {
                grid-template-columns:repeat(2,1fr) !important;
            }

            .koda-library-detail-grid {
                grid-template-columns:1fr !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
