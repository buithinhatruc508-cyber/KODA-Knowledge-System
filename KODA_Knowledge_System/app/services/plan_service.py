from __future__ import annotations

from typing import Any

from app.database import database_connection


def get_plan_statistics(scope: str = "Toàn hệ thống") -> dict[str, int]:
    params: tuple[Any, ...] = ()
    game_condition = ""
    if scope in {"MG17", "MG19"}:
        game_condition = "WHERE ma_tro_choi = ?"
        params = (scope,)

    with database_connection() as connection:
        plan_count = connection.execute(
            f"""
            SELECT COUNT(*) AS total
            FROM ke_hoach_noi_dung
            {game_condition}
            """,
            params,
        ).fetchone()["total"]

        item_count = connection.execute(
            f"""
            SELECT COUNT(*) AS total
            FROM muc_ke_hoach_noi_dung
            {game_condition}
            """,
            params,
        ).fetchone()["total"]

        normalized_count = connection.execute(
            f"""
            SELECT COUNT(*) AS total
            FROM muc_ke_hoach_noi_dung
            {game_condition}
            {"AND" if game_condition else "WHERE"}
            trang_thai_chuan_hoa = 'Đã chuẩn hóa'
            """,
            params,
        ).fetchone()["total"]

        linked_count = connection.execute(
            f"""
            SELECT COUNT(*) AS total
            FROM muc_ke_hoach_noi_dung
            {game_condition}
            {"AND" if game_condition else "WHERE"}
            trang_thai_lien_ket = 'Đã xác nhận'
            """,
            params,
        ).fetchone()["total"]

    return {
        "ke_hoach": int(plan_count),
        "muc_noi_dung": int(item_count),
        "da_chuan_hoa": int(normalized_count),
        "da_lien_ket": int(linked_count),
    }


def get_plan_date_range(scope: str = "Toàn hệ thống") -> tuple[str | None, str | None]:
    condition = ""
    params: tuple[Any, ...] = ()

    if scope in {"MG17", "MG19"}:
        condition = "WHERE ma_tro_choi = ?"
        params = (scope,)

    with database_connection() as connection:
        row = connection.execute(
            f"""
            SELECT
                MIN(ngay_ke_hoach) AS tu_ngay,
                MAX(ngay_ke_hoach) AS den_ngay
            FROM muc_ke_hoach_noi_dung
            {condition}
            """,
            params,
        ).fetchone()

    return row["tu_ngay"], row["den_ngay"]


def get_filter_options(scope: str = "Toàn hệ thống") -> dict[str, list[str]]:
    condition = ""
    params: tuple[Any, ...] = ()

    if scope in {"MG17", "MG19"}:
        condition = "WHERE ma_tro_choi = ?"
        params = (scope,)

    with database_connection() as connection:
        phases = connection.execute(
            f"""
            SELECT DISTINCT giai_doan_truyen_thong
            FROM muc_ke_hoach_noi_dung
            {condition}
            ORDER BY giai_doan_truyen_thong
            """,
            params,
        ).fetchall()

        activities = connection.execute(
            f"""
            SELECT DISTINCT nhom_hoat_dong
            FROM muc_ke_hoach_noi_dung
            {condition}
            ORDER BY nhom_hoat_dong
            """,
            params,
        ).fetchall()

        statuses = connection.execute(
            f"""
            SELECT DISTINCT trang_thai_chuan_hoa
            FROM muc_ke_hoach_noi_dung
            {condition}
            ORDER BY trang_thai_chuan_hoa
            """,
            params,
        ).fetchall()

    return {
        "giai_doan": [row[0] for row in phases if row[0]],
        "nhom_hoat_dong": [row[0] for row in activities if row[0]],
        "trang_thai": [row[0] for row in statuses if row[0]],
    }


def get_plans(scope: str = "Toàn hệ thống") -> list[dict[str, Any]]:
    condition = ""
    params: tuple[Any, ...] = ()

    if scope in {"MG17", "MG19"}:
        condition = "WHERE k.ma_tro_choi = ?"
        params = (scope,)

    query = f"""
        SELECT
            k.ma_ke_hoach,
            k.ma_tro_choi,
            g.ten_tro_choi,
            k.ten_ke_hoach,
            k.tu_ngay,
            k.den_ngay,
            k.tong_so_muc,
            k.trang_thai_nhap,
            k.phien_ban_du_lieu
        FROM ke_hoach_noi_dung k
        JOIN tro_choi g
            ON g.ma_tro_choi = k.ma_tro_choi
        {condition}
        ORDER BY k.ma_tro_choi, k.tu_ngay
    """

    with database_connection() as connection:
        rows = connection.execute(query, params).fetchall()

    return [dict(row) for row in rows]


