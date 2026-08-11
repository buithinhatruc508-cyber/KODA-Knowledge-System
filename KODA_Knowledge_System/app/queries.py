from typing import Any

from app.database import database_connection


def get_games() -> list[dict[str, Any]]:
    """
    Lấy danh sách trò chơi đang có trong hệ thống.
    """
    query = """
        SELECT
            ma_tro_choi,
            ten_tro_choi,
            ten_ngan,
            trang_thai
        FROM tro_choi
        ORDER BY ma_tro_choi
    """

    with database_connection() as connection:
        rows = connection.execute(query).fetchall()

    return [dict(row) for row in rows]


def count_records(table_name: str) -> int:
    """
    Đếm số bản ghi của một bảng.

    Chỉ cho phép truy vấn các bảng được khai báo để tránh SQL Injection.
    """
    allowed_tables = {
        "tro_choi",
        "ke_hoach_noi_dung",
        "muc_ke_hoach_noi_dung",
        "tai_nguyen_truyen_thong",
        "ho_so_tri_thuc_noi_dung",
        "goi_tri_thuc_noi_dung",
        "danh_muc_noi_dung",
        "the_tri_thuc",
        "hstt_the_tri_thuc",
    }

    if table_name not in allowed_tables:
        raise ValueError(f"Bảng không hợp lệ: {table_name}")

    query = f"SELECT COUNT(*) AS total FROM {table_name}"

    with database_connection() as connection:
        row = connection.execute(query).fetchone()

    return int(row["total"])


def get_system_statistics() -> dict[str, int]:
    """
    Lấy các chỉ số tổng quan của hệ thống.
    """
    return {
        "tro_choi": count_records("tro_choi"),
        "ke_hoach_noi_dung": count_records("ke_hoach_noi_dung"),
        "muc_ke_hoach_noi_dung": count_records(
            "muc_ke_hoach_noi_dung"
        ),
        "tai_nguyen_truyen_thong": count_records(
            "tai_nguyen_truyen_thong"
        ),
        "ho_so_tri_thuc_noi_dung": count_records(
            "ho_so_tri_thuc_noi_dung"
        ),
        "goi_tri_thuc_noi_dung": count_records(
            "goi_tri_thuc_noi_dung"
        ),
        "danh_muc_noi_dung": count_records(
            "danh_muc_noi_dung"
        ),
        "the_tri_thuc": count_records("the_tri_thuc"),
        "hstt_the_tri_thuc": count_records(
            "hstt_the_tri_thuc"
        ),
    }


def get_statistics_by_game() -> list[dict[str, Any]]:
    """
    Thống kê số mục kế hoạch, tài nguyên và HSTT theo từng game.
    """
    query = """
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
        ORDER BY g.ma_tro_choi
    """

    with database_connection() as connection:
        rows = connection.execute(query).fetchall()

    return [dict(row) for row in rows]

def get_hstt_status_summary() -> list[dict[str, Any]]:
    """
    Thống kê Hồ sơ tri thức theo trạng thái xử lý.
    """
    query = """
        SELECT
            trang_thai_ho_so,
            COUNT(*) AS tong_so
        FROM ho_so_tri_thuc_noi_dung
        GROUP BY trang_thai_ho_so
        ORDER BY tong_so DESC
    """

    with database_connection() as connection:
        rows = connection.execute(query).fetchall()

    return [dict(row) for row in rows]


def get_verification_status_summary() -> list[dict[str, Any]]:
    """
    Thống kê Hồ sơ tri thức theo trạng thái xác thực.
    """
    query = """
        SELECT
            trang_thai_xac_thuc,
            COUNT(*) AS tong_so
        FROM ho_so_tri_thuc_noi_dung
        GROUP BY trang_thai_xac_thuc
        ORDER BY tong_so DESC
    """

    with database_connection() as connection:
        rows = connection.execute(query).fetchall()

    return [dict(row) for row in rows]


def get_category_summary(limit: int = 8) -> list[dict[str, Any]]:
    """
    Thống kê các danh mục nội dung có nhiều HSTT nhất.
    """
    query = """
        SELECT
            d.ten_danh_muc,
            COUNT(h.ma_hstt) AS tong_hstt
        FROM danh_muc_noi_dung d
        LEFT JOIN ho_so_tri_thuc_noi_dung h
            ON h.ma_danh_muc = d.ma_danh_muc
        GROUP BY
            d.ma_danh_muc,
            d.ten_danh_muc
        HAVING COUNT(h.ma_hstt) > 0
        ORDER BY tong_hstt DESC
        LIMIT ?
    """

    with database_connection() as connection:
        rows = connection.execute(query, (limit,)).fetchall()

    return [dict(row) for row in rows]


def get_content_by_month() -> list[dict[str, Any]]:
    """
    Thống kê số HSTT theo tháng kế hoạch.
    """
    query = """
        SELECT
            substr(ngay_ke_hoach, 1, 7) AS thang,
            COUNT(*) AS tong_hstt
        FROM ho_so_tri_thuc_noi_dung
        GROUP BY substr(ngay_ke_hoach, 1, 7)
        ORDER BY thang
    """

    with database_connection() as connection:
        rows = connection.execute(query).fetchall()

    return [dict(row) for row in rows]


def get_recent_hstt(limit: int = 8) -> list[dict[str, Any]]:
    """
    Lấy danh sách HSTT mới nhất theo ngày kế hoạch.
    """
    query = """
        SELECT
            h.ma_hstt,
            h.ma_tro_choi,
            g.ten_tro_choi,
            h.ngay_ke_hoach,
            h.tieu_de_chuan_hoa,
            h.chu_de_chinh,
            d.ten_danh_muc,
            h.trang_thai_ho_so,
            h.trang_thai_xac_thuc
        FROM ho_so_tri_thuc_noi_dung h
        JOIN tro_choi g
            ON g.ma_tro_choi = h.ma_tro_choi
        LEFT JOIN danh_muc_noi_dung d
            ON d.ma_danh_muc = h.ma_danh_muc
        ORDER BY
            h.ngay_ke_hoach DESC,
            h.ma_hstt DESC
        LIMIT ?
    """

    with database_connection() as connection:
        rows = connection.execute(query, (limit,)).fetchall()

    return [dict(row) for row in rows]