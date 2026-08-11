from __future__ import annotations

from typing import Any

from app.database import database_connection


def _game_filter(scope: str, alias: str) -> tuple[str, tuple[Any, ...]]:
    if scope in {"MG17", "MG19"}:
        return f" WHERE {alias}.ma_tro_choi = ? ", (scope,)
    return "", ()


def get_dashboard_statistics(scope: str = "Toàn hệ thống") -> dict[str, int]:
    game_where, params = _game_filter(scope, "g")
    item_where, item_params = _game_filter(scope, "m")
    asset_where, asset_params = _game_filter(scope, "t")
    hstt_where, hstt_params = _game_filter(scope, "h")
    ckp_where, ckp_params = _game_filter(scope, "c")

    with database_connection() as connection:
        games = connection.execute(
            f"SELECT COUNT(*) AS total FROM tro_choi g {game_where}",
            params,
        ).fetchone()["total"]

        plans = connection.execute(
            """
            SELECT COUNT(*) AS total
            FROM ke_hoach_noi_dung k
            """
            + (" WHERE k.ma_tro_choi = ? " if scope in {"MG17", "MG19"} else ""),
            (scope,) if scope in {"MG17", "MG19"} else (),
        ).fetchone()["total"]

        items = connection.execute(
            f"SELECT COUNT(*) AS total FROM muc_ke_hoach_noi_dung m {item_where}",
            item_params,
        ).fetchone()["total"]

        assets = connection.execute(
            f"SELECT COUNT(*) AS total FROM tai_nguyen_truyen_thong t {asset_where}",
            asset_params,
        ).fetchone()["total"]

        hstt = connection.execute(
            f"SELECT COUNT(*) AS total FROM ho_so_tri_thuc_noi_dung h {hstt_where}",
            hstt_params,
        ).fetchone()["total"]

        ckp = connection.execute(
            f"SELECT COUNT(*) AS total FROM goi_tri_thuc_noi_dung c {ckp_where}",
            ckp_params,
        ).fetchone()["total"]

    return {
        "tro_choi": int(games),
        "ke_hoach_noi_dung": int(plans),
        "muc_ke_hoach_noi_dung": int(items),
        "tai_nguyen_truyen_thong": int(assets),
        "ho_so_tri_thuc_noi_dung": int(hstt),
        "goi_tri_thuc_noi_dung": int(ckp),
    }


def get_dashboard_game_statistics(scope: str = "Toàn hệ thống") -> list[dict[str, Any]]:
    condition = ""
    params: tuple[Any, ...] = ()
    if scope in {"MG17", "MG19"}:
        condition = "WHERE g.ma_tro_choi = ?"
        params = (scope,)

    query = f"""
        SELECT
            g.ma_tro_choi,
            g.ten_tro_choi,
            (
                SELECT COUNT(*)
                FROM muc_ke_hoach_noi_dung m
                WHERE m.ma_tro_choi = g.ma_tro_choi
            ) AS tong_muc_ke_hoach,
            (
                SELECT COUNT(*)
                FROM tai_nguyen_truyen_thong t
                WHERE t.ma_tro_choi = g.ma_tro_choi
            ) AS tong_tai_nguyen,
            (
                SELECT COUNT(*)
                FROM ho_so_tri_thuc_noi_dung h
                WHERE h.ma_tro_choi = g.ma_tro_choi
            ) AS tong_hstt
        FROM tro_choi g
        {condition}
        ORDER BY g.ma_tro_choi
    """

    with database_connection() as connection:
        rows = connection.execute(query, params).fetchall()

    return [dict(row) for row in rows]


