from __future__ import annotations

from typing import Any

from app.database import database_connection


def _scope_condition(scope: str, alias: str = "m") -> tuple[str, tuple[Any, ...]]:
    if scope in {"MG17", "MG19"}:
        return f"{alias}.ma_tro_choi = ?", (scope,)
    return "", ()


def get_content_item_statistics(scope: str = "Toàn hệ thống") -> dict[str, int]:
    condition, params = _scope_condition(scope)
    where = f"WHERE {condition}" if condition else ""

    with database_connection() as connection:
        total = connection.execute(
            f"""
            SELECT COUNT(*) AS total
            FROM muc_ke_hoach_noi_dung m
            {where}
            """,
            params,
        ).fetchone()["total"]

        normalized = connection.execute(
            f"""
            SELECT COUNT(*) AS total
            FROM muc_ke_hoach_noi_dung m
            {where}
            {"AND" if where else "WHERE"}
            m.trang_thai_chuan_hoa = 'Đã chuẩn hóa'
            """,
            params,
        ).fetchone()["total"]

        linked = connection.execute(
            f"""
            SELECT COUNT(*) AS total
            FROM muc_ke_hoach_noi_dung m
            {where}
            {"AND" if where else "WHERE"}
            m.trang_thai_lien_ket = 'Đã xác nhận'
            """,
            params,
        ).fetchone()["total"]

        hstt_created = connection.execute(
            f"""
            SELECT COUNT(*) AS total
            FROM muc_ke_hoach_noi_dung m
            JOIN ho_so_tri_thuc_noi_dung h
                ON h.ma_muc_ke_hoach = m.ma_muc_ke_hoach
            {where}
            """,
            params,
        ).fetchone()["total"]

    return {
        "tong_muc": int(total),
        "da_chuan_hoa": int(normalized),
        "da_lien_ket": int(linked),
        "da_tao_hstt": int(hstt_created),
    }


def get_content_item_date_range(
    scope: str = "Toàn hệ thống",
) -> tuple[str | None, str | None]:
    condition, params = _scope_condition(scope)
    where = f"WHERE {condition}" if condition else ""

    with database_connection() as connection:
        row = connection.execute(
            f"""
            SELECT
                MIN(m.ngay_ke_hoach) AS tu_ngay,
                MAX(m.ngay_ke_hoach) AS den_ngay
            FROM muc_ke_hoach_noi_dung m
            {where}
            """,
            params,
        ).fetchone()

    return row["tu_ngay"], row["den_ngay"]


def get_content_item_filter_options(
    scope: str = "Toàn hệ thống",
) -> dict[str, list[str]]:
    condition, params = _scope_condition(scope)
    where = f"WHERE {condition}" if condition else ""

    def fetch_distinct(field: str) -> list[str]:
        with database_connection() as connection:
            rows = connection.execute(
                f"""
                SELECT DISTINCT {field}
                FROM muc_ke_hoach_noi_dung m
                {where}
                AND {field} IS NOT NULL
                AND trim({field}) <> ''
                ORDER BY {field}
                """
                if where
                else f"""
                SELECT DISTINCT {field}
                FROM muc_ke_hoach_noi_dung m
                WHERE {field} IS NOT NULL
                AND trim({field}) <> ''
                ORDER BY {field}
                """,
                params,
            ).fetchall()

        return [row[0] for row in rows]

    return {
        "giai_doan": fetch_distinct("m.giai_doan_truyen_thong"),
        "buoi": fetch_distinct("m.buoi"),
        "nhom_hoat_dong": fetch_distinct("m.nhom_hoat_dong"),
        "danh_muc": fetch_distinct("m.danh_muc_goi_y"),
        "trang_thai_chuan_hoa": fetch_distinct("m.trang_thai_chuan_hoa"),
        "trang_thai_lien_ket": fetch_distinct("m.trang_thai_lien_ket"),
    }


