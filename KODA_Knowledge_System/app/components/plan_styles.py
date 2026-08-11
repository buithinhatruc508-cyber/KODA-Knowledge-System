from __future__ import annotations

import streamlit as st


def apply_plan_styles() -> None:
    st.markdown(
        """
        <style>
        .plan-kpi-grid {
            display:grid;
            grid-template-columns:repeat(4,minmax(0,1fr));
            gap:12px;
            margin-bottom:14px;
        }

        .plan-kpi-card {
            min-height:98px;
            display:flex;
            align-items:center;
            gap:13px;
            padding:16px;
            background:#fff;
            border:1px solid var(--koda-border);
            border-radius:12px;
            box-shadow:var(--koda-shadow);
        }

        .plan-kpi-icon {
            width:42px;
            height:42px;
            display:grid;
            place-items:center;
            flex:0 0 auto;
            border-radius:12px;
            font-size:20px;
        }

        .plan-kpi-label {
            color:var(--koda-faint);
            font-size:9px;
            font-weight:700;
            letter-spacing:.05em;
            text-transform:uppercase;
        }

        .plan-kpi-value {
            margin-top:4px;
            color:var(--koda-title);
            font-size:25px;
            font-weight:800;
            line-height:1;
        }

        .plan-kpi-note {
            margin-top:6px;
            color:var(--koda-muted);
            font-size:10px;
        }

        .plan-detail-grid {
            display:grid;
            grid-template-columns:repeat(3,minmax(0,1fr));
            gap:10px;
            margin-top:10px;
        }

        .plan-detail-item {
            padding:11px 12px;
            border:1px solid var(--koda-border);
            border-radius:9px;
            background:#FBFCFE;
        }

        .plan-detail-label {
            color:var(--koda-faint);
            font-size:9px;
            font-weight:700;
            text-transform:uppercase;
        }

        .plan-detail-value {
            margin-top:5px;
            color:var(--koda-title);
            font-size:12px;
            font-weight:600;
            word-break:break-word;
        }

        .plan-content-box {
            margin-top:10px;
            padding:14px;
            border:1px solid var(--koda-border);
            border-radius:10px;
            background:#fff;
            color:var(--koda-text);
            font-size:12px;
            line-height:1.65;
            white-space:pre-wrap;
        }

        .plan-workflow {
            display:grid;
            grid-template-columns:repeat(5,1fr);
            gap:8px;
            margin-top:12px;
        }

        .plan-step {
            position:relative;
            padding:10px 8px;
            text-align:center;
            border:1px solid var(--koda-border);
            border-radius:9px;
            background:#F8FAFC;
            color:var(--koda-muted);
            font-size:10px;
            font-weight:600;
        }

        .plan-step.done {
            color:#15803D;
            border-color:#BBF7D0;
            background:#DCFCE7;
        }

        .plan-step.current {
            color:#1D4ED8;
            border-color:#BFDBFE;
            background:#DBEAFE;
        }

        @media (max-width:1000px) {
            .plan-kpi-grid {
                grid-template-columns:repeat(2,1fr);
            }

            .plan-detail-grid {
                grid-template-columns:1fr;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