def get_dashboard_category_summary(
    scope: str = "Toàn hệ thống",
    limit: int = 8,
) -> list[dict[str, Any]]:
    condition = ""
    params: list[Any] = []
    if scope in {"MG17", "MG19"}:
        condition = "AND h.ma_tro_choi = ?"
        params.append(scope)
    params.append(limit)

    query = f"""
        SELECT
            d.ten_danh_muc,
            COUNT(h.ma_hstt) AS tong_hstt
        FROM danh_muc_noi_dung d
        LEFT JOIN ho_so_tri_thuc_noi_dung h
            ON h.ma_danh_muc = d.ma_danh_muc
            {condition}
        GROUP BY d.ma_danh_muc, d.ten_danh_muc
        HAVING COUNT(h.ma_hstt) > 0
        ORDER BY tong_hstt DESC
        LIMIT ?
    """

    with database_connection() as connection:
        rows = connection.execute(query, tuple(params)).fetchall()

    return [dict(row) for row in rows]


def get_dashboard_content_by_month(
    scope: str = "Toàn hệ thống",
) -> list[dict[str, Any]]:
    condition = ""
    params: tuple[Any, ...] = ()
    if scope in {"MG17", "MG19"}:
        condition = "WHERE ma_tro_choi = ?"
        params = (scope,)

    query = f"""
        SELECT
            substr(ngay_ke_hoach, 1, 7) AS thang,
            COUNT(*) AS tong_hstt
        FROM ho_so_tri_thuc_noi_dung
        {condition}
        GROUP BY substr(ngay_ke_hoach, 1, 7)
        ORDER BY thang
    """

    with database_connection() as connection:
        rows = connection.execute(query, params).fetchall()

    return [dict(row) for row in rows]


def get_dashboard_recent_hstt(
    scope: str = "Toàn hệ thống",
    limit: int = 8,
) -> list[dict[str, Any]]:
    condition = ""
    params: list[Any] = []
    if scope in {"MG17", "MG19"}:
        condition = "WHERE h.ma_tro_choi = ?"
        params.append(scope)
    params.append(limit)

    query = f"""
        SELECT
            h.ma_hstt,
            h.ma_tro_choi,
            h.ngay_ke_hoach,
            h.tieu_de_chuan_hoa,
            h.chu_de_chinh,
            COALESCE(d.ten_danh_muc, 'Chưa phân loại') AS ten_danh_muc,
            h.trang_thai_ho_so,
            h.trang_thai_xac_thuc
        FROM ho_so_tri_thuc_noi_dung h
        LEFT JOIN danh_muc_noi_dung d
            ON d.ma_danh_muc = h.ma_danh_muc
        {condition}
        ORDER BY h.ngay_ke_hoach DESC, h.ma_hstt DESC
        LIMIT ?
    """

    with database_connection() as connection:
        rows = connection.execute(query, tuple(params)).fetchall()

    return [dict(row) for row in rows]


def get_dashboard_progress(scope: str = "Toàn hệ thống") -> dict[str, int]:
    condition = ""
    params: tuple[Any, ...] = ()
    if scope in {"MG17", "MG19"}:
        condition = "WHERE ma_tro_choi = ?"
        params = (scope,)

    with database_connection() as connection:
        total = connection.execute(
            f"SELECT COUNT(*) AS total FROM ho_so_tri_thuc_noi_dung {condition}",
            params,
        ).fetchone()["total"]

        linked = connection.execute(
            f"""
            SELECT COUNT(*) AS total
            FROM ho_so_tri_thuc_noi_dung
            {condition}
            {"AND" if condition else "WHERE"} trang_thai_lien_ket_tai_nguyen = 'Đã xác nhận'
            """,
            params,
        ).fetchone()["total"]

        verified = connection.execute(
            f"""
            SELECT COUNT(*) AS total
            FROM ho_so_tri_thuc_noi_dung
            {condition}
            {"AND" if condition else "WHERE"} trang_thai_xac_thuc = 'Đã xác thực'
            """,
            params,
        ).fetchone()["total"]

        ckp = connection.execute(
            f"""
            SELECT COUNT(*) AS total
            FROM ho_so_tri_thuc_noi_dung
            {condition}
            {"AND" if condition else "WHERE"} trang_thai_ckp = 'Đã tạo'
            """,
            params,
        ).fetchone()["total"]

    return {
        "total": int(total),
        "linked": int(linked),
        "verified": int(verified),
        "ckp": int(ckp),
    }
