from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path


EXPECTED = {
    "tro_choi": 2,
    "ke_hoach_noi_dung": 2,
    "muc_ke_hoach_noi_dung": 794,
    "tai_nguyen_truyen_thong": 531,
    "ho_so_tri_thuc_noi_dung": 794,
    "goi_tri_thuc_noi_dung": 0,
}

TABLES = [
    "tro_choi", "ke_hoach_noi_dung", "muc_ke_hoach_noi_dung",
    "tai_nguyen_truyen_thong", "lien_ket_hstt_tai_nguyen",
    "danh_muc_noi_dung", "the_tri_thuc", "hstt_the_tri_thuc",
    "ho_so_tri_thuc_noi_dung", "goi_tri_thuc_noi_dung",
    "ckp_tai_nguyen", "bang_chung_tri_thuc", "quan_he_tri_thuc",
    "nguoi_dung", "vai_tro", "nguoi_dung_vai_tro",
    "phan_hoi_nguoi_dung", "lich_su_thay_doi", "lich_su_truy_van_ai",
]

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", required=True, type=Path)
    args = parser.parse_args()

    conn = sqlite3.connect(args.db)
    try:
        fk_errors = conn.execute("PRAGMA foreign_key_check").fetchall()
        integrity = conn.execute("PRAGMA integrity_check").fetchone()[0]

        print("=== KẾT QUẢ KIỂM TRA DATABASE KODA ===")
        print(f"Integrity check: {integrity}")
        print(f"Foreign key errors: {len(fk_errors)}")
        print()

        failed = False
        for table in TABLES:
            count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            expected = EXPECTED.get(table)
            status = "OK"
            if expected is not None and count != expected:
                status = f"SAI (mong đợi {expected})"
                failed = True
            print(f"{table:35s}: {count:6d}  {status}")

        duplicate_hstt = conn.execute(
            """
            SELECT COUNT(*) FROM (
                SELECT ma_muc_ke_hoach
                FROM ho_so_tri_thuc_noi_dung
                GROUP BY ma_muc_ke_hoach
                HAVING COUNT(*) > 1
            )
            """
        ).fetchone()[0]
        print(f"\nMục kế hoạch sinh nhiều HSTT: {duplicate_hstt}")

        mixed_games = conn.execute(
            """
            SELECT COUNT(*)
            FROM ho_so_tri_thuc_noi_dung h
            JOIN muc_ke_hoach_noi_dung m
              ON h.ma_muc_ke_hoach = m.ma_muc_ke_hoach
            WHERE h.ma_tro_choi <> m.ma_tro_choi
            """
        ).fetchone()[0]
        print(f"HSTT bị trộn game: {mixed_games}")

        if integrity != "ok" or fk_errors or duplicate_hstt or mixed_games:
            failed = True

        if failed:
            raise SystemExit(1)
    finally:
        conn.close()

if __name__ == "__main__":
    main()
