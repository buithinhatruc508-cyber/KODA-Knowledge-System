from __future__ import annotations

from typing import Any

from app.database import database_connection


def _scope_condition(scope: str, alias: str = "t") -> tuple[str, tuple[Any, ...]]:
    if scope in {"MG17", "MG19"}:
        return f"{alias}.ma_tro_choi = ?", (scope,)
    return "", ()


def get_resource_statistics(scope: str = "Toàn hệ thống") -> dict[str, int | float]:
    condition, params = _scope_condition(scope)
    where = f"WHERE {condition}" if condition else ""

    with database_connection() as connection:
        row = connection.execute(
            f"""
            SELECT
                COUNT(*) AS tong_tai_nguyen,
                SUM(CASE WHEN t.da_dang = 1 THEN 1 ELSE 0 END) AS da_dang,
                SUM(
                    CASE
                        WHEN t.trang_thai_sieu_du_lieu IN ('Đã trích xuất', 'Đã xác minh')
                        THEN 1 ELSE 0
                    END
                ) AS da_co_metadata,
                SUM(
                    CASE
                        WHEN t.trang_thai_lien_ket = 'Đã xác nhận'
                        THEN 1 ELSE 0
                    END
                ) AS da_lien_ket,
                COALESCE(SUM(t.dung_luong_mb), 0) AS tong_dung_luong_mb
            FROM tai_nguyen_truyen_thong t
            {where}
            """,
            params,
        ).fetchone()

    return {
        "tong_tai_nguyen": int(row["tong_tai_nguyen"] or 0),
        "da_dang": int(row["da_dang"] or 0),
        "da_co_metadata": int(row["da_co_metadata"] or 0),
        "da_lien_ket": int(row["da_lien_ket"] or 0),
        "tong_dung_luong_mb": float(row["tong_dung_luong_mb"] or 0),
    }


def get_resource_filter_options(scope: str = "Toàn hệ thống") -> dict[str, list[str]]:
    condition, params = _scope_condition(scope)
    where = f"WHERE {condition}" if condition else ""

    def distinct(field: str) -> list[str]:
        with database_connection() as connection:
            rows = connection.execute(
                f"""
                SELECT DISTINCT {field}
                FROM tai_nguyen_truyen_thong t
                {where}
                {"AND" if where else "WHERE"} {field} IS NOT NULL
                AND trim({field}) <> ''
                ORDER BY {field}
                """,
                params,
            ).fetchall()
        return [str(row[0]) for row in rows]

    return {
        "dinh_dang": distinct("t.dinh_dang"),
        "ty_le_anh": distinct("t.ty_le_anh"),
        "loai_tai_nguyen": distinct("t.loai_tai_nguyen"),
        "trang_thai_metadata": distinct("t.trang_thai_sieu_du_lieu"),
        "trang_thai_lien_ket": distinct("t.trang_thai_lien_ket"),
    }


