import sys
from pathlib import Path

# Cho phép script trong thư mục scripts import được package app
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app.config import APP_NAME, APP_VERSION, DATABASE_PATH
from app.database import check_database_connection
from app.queries import (
    get_games,
    get_statistics_by_game,
    get_system_statistics,
)


def print_separator() -> None:
    print("=" * 60)


def main() -> None:
    print_separator()
    print(f"{APP_NAME} - Phiên bản {APP_VERSION}")
    print_separator()

    print(f"Database: {DATABASE_PATH}")

    if not check_database_connection():
        print("Trạng thái kết nối: THẤT BẠI")
        raise SystemExit(1)

    print("Trạng thái kết nối: THÀNH CÔNG")

    print("\nDANH SÁCH TRÒ CHƠI")
    print("-" * 60)

    games = get_games()

    for game in games:
        print(
            f"- {game['ma_tro_choi']} | "
            f"{game['ten_tro_choi']} | "
            f"{game['trang_thai']}"
        )

    print("\nTHỐNG KÊ TOÀN HỆ THỐNG")
    print("-" * 60)

    statistics = get_system_statistics()

    print(f"Số trò chơi              : {statistics['tro_choi']}")
    print(
        f"Số kế hoạch nội dung      : "
        f"{statistics['ke_hoach_noi_dung']}"
    )
    print(
        f"Số mục kế hoạch           : "
        f"{statistics['muc_ke_hoach_noi_dung']}"
    )
    print(
        f"Số tài nguyên truyền thông: "
        f"{statistics['tai_nguyen_truyen_thong']}"
    )
    print(
        f"Số hồ sơ tri thức         : "
        f"{statistics['ho_so_tri_thuc_noi_dung']}"
    )
    print(
        f"Số CKP                    : "
        f"{statistics['goi_tri_thuc_noi_dung']}"
    )
    print(
        f"Số danh mục nội dung      : "
        f"{statistics['danh_muc_noi_dung']}"
    )
    print(
        f"Số thẻ tri thức           : "
        f"{statistics['the_tri_thuc']}"
    )
    print(
        f"Số quan hệ HSTT - Thẻ     : "
        f"{statistics['hstt_the_tri_thuc']}"
    )

    print("\nTHỐNG KÊ THEO TRÒ CHƠI")
    print("-" * 60)

    game_statistics = get_statistics_by_game()

    for item in game_statistics:
        print(
            f"{item['ma_tro_choi']} - {item['ten_tro_choi']}\n"
            f"  Mục kế hoạch : {item['tong_muc_ke_hoach']}\n"
            f"  Tài nguyên   : {item['tong_tai_nguyen']}\n"
            f"  HSTT         : {item['tong_hstt']}\n"
        )

    print_separator()
    print("BACKEND KODA ĐÃ KẾT NỐI DATABASE THÀNH CÔNG")
    print_separator()


if __name__ == "__main__":
    main()