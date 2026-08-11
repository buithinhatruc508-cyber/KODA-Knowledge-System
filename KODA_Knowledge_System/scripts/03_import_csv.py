from __future__ import annotations

import argparse
import csv
import sqlite3
import unicodedata
from pathlib import Path


CATEGORY_MAP = {
    "Nội dung truyền thông": "DM001",
    "Thông báo": "DM002",
    "Sự kiện": "DM003",
    "Hướng dẫn": "DM004",
    "Cập nhật game": "DM005",
    "Giới thiệu tính năng": "DM006",
    "Giới thiệu nhân vật": "DM007",
    "Nội dung cộng đồng": "DM008",
    "Nội dung video": "DM009",
    "Mini game": "DM010",
    "Phát trực tiếp": "DM011",
    "Ưu đãi và nạp": "DM012",
    "Định hướng truyền thông": "DM013",
    "Hoạt động hỗ trợ": "DM014",
    "Chỉ số/KPI": "DM015",
    "Khác": "DM016",
}

TAG_SYNONYMS = {
    "Máy chủ": ["server", "server mới", "sv mới"],
    "Mã quà tặng": ["giftcode", "code", "mã quà"],
    "Bảng xếp hạng": ["bxh", "ranking", "đua top"],
    "Phát trực tiếp": ["livestream", "live"],
    "Cập nhật game": ["update", "phiên bản mới", "big update"],
    "Mini game": ["minigame", "mini-game"],
    "Cộng đồng": ["group", "fanpage", "ugc"],
    "Tải game": ["download", "mở tải"],
    "Đăng ký trước": ["đăng ký sớm", "đks"],
    "Nạp game": ["nạp", "ưu đãi nạp"],
    "Sự kiện": ["event", "event ingame", "event web"],
    "Hướng dẫn": ["guide", "cách chơi"],
    "Nhân vật/Tướng": ["tướng", "hero", "nhân vật"],
    "Tính năng game": ["gameplay", "hệ", "môn phái"],
    "Video/Clip": ["video", "clip", "teaser", "trailer"],
    "Quà tặng": ["quà", "phần thưởng", "phúc lợi"],
    "Bảo trì": ["maintenance"],
    "Ra mắt game": ["launching", "open beta", "khai mở"],
}

def normalize_text(value: str | None) -> str:
    return unicodedata.normalize("NFC", (value or "").strip())

def bool_value(value: str | None) -> int:
    return 1 if normalize_text(value).lower() in {"có", "true", "1", "yes"} else 0

def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def execute_sql_file(conn: sqlite3.Connection, path: Path) -> None:
    conn.executescript(path.read_text(encoding="utf-8"))

def ensure_tag(conn: sqlite3.Connection, tag_name: str) -> str:
    tag_name = normalize_text(tag_name)
    row = conn.execute(
        "SELECT ma_the FROM the_tri_thuc WHERE lower(ten_the)=lower(?)",
        (tag_name,),
    ).fetchone()
    if row:
        return row[0]

    count = conn.execute("SELECT COUNT(*) FROM the_tri_thuc").fetchone()[0] + 1
    code = f"THE{count:03d}"
    no_accent = "".join(
        c for c in unicodedata.normalize("NFD", tag_name)
        if unicodedata.category(c) != "Mn"
    ).lower()
    conn.execute(
        """
        INSERT INTO the_tri_thuc
        (ma_the, ten_the, ten_khong_dau, nhom_the, nguon_hinh_thanh)
        VALUES (?, ?, ?, 'Chủ đề', 'Community Plan')
        """,
        (code, tag_name, no_accent),
    )
    return code