def get_plan_items(
    scope: str = "Toàn hệ thống",
    *,
    search_text: str = "",
    start_date: str | None = None,
    end_date: str | None = None,
    phase: str = "Tất cả",
    activity: str = "Tất cả",
    status: str = "Tất cả",
    limit: int = 500,
) -> list[dict[str, Any]]:
    conditions: list[str] = []
    params: list[Any] = []

    if scope in {"MG17", "MG19"}:
        conditions.append("m.ma_tro_choi = ?")
        params.append(scope)

    if search_text.strip():
        conditions.append(
            """
            (
                lower(m.noi_dung_goc) LIKE lower(?)
                OR lower(m.ma_muc_ke_hoach) LIKE lower(?)
                OR lower(m.moc_ob) LIKE lower(?)
            )
            """
        )
        pattern = f"%{search_text.strip()}%"
        params.extend([pattern, pattern, pattern])

    if start_date:
        conditions.append("date(m.ngay_ke_hoach) >= date(?)")
        params.append(start_date)

    if end_date:
        conditions.append("date(m.ngay_ke_hoach) <= date(?)")
        params.append(end_date)

    if phase != "Tất cả":
        conditions.append("m.giai_doan_truyen_thong = ?")
        params.append(phase)

    if activity != "Tất cả":
        conditions.append("m.nhom_hoat_dong = ?")
        params.append(activity)

    if status != "Tất cả":
        conditions.append("m.trang_thai_chuan_hoa = ?")
        params.append(status)

    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    params.append(limit)

    query = f"""
        SELECT
            m.ma_muc_ke_hoach,
            m.ma_tro_choi,
            m.ngay_ke_hoach,
            m.thu_trong_tuan,
            m.moc_ob,
            m.giai_doan_truyen_thong,
            m.buoi,
            m.khung_gio,
            m.nhom_hoat_dong,
            m.danh_muc_goi_y,
            m.noi_dung_goc,
            m.trang_thai_chuan_hoa,
            m.trang_thai_lien_ket,
            EXISTS(
                SELECT 1
                FROM ho_so_tri_thuc_noi_dung h
                WHERE h.ma_muc_ke_hoach = m.ma_muc_ke_hoach
            ) AS da_tao_hstt
        FROM muc_ke_hoach_noi_dung m
        {where_clause}
        ORDER BY
            m.ngay_ke_hoach DESC,
            m.ma_muc_ke_hoach DESC
        LIMIT ?
    """

    with database_connection() as connection:
        rows = connection.execute(query, tuple(params)).fetchall()

    return [dict(row) for row in rows]


def get_items_by_game(scope: str = "Toàn hệ thống") -> list[dict[str, Any]]:
    condition = ""
    params: tuple[Any, ...] = ()

    if scope in {"MG17", "MG19"}:
        condition = "WHERE m.ma_tro_choi = ?"
        params = (scope,)

    query = f"""
        SELECT
            m.ma_tro_choi,
            g.ten_tro_choi,
            COUNT(*) AS tong_so
        FROM muc_ke_hoach_noi_dung m
        JOIN tro_choi g
            ON g.ma_tro_choi = m.ma_tro_choi
        {condition}
        GROUP BY m.ma_tro_choi, g.ten_tro_choi
        ORDER BY m.ma_tro_choi
    """

    with database_connection() as connection:
        rows = connection.execute(query, params).fetchall()

    return [dict(row) for row in rows]


def get_item_detail(item_code: str) -> dict[str, Any] | None:
    query = """
        SELECT
            m.*,
            g.ten_tro_choi,
            h.ma_hstt,
            h.trang_thai_ho_so,
            h.trang_thai_xac_thuc,
            h.trang_thai_ckp
        FROM muc_ke_hoach_noi_dung m
        JOIN tro_choi g
            ON g.ma_tro_choi = m.ma_tro_choi
        LEFT JOIN ho_so_tri_thuc_noi_dung h
            ON h.ma_muc_ke_hoach = m.ma_muc_ke_hoach
        WHERE m.ma_muc_ke_hoach = ?
    """

    with database_connection() as connection:
        row = connection.execute(query, (item_code,)).fetchone()

    return dict(row) if row else None
