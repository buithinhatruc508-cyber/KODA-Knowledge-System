from __future__ import annotations

import streamlit as st


def apply_dashboard_styles() -> None:
    st.markdown(
        """
        <style>
        .dashboard-metric-grid {
            display: grid;
            grid-template-columns: repeat(6, minmax(0, 1fr));
            gap: 12px;
            margin-bottom: 14px;
        }

        .dashboard-metric-card {
            min-height: 98px;
            padding: 16px;
            display: flex;
            align-items: center;
            gap: 12px;
            border: 1px solid var(--koda-border);
            border-radius: 12px;
            background: #FFFFFF;
            box-shadow: var(--koda-shadow);
        }

        .dashboard-metric-icon {
            width: 42px;
            height: 42px;
            display: grid;
            place-items: center;
            flex: 0 0 auto;
            border-radius: 12px;
            font-size: 20px;
        }

        .dashboard-metric-label {
            color: var(--koda-faint);
            font-size: 9px;
            font-weight: 700;
            letter-spacing: 0.05em;
            text-transform: uppercase;
        }

        .dashboard-metric-value {
            margin-top: 4px;
            color: var(--koda-title);
            font-size: 25px;
            font-weight: 800;
            line-height: 1;
        }

        .dashboard-metric-note {
            margin-top: 6px;
            color: var(--koda-muted);
            font-size: 10px;
        }

        .dashboard-game-grid {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 12px;
        }

        .dashboard-game-card {
            overflow: hidden;
            border: 1px solid var(--koda-border);
            border-radius: 10px;
            background: #FFFFFF;
        }

        .dashboard-game-head {
            display: flex;
            align-items: center;
            gap: 11px;
            padding: 13px 14px;
            border-bottom: 1px solid var(--koda-divider);
        }

        .dashboard-game-avatar {
            width: 40px;
            height: 40px;
            display: grid;
            place-items: center;
            border-radius: 50%;
            background: linear-gradient(135deg, #1F4F99, #101E42);
            color: #F4C86B;
            font-size: 14px;
            font-weight: 800;
        }

        .dashboard-game-code {
            color: var(--koda-title);
            font-size: 15px;
            font-weight: 800;
        }

        .dashboard-game-name {
            margin-top: 3px;
            color: var(--koda-muted);
            font-size: 10px;
        }

        .dashboard-game-body {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
        }

        .dashboard-game-stat {
            padding: 11px 12px;
            border-right: 1px solid var(--koda-divider);
        }

        .dashboard-game-stat:last-child {
            border-right: none;
        }

        .dashboard-game-stat-label {
            color: var(--koda-faint);
            font-size: 9px;
        }

        .dashboard-game-stat-value {
            margin-top: 5px;
            color: var(--koda-title);
            font-size: 17px;
            font-weight: 800;
        }

        .dashboard-progress-row {
            display: grid;
            grid-template-columns: 235px 1fr 46px 76px;
            align-items: center;
            gap: 12px;
            padding: 8px 0;
        }

        .dashboard-progress-name {
            color: var(--koda-text);
            font-size: 10px;
        }

        .dashboard-progress-track {
            height: 7px;
            overflow: hidden;
            border-radius: 999px;
            background: #E7ECF3;
        }

        .dashboard-progress-fill {
            height: 100%;
            border-radius: 999px;
            background: #22B36D;
        }

        .dashboard-progress-percent {
            color: var(--koda-muted);
            font-size: 10px;
            font-weight: 700;
            text-align: right;
        }

        .dashboard-progress-count {
            color: var(--koda-faint);
            font-size: 10px;
            text-align: right;
        }

        @media (max-width: 1200px) {
            .dashboard-metric-grid {
                grid-template-columns: repeat(3, 1fr);
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