def import_plans(conn: sqlite3.Connection, plan_rows: list[dict[str, str]]) -> None:
    grouped: dict[str, list[dict[str, str]]] = {}
    for row in plan_rows:
        grouped.setdefault(row["Mã trò chơi"], []).append(row)

    for game, rows in grouped.items():
        dates = sorted(r["Ngày kế hoạch"] for r in rows)
        code = f"KH-{game}-001"
        conn.execute(
            """
            INSERT OR REPLACE INTO ke_hoach_noi_dung
            (ma_ke_hoach, ma_tro_choi, ten_ke_hoach, ten_tep_goc,
             loai_tep, tu_ngay, den_ngay, tong_so_muc, trang_thai_nhap,
             phien_ban_du_lieu, nguon_du_lieu)
            VALUES (?, ?, ?, ?, 'CSV', ?, ?, ?, 'Đã hoàn thành', '1.0', 'Community Plan')
            """,
            (
                code,
                game,
                f"Community Plan {game}",
                f"{game}_community_plan_chuan_hoa.csv",
                dates[0],
                dates[-1],
                len(rows),
            ),
        )

    records = []
    for row in plan_rows:
        game = row["Mã trò chơi"]
        records.append((
            row["Mã mục kế hoạch"],
            f"KH-{game}-001",
            game,
            row["Ngày kế hoạch"],
            row["Thứ trong tuần"],
            row["Tuần"] or None,
            row["Mốc OB"],
            row["Giai đoạn truyền thông"],
            row["Kênh/Nhóm"],
            row["Buổi"],
            row["Khung giờ"],
            row["Nội dung gốc"],
            row["Nhóm hoạt động"],
            row["Danh mục gợi ý"],
            row["Thẻ tri thức gợi ý"],
            row["Trạng thái chuẩn hóa"],
            row["Trạng thái liên kết"],
            row["Nguồn dữ liệu"],
            row["Vị trí nguồn"],
        ))

    conn.executemany(
        """
        INSERT OR REPLACE INTO muc_ke_hoach_noi_dung
        (ma_muc_ke_hoach, ma_ke_hoach, ma_tro_choi, ngay_ke_hoach,
         thu_trong_tuan, tuan, moc_ob, giai_doan_truyen_thong, kenh_nhom,
         buoi, khung_gio, noi_dung_goc, nhom_hoat_dong, danh_muc_goi_y,
         the_tri_thuc_goi_y, trang_thai_chuan_hoa, trang_thai_lien_ket,
         nguon_du_lieu, vi_tri_nguon)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """,
        records,
    )

def import_resources(conn: sqlite3.Connection, rows: list[dict[str, str]]) -> None:
    records = []
    for row in rows:
        records.append((
            row["Mã tài nguyên"],
            row["Mã trò chơi"],
            row["Tên tệp gốc"],
            row["Đường dẫn tương đối"],
            row["Định dạng"].upper(),
            float(row["Dung lượng (MB)"] or 0),
            int(float(row["Chiều rộng (px)"] or 0)),
            int(float(row["Chiều cao (px)"] or 0)),
            row["Tỷ lệ ảnh"],
            row["Loại tài nguyên gợi ý"].replace("Banner", "Ảnh bài đăng"),
            bool_value(row["Đã đăng"]),
            row["Trạng thái siêu dữ liệu"],
            row["Trạng thái liên kết"],
            row["Nguồn dữ liệu"],
        ))

    conn.executemany(
        """
        INSERT OR REPLACE INTO tai_nguyen_truyen_thong
        (ma_tai_nguyen, ma_tro_choi, ten_tep_goc, duong_dan_tuong_doi,
         dinh_dang, dung_luong_mb, chieu_rong_px, chieu_cao_px, ty_le_anh,
         loai_tai_nguyen, da_dang, trang_thai_sieu_du_lieu,
         trang_thai_lien_ket, nguon_du_lieu)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """,
        records,
    )