def get_resources(
    scope: str = "Toàn hệ thống",
    *,
    search_text: str = "",
    file_format: str = "Tất cả",
    aspect_ratio: str = "Tất cả",
    resource_type: str = "Tất cả",
    metadata_status: str = "Tất cả",
    link_status: str = "Tất cả",
    published_status: str = "Tất cả",
    min_width: int = 0,
    min_height: int = 0,
    limit: int = 2000,
) -> list[dict[str, Any]]:
    conditions: list[str] = []
    params: list[Any] = []

    if scope in {"MG17", "MG19"}:
        conditions.append("t.ma_tro_choi = ?")
        params.append(scope)

    if search_text.strip():
        pattern = f"%{search_text.strip()}%"
        conditions.append(
            """
            (
                lower(t.ma_tai_nguyen) LIKE lower(?)
                OR lower(t.ten_tep_goc) LIKE lower(?)
                OR lower(t.duong_dan_tuong_doi) LIKE lower(?)
            )
            """
        )
        params.extend([pattern, pattern, pattern])

    selections = [
        ("t.dinh_dang", file_format),
        ("t.ty_le_anh", aspect_ratio),
        ("t.loai_tai_nguyen", resource_type),
        ("t.trang_thai_sieu_du_lieu", metadata_status),
        ("t.trang_thai_lien_ket", link_status),
    ]

    for field, value in selections:
        if value != "Tất cả":
            conditions.append(f"{field} = ?")
            params.append(value)

    if published_status == "Đã đăng":
        conditions.append("t.da_dang = 1")
    elif published_status == "Chưa đăng":
        conditions.append("t.da_dang = 0")

    if min_width > 0:
        conditions.append("t.chieu_rong_px >= ?")
        params.append(min_width)

    if min_height > 0:
        conditions.append("t.chieu_cao_px >= ?")
        params.append(min_height)

    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    params.append(limit)

    query = f"""
        SELECT
            t.ma_tai_nguyen,
            t.ma_tro_choi,
            t.ten_tep_goc,
            t.duong_dan_tuong_doi,
            t.dinh_dang,
            t.dung_luong_mb,
            t.chieu_rong_px,
            t.chieu_cao_px,
            t.ty_le_anh,
            t.loai_tai_nguyen,
            t.da_dang,
            t.trang_thai_sieu_du_lieu,
            t.trang_thai_lien_ket,
            t.nguon_du_lieu,
            (
                SELECT COUNT(*)
                FROM lien_ket_hstt_tai_nguyen lk
                WHERE lk.ma_tai_nguyen = t.ma_tai_nguyen
            ) AS so_lien_ket_hstt,
            (
                SELECT COUNT(*)
                FROM ckp_tai_nguyen ct
                WHERE ct.ma_tai_nguyen = t.ma_tai_nguyen
            ) AS so_lien_ket_ckp
        FROM tai_nguyen_truyen_thong t
        {where_clause}
        ORDER BY
            t.ma_tro_choi,
            t.ten_tep_goc
        LIMIT ?
    """

    with database_connection() as connection:
        rows = connection.execute(query, tuple(params)).fetchall()

    return [dict(row) for row in rows]


def get_resource_by_format(scope: str = "Toàn hệ thống") -> list[dict[str, Any]]:
    condition, params = _scope_condition(scope)
    where = f"WHERE {condition}" if condition else ""

    with database_connection() as connection:
        rows = connection.execute(
            f"""
            SELECT
                t.dinh_dang,
                COUNT(*) AS tong_so
            FROM tai_nguyen_truyen_thong t
            {where}
            GROUP BY t.dinh_dang
            ORDER BY tong_so DESC
            """,
            params,
        ).fetchall()

    return [dict(row) for row in rows]


def get_resource_by_ratio(scope: str = "Toàn hệ thống", limit: int = 8) -> list[dict[str, Any]]:
    condition, params = _scope_condition(scope)
    where = f"WHERE {condition}" if condition else ""

    with database_connection() as connection:
        rows = connection.execute(
            f"""
            SELECT
                t.ty_le_anh,
                COUNT(*) AS tong_so
            FROM tai_nguyen_truyen_thong t
            {where}
            GROUP BY t.ty_le_anh
            ORDER BY tong_so DESC
            LIMIT ?
            """,
            (*params, limit),
        ).fetchall()

    return [dict(row) for row in rows]


def get_resource_detail(resource_code: str) -> dict[str, Any] | None:
    query = """
        SELECT
            t.*,
            g.ten_tro_choi,
            (
                SELECT COUNT(*)
                FROM lien_ket_hstt_tai_nguyen lk
                WHERE lk.ma_tai_nguyen = t.ma_tai_nguyen
            ) AS so_lien_ket_hstt,
            (
                SELECT COUNT(*)
                FROM ckp_tai_nguyen ct
                WHERE ct.ma_tai_nguyen = t.ma_tai_nguyen
            ) AS so_lien_ket_ckp
        FROM tai_nguyen_truyen_thong t
        JOIN tro_choi g
            ON g.ma_tro_choi = t.ma_tro_choi
        WHERE t.ma_tai_nguyen = ?
    """

    with database_connection() as connection:
        row = connection.execute(query, (resource_code,)).fetchone()

    return dict(row) if row else None
