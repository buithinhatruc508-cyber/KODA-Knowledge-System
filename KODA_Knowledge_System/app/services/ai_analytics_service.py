from __future__ import annotations

from typing import Any

from app.database import database_connection


def get_ai_statistics() -> dict[str, int | float]:
    with database_connection() as connection:
        row = connection.execute(
            """
            SELECT
                COUNT(*) AS tong_truy_van,
                SUM(
                    CASE
                        WHEN trang_thai_xu_ly = 'Hoàn thành'
                        THEN 1 ELSE 0
                    END
                ) AS thanh_cong,
                AVG(
                    CASE
                        WHEN thoi_gian_phan_hoi_ms IS NOT NULL
                        THEN thoi_gian_phan_hoi_ms
                    END
                ) AS phan_hoi_trung_binh,
                COUNT(
                    DISTINCT ma_phien_hoi_thoai
                ) AS tong_phien
            FROM lich_su_truy_van_ai
            """
        ).fetchone()

        evidence_row = connection.execute(
            """
            SELECT
                COUNT(*) AS tong_hstt
            FROM ho_so_tri_thuc_noi_dung
            """
        ).fetchone()

    total = int(row["tong_truy_van"] or 0)
    success = int(row["thanh_cong"] or 0)

    success_rate = (
        round(success / total * 100, 1)
        if total
        else 0.0
    )

    return {
        "tong_truy_van": total,
        "ty_le_thanh_cong": success_rate,
        "phan_hoi_trung_binh": round(
            float(row["phan_hoi_trung_binh"] or 0),
            1,
        ),
        "tong_phien": int(row["tong_phien"] or 0),
        "tong_hstt": int(evidence_row["tong_hstt"] or 0),
    }


def get_ai_query_breakdown() -> list[dict[str, Any]]:
    with database_connection() as connection:
        rows = connection.execute(
            """
            SELECT
                loai_yeu_cau,
                COUNT(*) AS tong_so
            FROM lich_su_truy_van_ai
            GROUP BY loai_yeu_cau
            ORDER BY tong_so DESC
            """
        ).fetchall()

    return [dict(row) for row in rows]


def get_ai_game_breakdown() -> list[dict[str, Any]]:
    with database_connection() as connection:
        rows = connection.execute(
            """
            SELECT
                COALESCE(pham_vi_tro_choi, 'Toàn hệ thống')
                    AS pham_vi,
                COUNT(*) AS tong_so
            FROM lich_su_truy_van_ai
            GROUP BY COALESCE(
                pham_vi_tro_choi,
                'Toàn hệ thống'
            )
            ORDER BY tong_so DESC
            """
        ).fetchall()

    return [dict(row) for row in rows]