def import_hstt(conn: sqlite3.Connection, rows: list[dict[str, str]]) -> None:
    records = []
    tag_links: list[tuple[str, str, str, str, str]] = []

    for row in rows:
        category = normalize_text(row["Danh mục nội dung"])
        category_code = CATEGORY_MAP.get(category, "DM016")

        records.append((
            row["Mã hồ sơ tri thức"],
            row["Mã mục kế hoạch"],
            row["Mã trò chơi"],
            row["Ngày kế hoạch"],
            row["Thứ trong tuần"],
            row["Tuần"] or "Chưa áp dụng",
            row["Mốc OB"],
            row["Giai đoạn truyền thông"],
            row["Kênh/Nhóm"],
            row["Buổi"],
            row["Khung giờ"],
            row["Nội dung gốc"],
            row["Tiêu đề chuẩn hóa"],
            row["Nhóm hoạt động"],
            category_code,
            row["Chủ đề chính"],
            row["Từ khóa tìm kiếm"],
            row["Tóm tắt hồ sơ"],
            row["Mục tiêu truyền thông"],
            row["Đối tượng hướng đến"],
            row["Lời kêu gọi hành động"],
            bool_value(row["Có sự kiện"]),
            bool_value(row["Có cập nhật game"]),
            bool_value(row["Có mã quà tặng"]),
            bool_value(row["Có phát trực tiếp"]),
            bool_value(row["Có video/clip"]),
            bool_value(row["Có nội dung cộng đồng"]),
            int(row["Số tài nguyên liên kết"] or 0),
            row["Trạng thái liên kết tài nguyên"],
            row["Trạng thái hồ sơ"],
            row["Trạng thái xác thực"],
            row["Người xác thực"] or None,
            row["Ngày xác thực"] or None,
            row["Ghi chú xác thực"] or None,
            row["Mức độ gợi ý"],
            row["Phương pháp hình thành"],
            row["Nguồn bằng chứng"],
            row["Trạng thái CKP"],
            row["Nguồn dữ liệu"],
            row["Vị trí nguồn"],
        ))

        for tag_name in [x.strip() for x in row["Thẻ tri thức"].split(";") if x.strip()]:
            tag_code = ensure_tag(conn, tag_name)
            tag_links.append((
                row["Mã hồ sơ tri thức"],
                tag_code,
                "Quy tắc",
                row["Mức độ gợi ý"],
                "Cần xác nhận",
            ))

    conn.executemany(
        """
        INSERT OR REPLACE INTO ho_so_tri_thuc_noi_dung
        (ma_hstt, ma_muc_ke_hoach, ma_tro_choi, ngay_ke_hoach,
         thu_trong_tuan, tuan, moc_ob, giai_doan_truyen_thong, kenh_nhom,
         buoi, khung_gio, noi_dung_goc, tieu_de_chuan_hoa, nhom_hoat_dong,
         ma_danh_muc, chu_de_chinh, tu_khoa_tim_kiem, tom_tat_ho_so,
         muc_tieu_truyen_thong, doi_tuong_huong_den, loi_keu_goi_hanh_dong,
         co_su_kien, co_cap_nhat_game, co_ma_qua_tang, co_phat_truc_tiep,
         co_video_clip, co_noi_dung_cong_dong, so_tai_nguyen_lien_ket,
         trang_thai_lien_ket_tai_nguyen, trang_thai_ho_so,
         trang_thai_xac_thuc, nguoi_xac_thuc, ngay_xac_thuc,
         ghi_chu_xac_thuc, muc_do_goi_y, phuong_phap_hinh_thanh,
         nguon_bang_chung, trang_thai_ckp, nguon_du_lieu, vi_tri_nguon)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """,
        records,
    )

    conn.executemany(
        """
        INSERT OR IGNORE INTO hstt_the_tri_thuc
        (ma_hstt, ma_the, nguon_gan_the, muc_do_goi_y, trang_thai_xac_nhan)
        VALUES (?,?,?,?,?)
        """,
        tag_links,
    )

def main() -> None:
    parser = argparse.ArgumentParser(description="Khởi tạo và nhập dữ liệu KODA")
    parser.add_argument("--db", required=True, type=Path)
    parser.add_argument("--schema", required=True, type=Path)
    parser.add_argument("--master", required=True, type=Path)
    parser.add_argument("--plan", required=True, type=Path)
    parser.add_argument("--resource", required=True, type=Path)
    parser.add_argument("--hstt", required=True, type=Path)
    args = parser.parse_args()

    args.db.parent.mkdir(parents=True, exist_ok=True)
    if args.db.exists():
        args.db.unlink()

    conn = sqlite3.connect(args.db)
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        execute_sql_file(conn, args.schema)
        execute_sql_file(conn, args.master)

        import_plans(conn, read_csv(args.plan))
        import_resources(conn, read_csv(args.resource))
        import_hstt(conn, read_csv(args.hstt))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    print(f"Đã tạo database: {args.db}")

if __name__ == "__main__":
    main()