def get_content_items(
    scope: str = "Toàn hệ thống",
    *,
    search_text: str = "",
    start_date: str | None = None,
    end_date: str | None = None,
    phase: str = "Tất cả",
    session: str = "Tất cả",
    activity: str = "Tất cả",
    category: str = "Tất cả",
    normalize_status: str = "Tất cả",
    link_status: str = "Tất cả",
    hstt_status: str = "Tất cả",
    limit: int = 2000,
) -> list[dict[str, Any]]:
    conditions: list[str] = []
    params: list[Any] = []

    if scope in {"MG17", "MG19"}:
        conditions.append("m.ma_tro_choi = ?")
        params.append(scope)

    if search_text.strip():
        pattern = f"%{search_text.strip()}%"
        conditions.append(
            """
            (
                lower(m.ma_muc_ke_hoach) LIKE lower(?)
                OR lower(m.noi_dung_goc) LIKE lower(?)
                OR lower(m.moc_ob) LIKE lower(?)
                OR lower(m.danh_muc_goi_y) LIKE lower(?)
            )
            """
        )
        params.extend([pattern, pattern, pattern, pattern])

    if start_date:
        conditions.append("date(m.ngay_ke_hoach) >= date(?)")
        params.append(start_date)

    if end_date:
        conditions.append("date(m.ngay_ke_hoach) <= date(?)")
        params.append(end_date)

    selections = [
        ("m.giai_doan_truyen_thong", phase),
        ("m.buoi", session),
        ("m.nhom_hoat_dong", activity),
        ("m.danh_muc_goi_y", category),
        ("m.trang_thai_chuan_hoa", normalize_status),
        ("m.trang_thai_lien_ket", link_status),
    ]

    for field, value in selections:
        if value != "Tất cả":
            conditions.append(f"{field} = ?")
            params.append(value)

    if hstt_status == "Đã tạo":
        conditions.append("h.ma_hstt IS NOT NULL")
    elif hstt_status == "Chưa tạo":
        conditions.append("h.ma_hstt IS NULL")

    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    params.append(limit)

    query = f"""
        SELECT
            m.ma_muc_ke_hoach,
            m.ma_tro_choi,
            m.ngay_ke_hoach,
            m.thu_trong_tuan,
            m.tuan,
            m.moc_ob,
            m.giai_doan_truyen_thong,
            m.kenh_nhom,
            m.buoi,
            m.khung_gio,
            m.nhom_hoat_dong,
            m.danh_muc_goi_y,
            m.the_tri_thuc_goi_y,
            m.trang_thai_chuan_hoa,
            m.trang_thai_lien_ket,
            m.nguon_du_lieu,
            m.vi_tri_nguon,
            m.noi_dung_goc,
            h.ma_hstt,
            h.trang_thai_ho_so,
            h.trang_thai_xac_thuc,
            h.trang_thai_ckp
        FROM muc_ke_hoach_noi_dung m
        LEFT JOIN ho_so_tri_thuc_noi_dung h
            ON h.ma_muc_ke_hoach = m.ma_muc_ke_hoach
        {where_clause}
        ORDER BY
            m.ngay_ke_hoach DESC,
            m.ma_muc_ke_hoach DESC
        LIMIT ?
    """

    with database_connection() as connection:
        rows = connection.execute(
            query,
            tuple(params),
        ).fetchall()

    return [dict(row) for row in rows]


def get_content_by_phase(
    scope: str = "Toàn hệ thống",
) -> list[dict[str, Any]]:
    condition, params = _scope_condition(scope)
    where = f"WHERE {condition}" if condition else ""

    with database_connection() as connection:
        rows = connection.execute(
            f"""
            SELECT
                m.giai_doan_truyen_thong,
                COUNT(*) AS tong_so
            FROM muc_ke_hoach_noi_dung m
            {where}
            GROUP BY m.giai_doan_truyen_thong
            ORDER BY tong_so DESC
            """,
            params,
        ).fetchall()

    return [dict(row) for row in rows]


def get_content_by_activity(
    scope: str = "Toàn hệ thống",
    limit: int = 10,
) -> list[dict[str, Any]]:
    condition, params = _scope_condition(scope)
    where = f"WHERE {condition}" if condition else ""

    with database_connection() as connection:
        rows = connection.execute(
            f"""
            SELECT
                m.nhom_hoat_dong,
                COUNT(*) AS tong_so
            FROM muc_ke_hoach_noi_dung m
            {where}
            GROUP BY m.nhom_hoat_dong
            ORDER BY tong_so DESC
            LIMIT ?
            """,
            (*params, limit),
        ).fetchall()

    return [dict(row) for row in rows]


def get_content_item_detail(item_code: str) -> dict[str, Any] | None:
    query = """
        SELECT
            m.*,
            g.ten_tro_choi,
            h.ma_hstt,
            h.tieu_de_chuan_hoa,
            h.chu_de_chinh,
            h.trang_thai_ho_so,
            h.trang_thai_xac_thuc,
            h.trang_thai_lien_ket_tai_nguyen,
            h.trang_thai_ckp
        FROM muc_ke_hoach_noi_dung m
        JOIN tro_choi g
            ON g.ma_tro_choi = m.ma_tro_choi
        LEFT JOIN ho_so_tri_thuc_noi_dung h
            ON h.ma_muc_ke_hoach = m.ma_muc_ke_hoach
        WHERE m.ma_muc_ke_hoach = ?
    """

    with database_connection() as connection:
        row = connection.execute(
            query,
            (item_code,),
        ).fetchone()

    return dict(row) if row else None
