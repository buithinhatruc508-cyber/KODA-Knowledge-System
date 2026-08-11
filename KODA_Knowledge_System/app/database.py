import sqlite3
from contextlib import contextmanager
from typing import Generator

from app.config import DATABASE_PATH


def get_connection() -> sqlite3.Connection:
    """
    Tạo kết nối đến cơ sở dữ liệu SQLite.

    Row factory giúp truy cập dữ liệu theo tên cột:
    row["ma_tro_choi"] thay vì row[0].
    """
    if not DATABASE_PATH.exists():
        raise FileNotFoundError(
            f"Không tìm thấy database tại: {DATABASE_PATH}"
        )

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


@contextmanager
def database_connection() -> Generator[sqlite3.Connection, None, None]:
    """
    Quản lý kết nối database an toàn.

    Tự động commit nếu thành công và rollback nếu xảy ra lỗi.
    """
    connection = get_connection()

    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def check_database_connection() -> bool:
    """
    Kiểm tra database có thể kết nối và truy vấn hay không.
    """
    try:
        with database_connection() as connection:
            result = connection.execute("SELECT 1").fetchone()
            return result is not None and result[0] == 1
    except (sqlite3.Error, FileNotFoundError):
        return False