from __future__ import annotations

import streamlit as st


def apply_ai_styles() -> None:
    st.markdown(
        """
        <style>
        .koda-ai-hero {
            padding: 20px 22px;
            margin-bottom: 14px;
            border: 1px solid #DCE6F4;
            border-radius: 14px;
            background: linear-gradient(135deg, #FFFFFF 0%, #F1F6FF 100%);
            box-shadow: var(--koda-shadow);
        }

        .koda-ai-kicker {
            color: #2467D9;
            font-size: 10px;
            font-weight: 800;
            letter-spacing: .08em;
            text-transform: uppercase;
        }

        .koda-ai-title {
            margin-top: 7px;
            color: var(--koda-title);
            font-size: 22px;
            font-weight: 800;
        }

        .koda-ai-description {
            max-width: 900px;
            margin-top: 7px;
            color: var(--koda-muted);
            font-size: 12px;
            line-height: 1.6;
        }

        .koda-ai-note {
            margin-top: 12px;
            padding: 9px 11px;
            border-radius: 8px;
            color: #475569;
            background: #F8FAFC;
            font-size: 10px;
        }

        .koda-ai-confidence {
            padding: 12px 13px;
            margin-top: 10px;
            border: 1px solid var(--koda-border);
            border-radius: 10px;
            background: #FBFCFE;
        }

        .koda-ai-confidence-label {
            display: flex;
            justify-content: space-between;
            color: var(--koda-title);
            font-size: 10px;
            font-weight: 700;
        }

        .koda-ai-confidence-track {
            height: 7px;
            margin-top: 7px;
            overflow: hidden;
            border-radius: 999px;
            background: #E7ECF3;
        }

        .koda-ai-confidence-fill {
            height: 100%;
            border-radius: 999px;
        }

        .koda-ai-source {
            padding: 12px 13px;
            margin-bottom: 8px;
            border: 1px solid var(--koda-border);
            border-radius: 10px;
            background: #FFFFFF;
        }

        .koda-ai-source-rank {
            float: right;
            color: #64748B;
            font-size: 10px;
            font-weight: 700;
        }

        .koda-ai-source-code {
            color: #2467D9;
            font-size: 10px;
            font-weight: 800;
        }

        .koda-ai-source-title {
            margin-top: 5px;
            color: var(--koda-title);
            font-size: 12px;
            font-weight: 700;
        }

        .koda-ai-source-meta,
        .koda-ai-source-reason {
            margin-top: 5px;
            color: var(--koda-muted);
            font-size: 10px;
        }

        .koda-ai-history-row {
            padding: 10px 0;
            border-bottom: 1px solid var(--koda-divider);
        }

        .koda-ai-history-question {
            color: var(--koda-title);
            font-size: 11px;
            font-weight: 600;
        }

        .koda-ai-history-meta {
            margin-top: 4px;
            color: var(--koda-faint);
            font-size: 9px;
        }

        [data-testid="stChatMessage"] {
            padding: 12px 14px;
            border: 1px solid var(--koda-border);
            border-radius: 12px;
            background: #FFFFFF;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
