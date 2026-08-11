PRAGMA foreign_keys = ON;

BEGIN TRANSACTION;

CREATE TABLE IF NOT EXISTS tro_choi (
    ma_tro_choi TEXT PRIMARY KEY,
    ten_tro_choi TEXT NOT NULL UNIQUE,
    ten_ngan TEXT,
    mo_ta TEXT,
    trang_thai TEXT NOT NULL DEFAULT 'Đang hoạt động'
        CHECK (trang_thai IN ('Đang hoạt động', 'Tạm dừng', 'Đã lưu trữ')),
    ngay_bat_dau_quan_ly TEXT,
    ngay_tao TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ngay_cap_nhat TEXT
);

CREATE TABLE IF NOT EXISTS vai_tro (
    ma_vai_tro TEXT PRIMARY KEY,
    ten_vai_tro TEXT NOT NULL UNIQUE,
    mo_ta TEXT,
    muc_do_quyen INTEGER NOT NULL DEFAULT 1 CHECK (muc_do_quyen BETWEEN 1 AND 4),
    la_vai_tro_he_thong INTEGER NOT NULL DEFAULT 1 CHECK (la_vai_tro_he_thong IN (0,1)),
    trang_thai INTEGER NOT NULL DEFAULT 1 CHECK (trang_thai IN (0,1)),
    ngay_tao TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ngay_cap_nhat TEXT
);

CREATE TABLE IF NOT EXISTS nguoi_dung (
    ma_nguoi_dung TEXT PRIMARY KEY,
    ten_dang_nhap TEXT NOT NULL UNIQUE,
    mat_khau_bam TEXT NOT NULL,
    ho_ten TEXT NOT NULL,
    email TEXT UNIQUE,
    so_dien_thoai TEXT,
    bo_phan TEXT,
    chuc_danh TEXT,
    anh_dai_dien TEXT,
    trang_thai_tai_khoan TEXT NOT NULL DEFAULT 'Đang hoạt động'
        CHECK (trang_thai_tai_khoan IN ('Đang hoạt động', 'Tạm khóa', 'Ngừng hoạt động')),
    lan_dang_nhap_cuoi TEXT,
    nguoi_tao TEXT,
    ngay_tao TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ngay_cap_nhat TEXT,
    FOREIGN KEY (nguoi_tao) REFERENCES nguoi_dung(ma_nguoi_dung)
        ON UPDATE RESTRICT ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS ke_hoach_noi_dung (
    ma_ke_hoach TEXT PRIMARY KEY,
    ma_tro_choi TEXT NOT NULL,
    ten_ke_hoach TEXT NOT NULL,
    ten_tep_goc TEXT NOT NULL,
    duong_dan_tep TEXT,
    loai_tep TEXT NOT NULL DEFAULT 'CSV'
        CHECK (loai_tep IN ('CSV', 'XLSX', 'XLS')),
    tu_ngay TEXT NOT NULL,
    den_ngay TEXT NOT NULL,
    tong_so_muc INTEGER NOT NULL DEFAULT 0 CHECK (tong_so_muc >= 0),
    trang_thai_nhap TEXT NOT NULL DEFAULT 'Chưa xử lý'
        CHECK (trang_thai_nhap IN ('Chưa xử lý', 'Đang xử lý', 'Đã hoàn thành', 'Có lỗi', 'Đã lưu trữ')),
    phien_ban_du_lieu TEXT NOT NULL DEFAULT '1.0',
    nguon_du_lieu TEXT NOT NULL DEFAULT 'Community Plan',
    nguoi_nhap TEXT,
    thoi_diem_nhap TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ghi_chu TEXT,
    CHECK (date(tu_ngay) <= date(den_ngay)),
    FOREIGN KEY (ma_tro_choi) REFERENCES tro_choi(ma_tro_choi)
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    FOREIGN KEY (nguoi_nhap) REFERENCES nguoi_dung(ma_nguoi_dung)
        ON UPDATE RESTRICT ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS muc_ke_hoach_noi_dung (
    ma_muc_ke_hoach TEXT PRIMARY KEY,
    ma_ke_hoach TEXT NOT NULL,
    ma_tro_choi TEXT NOT NULL,
    ngay_ke_hoach TEXT NOT NULL,
    thu_trong_tuan TEXT NOT NULL
        CHECK (thu_trong_tuan IN ('Thứ Hai','Thứ Ba','Thứ Tư','Thứ Năm','Thứ Sáu','Thứ Bảy','Chủ Nhật')),
    tuan TEXT,
    moc_ob TEXT NOT NULL,
    giai_doan_truyen_thong TEXT NOT NULL,
    kenh_nhom TEXT NOT NULL DEFAULT 'Nội dung',
    buoi TEXT NOT NULL DEFAULT 'Sáng'
        CHECK (buoi IN ('Sáng','Tối')),
    khung_gio TEXT NOT NULL DEFAULT '08:00-15:00',
    noi_dung_goc TEXT NOT NULL,
    nhom_hoat_dong TEXT NOT NULL DEFAULT 'Nội dung truyền thông',
    danh_muc_goi_y TEXT NOT NULL DEFAULT 'Nội dung truyền thông',
    the_tri_thuc_goi_y TEXT NOT NULL DEFAULT 'Nội dung truyền thông',
    trang_thai_chuan_hoa TEXT NOT NULL DEFAULT 'Đã chuẩn hóa'
        CHECK (trang_thai_chuan_hoa IN ('Đã trích xuất','Đã chuẩn hóa','Cần kiểm tra','Không hợp lệ')),
    trang_thai_lien_ket TEXT NOT NULL DEFAULT 'Chưa liên kết'
        CHECK (trang_thai_lien_ket IN ('Chưa liên kết','Được gợi ý','Đã xác nhận','Từ chối','Cần xem xét')),
    nguon_du_lieu TEXT NOT NULL DEFAULT 'Community Plan',
    vi_tri_nguon TEXT NOT NULL,
    ngay_tao TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ngay_cap_nhat TEXT,
    FOREIGN KEY (ma_ke_hoach) REFERENCES ke_hoach_noi_dung(ma_ke_hoach)
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    FOREIGN KEY (ma_tro_choi) REFERENCES tro_choi(ma_tro_choi)
        ON UPDATE RESTRICT ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS tai_nguyen_truyen_thong (
    ma_tai_nguyen TEXT PRIMARY KEY,
    ma_tro_choi TEXT NOT NULL,
    ten_tep_goc TEXT NOT NULL,
    duong_dan_tuong_doi TEXT NOT NULL,
    dinh_dang TEXT NOT NULL CHECK (dinh_dang IN ('PNG','JPG','JPEG')),
    dung_luong_mb REAL NOT NULL DEFAULT 0 CHECK (dung_luong_mb >= 0),
    chieu_rong_px INTEGER NOT NULL CHECK (chieu_rong_px > 0),
    chieu_cao_px INTEGER NOT NULL CHECK (chieu_cao_px > 0),
    ty_le_anh TEXT NOT NULL,
    loai_tai_nguyen TEXT NOT NULL DEFAULT 'Ảnh bài đăng',
    da_dang INTEGER NOT NULL DEFAULT 1 CHECK (da_dang IN (0,1)),
    trang_thai_sieu_du_lieu TEXT NOT NULL DEFAULT 'Đã trích xuất'
        CHECK (trang_thai_sieu_du_lieu IN ('Chưa xử lý','Đã trích xuất','Đã xác minh','Cần chỉnh sửa')),
    trang_thai_lien_ket TEXT NOT NULL DEFAULT 'Chưa liên kết'
        CHECK (trang_thai_lien_ket IN ('Chưa liên kết','Được gợi ý','Đã xác nhận','Từ chối','Cần xem xét')),
    nguon_du_lieu TEXT NOT NULL,
    ngay_nhap_he_thong TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ghi_chu TEXT,
    FOREIGN KEY (ma_tro_choi) REFERENCES tro_choi(ma_tro_choi)
        ON UPDATE RESTRICT ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS danh_muc_noi_dung (
    ma_danh_muc TEXT PRIMARY KEY,
    ten_danh_muc TEXT NOT NULL UNIQUE,
    ma_danh_muc_cha TEXT,
    mo_ta TEXT,
    tu_khoa_nhan_dien TEXT,
    thu_tu_hien_thi INTEGER NOT NULL DEFAULT 0,
    trang_thai INTEGER NOT NULL DEFAULT 1 CHECK (trang_thai IN (0,1)),
    nguoi_tao TEXT,
    ngay_tao TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ngay_cap_nhat TEXT,
    CHECK (ma_danh_muc_cha IS NULL OR ma_danh_muc_cha <> ma_danh_muc),
    FOREIGN KEY (ma_danh_muc_cha) REFERENCES danh_muc_noi_dung(ma_danh_muc)
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    FOREIGN KEY (nguoi_tao) REFERENCES nguoi_dung(ma_nguoi_dung)
        ON UPDATE RESTRICT ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS the_tri_thuc (
    ma_the TEXT PRIMARY KEY,
    ten_the TEXT NOT NULL UNIQUE,
    ten_khong_dau TEXT NOT NULL,
    nhom_the TEXT NOT NULL DEFAULT 'Chủ đề',
    tu_dong_nghia TEXT,
    mo_ta TEXT,
    trang_thai INTEGER NOT NULL DEFAULT 1 CHECK (trang_thai IN (0,1)),
    nguon_hinh_thanh TEXT NOT NULL DEFAULT 'Community Plan',
    nguoi_tao TEXT,
    ngay_tao TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ngay_cap_nhat TEXT,
    FOREIGN KEY (nguoi_tao) REFERENCES nguoi_dung(ma_nguoi_dung)
        ON UPDATE RESTRICT ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS ho_so_tri_thuc_noi_dung (
    ma_hstt TEXT PRIMARY KEY,
    ma_muc_ke_hoach TEXT NOT NULL UNIQUE,
    ma_tro_choi TEXT NOT NULL,
    ngay_ke_hoach TEXT NOT NULL,
    thu_trong_tuan TEXT NOT NULL,
    tuan TEXT NOT NULL DEFAULT 'Chưa áp dụng',
    moc_ob TEXT NOT NULL,
    giai_doan_truyen_thong TEXT NOT NULL,
    kenh_nhom TEXT NOT NULL,
    buoi TEXT NOT NULL,
    khung_gio TEXT NOT NULL,
    noi_dung_goc TEXT NOT NULL,
    tieu_de_chuan_hoa TEXT NOT NULL,
    nhom_hoat_dong TEXT NOT NULL,
    ma_danh_muc TEXT,
    chu_de_chinh TEXT NOT NULL,
    tu_khoa_tim_kiem TEXT NOT NULL,
    tom_tat_ho_so TEXT NOT NULL,
    muc_tieu_truyen_thong TEXT NOT NULL DEFAULT 'Duy trì truyền thông',
    doi_tuong_huong_den TEXT NOT NULL DEFAULT 'Người chơi mục tiêu',
    loi_keu_goi_hanh_dong TEXT NOT NULL DEFAULT 'Chưa xác định',
    co_su_kien INTEGER NOT NULL DEFAULT 0 CHECK (co_su_kien IN (0,1)),
    co_cap_nhat_game INTEGER NOT NULL DEFAULT 0 CHECK (co_cap_nhat_game IN (0,1)),
    co_ma_qua_tang INTEGER NOT NULL DEFAULT 0 CHECK (co_ma_qua_tang IN (0,1)),
    co_phat_truc_tiep INTEGER NOT NULL DEFAULT 0 CHECK (co_phat_truc_tiep IN (0,1)),
    co_video_clip INTEGER NOT NULL DEFAULT 0 CHECK (co_video_clip IN (0,1)),
    co_noi_dung_cong_dong INTEGER NOT NULL DEFAULT 0 CHECK (co_noi_dung_cong_dong IN (0,1)),
    so_tai_nguyen_lien_ket INTEGER NOT NULL DEFAULT 0 CHECK (so_tai_nguyen_lien_ket >= 0),
    trang_thai_lien_ket_tai_nguyen TEXT NOT NULL DEFAULT 'Chưa liên kết'
        CHECK (trang_thai_lien_ket_tai_nguyen IN ('Chưa liên kết','Được gợi ý','Đã xác nhận','Từ chối','Cần xem xét')),
    trang_thai_ho_so TEXT NOT NULL DEFAULT 'Đã chuẩn hóa'
        CHECK (trang_thai_ho_so IN ('Đã trích xuất','Đã chuẩn hóa','Đã gợi ý tài nguyên','Đã xác thực','Đã tạo CKP')),
    trang_thai_xac_thuc TEXT NOT NULL DEFAULT 'Cần xác nhận'
        CHECK (trang_thai_xac_thuc IN ('Cần xác nhận','Đã xác thực','Từ chối','Cần chỉnh sửa')),
    nguoi_xac_thuc TEXT,
    ngay_xac_thuc TEXT,
    ghi_chu_xac_thuc TEXT,
    muc_do_goi_y TEXT NOT NULL DEFAULT 'Trung bình'
        CHECK (muc_do_goi_y IN ('Thấp','Trung bình','Cao')),
    phuong_phap_hinh_thanh TEXT NOT NULL DEFAULT 'Sinh bán tự động từ Community Plan',
    nguon_bang_chung TEXT NOT NULL DEFAULT 'Community Plan',
    trang_thai_ckp TEXT NOT NULL DEFAULT 'Chưa tạo'
        CHECK (trang_thai_ckp IN ('Chưa tạo','Đã tạo')),
    nguon_du_lieu TEXT NOT NULL,
    vi_tri_nguon TEXT NOT NULL,
    ngay_tao TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ngay_cap_nhat TEXT,
    CHECK (
        trang_thai_xac_thuc <> 'Đã xác thực'
        OR (nguoi_xac_thuc IS NOT NULL AND ngay_xac_thuc IS NOT NULL)
    ),
    FOREIGN KEY (ma_muc_ke_hoach) REFERENCES muc_ke_hoach_noi_dung(ma_muc_ke_hoach)
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    FOREIGN KEY (ma_tro_choi) REFERENCES tro_choi(ma_tro_choi)
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    FOREIGN KEY (ma_danh_muc) REFERENCES danh_muc_noi_dung(ma_danh_muc)
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    FOREIGN KEY (nguoi_xac_thuc) REFERENCES nguoi_dung(ma_nguoi_dung)
        ON UPDATE RESTRICT ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS lien_ket_hstt_tai_nguyen (
    ma_lien_ket TEXT PRIMARY KEY,
    ma_hstt TEXT NOT NULL,
    ma_tai_nguyen TEXT NOT NULL,
    vai_tro_tai_nguyen TEXT NOT NULL DEFAULT 'Ảnh chính'
        CHECK (vai_tro_tai_nguyen IN ('Ảnh chính','Ảnh phụ','Ảnh bìa','Ảnh trong chuỗi')),
    thu_tu_hien_thi INTEGER NOT NULL DEFAULT 1 CHECK (thu_tu_hien_thi >= 1),
    phuong_phap_lien_ket TEXT NOT NULL DEFAULT 'Hệ thống gợi ý'
        CHECK (phuong_phap_lien_ket IN ('Hệ thống gợi ý','Người dùng liên kết','Nhập từ nguồn xác thực')),
    ly_do_goi_y TEXT,
    muc_do_phu_hop TEXT NOT NULL DEFAULT 'Trung bình'
        CHECK (muc_do_phu_hop IN ('Thấp','Trung bình','Cao')),
    trang_thai_xac_nhan TEXT NOT NULL DEFAULT 'Được gợi ý'
        CHECK (trang_thai_xac_nhan IN ('Được gợi ý','Đã xác nhận','Từ chối','Cần xem xét')),
    nguoi_xac_nhan TEXT,
    ngay_xac_nhan TEXT,
    ghi_chu_xac_nhan TEXT,
    ngay_tao TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ngay_cap_nhat TEXT,
    UNIQUE (ma_hstt, ma_tai_nguyen),
    CHECK (
        trang_thai_xac_nhan <> 'Đã xác nhận'
        OR (nguoi_xac_nhan IS NOT NULL AND ngay_xac_nhan IS NOT NULL)
    ),
    FOREIGN KEY (ma_hstt) REFERENCES ho_so_tri_thuc_noi_dung(ma_hstt)
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    FOREIGN KEY (ma_tai_nguyen) REFERENCES tai_nguyen_truyen_thong(ma_tai_nguyen)
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    FOREIGN KEY (nguoi_xac_nhan) REFERENCES nguoi_dung(ma_nguoi_dung)
        ON UPDATE RESTRICT ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS hstt_the_tri_thuc (
    ma_hstt TEXT NOT NULL,
    ma_the TEXT NOT NULL,
    nguon_gan_the TEXT NOT NULL DEFAULT 'Quy tắc'
        CHECK (nguon_gan_the IN ('Quy tắc','AI gợi ý','Người dùng','Nhập từ nguồn')),
    muc_do_goi_y TEXT NOT NULL DEFAULT 'Trung bình'
        CHECK (muc_do_goi_y IN ('Thấp','Trung bình','Cao')),
    trang_thai_xac_nhan TEXT NOT NULL DEFAULT 'Cần xác nhận'
        CHECK (trang_thai_xac_nhan IN ('Cần xác nhận','Đã xác nhận','Từ chối','Cần chỉnh sửa')),
    nguoi_xac_nhan TEXT,
    ngay_xac_nhan TEXT,
    ghi_chu TEXT,
    ngay_tao TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (ma_hstt, ma_the),
    FOREIGN KEY (ma_hstt) REFERENCES ho_so_tri_thuc_noi_dung(ma_hstt)
        ON UPDATE RESTRICT ON DELETE CASCADE,
    FOREIGN KEY (ma_the) REFERENCES the_tri_thuc(ma_the)
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    FOREIGN KEY (nguoi_xac_nhan) REFERENCES nguoi_dung(ma_nguoi_dung)
        ON UPDATE RESTRICT ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS goi_tri_thuc_noi_dung (
    ma_ckp TEXT PRIMARY KEY,
    ma_hstt TEXT NOT NULL UNIQUE,
    ma_tro_choi TEXT NOT NULL,
    ma_danh_muc TEXT NOT NULL,
    tieu_de_ckp TEXT NOT NULL,
    tom_tat_ckp TEXT NOT NULL,
    noi_dung_tri_thuc TEXT NOT NULL,
    ngu_canh_su_dung TEXT,
    muc_tieu_truyen_thong TEXT NOT NULL,
    doi_tuong_huong_den TEXT NOT NULL,
    loi_keu_goi_hanh_dong TEXT,
    ngay_noi_dung TEXT NOT NULL,
    giai_doan_truyen_thong TEXT NOT NULL,
    trang_thai_ckp TEXT NOT NULL DEFAULT 'Đang hoạt động'
        CHECK (trang_thai_ckp IN ('Đang hoạt động','Cần cập nhật','Đã lưu trữ','Ngừng sử dụng')),
    phien_ban INTEGER NOT NULL DEFAULT 1 CHECK (phien_ban >= 1),
    nguoi_tao TEXT NOT NULL,
    ngay_tao TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    nguoi_cap_nhat TEXT,
    ngay_cap_nhat TEXT,
    ghi_chu TEXT,
    FOREIGN KEY (ma_hstt) REFERENCES ho_so_tri_thuc_noi_dung(ma_hstt)
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    FOREIGN KEY (ma_tro_choi) REFERENCES tro_choi(ma_tro_choi)
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    FOREIGN KEY (ma_danh_muc) REFERENCES danh_muc_noi_dung(ma_danh_muc)
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    FOREIGN KEY (nguoi_tao) REFERENCES nguoi_dung(ma_nguoi_dung)
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    FOREIGN KEY (nguoi_cap_nhat) REFERENCES nguoi_dung(ma_nguoi_dung)
        ON UPDATE RESTRICT ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS ckp_tai_nguyen (
    ma_ckp TEXT NOT NULL,
    ma_tai_nguyen TEXT NOT NULL,
    vai_tro_tai_nguyen TEXT NOT NULL DEFAULT 'Ảnh chính'
        CHECK (vai_tro_tai_nguyen IN ('Ảnh chính','Ảnh phụ','Ảnh bìa','Ảnh trong chuỗi')),
    thu_tu_hien_thi INTEGER NOT NULL DEFAULT 1 CHECK (thu_tu_hien_thi >= 1),
    la_tai_nguyen_dai_dien INTEGER NOT NULL DEFAULT 0 CHECK (la_tai_nguyen_dai_dien IN (0,1)),
    nguon_lien_ket TEXT NOT NULL DEFAULT 'Liên kết HSTT đã xác nhận',
    nguoi_xac_nhan TEXT NOT NULL,
    ngay_xac_nhan TEXT NOT NULL,
    ghi_chu TEXT,
    ngay_tao TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (ma_ckp, ma_tai_nguyen),
    FOREIGN KEY (ma_ckp) REFERENCES goi_tri_thuc_noi_dung(ma_ckp)
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    FOREIGN KEY (ma_tai_nguyen) REFERENCES tai_nguyen_truyen_thong(ma_tai_nguyen)
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    FOREIGN KEY (nguoi_xac_nhan) REFERENCES nguoi_dung(ma_nguoi_dung)
        ON UPDATE RESTRICT ON DELETE RESTRICT
);

CREATE UNIQUE INDEX IF NOT EXISTS ux_ckp_tai_nguyen_dai_dien
ON ckp_tai_nguyen(ma_ckp)
WHERE la_tai_nguyen_dai_dien = 1;

CREATE TABLE IF NOT EXISTS bang_chung_tri_thuc (
    ma_bang_chung TEXT PRIMARY KEY,
    ma_hstt TEXT,
    ma_ckp TEXT,
    loai_nguon TEXT NOT NULL
        CHECK (loai_nguon IN ('Community Plan','Hồ sơ tri thức','Tài nguyên truyền thông','Người dùng xác thực','Bài đăng thực tế','Nguồn khác')),
    ma_doi_tuong_nguon TEXT NOT NULL,
    ten_nguon TEXT NOT NULL,
    duong_dan_nguon TEXT,
    vi_tri_nguon TEXT,
    noi_dung_bang_chung TEXT,
    trang_thai_xac_minh TEXT NOT NULL DEFAULT 'Chưa kiểm tra'
        CHECK (trang_thai_xac_minh IN ('Chưa kiểm tra','Hợp lệ','Không hợp lệ','Cần bổ sung')),
    nguoi_xac_minh TEXT,
    ngay_xac_minh TEXT,
    ghi_chu TEXT,
    ngay_tao TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK (ma_hstt IS NOT NULL OR ma_ckp IS NOT NULL),
    FOREIGN KEY (ma_hstt) REFERENCES ho_so_tri_thuc_noi_dung(ma_hstt)
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    FOREIGN KEY (ma_ckp) REFERENCES goi_tri_thuc_noi_dung(ma_ckp)
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    FOREIGN KEY (nguoi_xac_minh) REFERENCES nguoi_dung(ma_nguoi_dung)
        ON UPDATE RESTRICT ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS quan_he_tri_thuc (
    ma_quan_he TEXT PRIMARY KEY,
    ckp_nguon TEXT NOT NULL,
    ckp_dich TEXT NOT NULL,
    loai_quan_he TEXT NOT NULL,
    mo_ta_quan_he TEXT,
    nguon_phat_hien TEXT NOT NULL DEFAULT 'Quy tắc'
        CHECK (nguon_phat_hien IN ('Quy tắc','AI gợi ý','Người dùng','Nhập từ nguồn')),
    muc_do_lien_quan TEXT NOT NULL DEFAULT 'Trung bình'
        CHECK (muc_do_lien_quan IN ('Thấp','Trung bình','Cao')),
    trang_thai_xac_nhan TEXT NOT NULL DEFAULT 'Cần xác nhận'
        CHECK (trang_thai_xac_nhan IN ('Cần xác nhận','Đã xác nhận','Từ chối','Cần chỉnh sửa')),
    nguoi_xac_nhan TEXT,
    ngay_xac_nhan TEXT,
    ghi_chu TEXT,
    ngay_tao TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ngay_cap_nhat TEXT,
    CHECK (ckp_nguon <> ckp_dich),
    UNIQUE (ckp_nguon, ckp_dich, loai_quan_he),
    FOREIGN KEY (ckp_nguon) REFERENCES goi_tri_thuc_noi_dung(ma_ckp)
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    FOREIGN KEY (ckp_dich) REFERENCES goi_tri_thuc_noi_dung(ma_ckp)
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    FOREIGN KEY (nguoi_xac_nhan) REFERENCES nguoi_dung(ma_nguoi_dung)
        ON UPDATE RESTRICT ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS nguoi_dung_vai_tro (
    ma_nguoi_dung TEXT NOT NULL,
    ma_vai_tro TEXT NOT NULL,
    nguoi_gan TEXT,
    ngay_gan TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ngay_het_han TEXT,
    trang_thai TEXT NOT NULL DEFAULT 'Đang hiệu lực'
        CHECK (trang_thai IN ('Đang hiệu lực','Tạm ngưng','Hết hiệu lực')),
    ghi_chu TEXT,
    PRIMARY KEY (ma_nguoi_dung, ma_vai_tro),
    CHECK (ngay_het_han IS NULL OR datetime(ngay_het_han) > datetime(ngay_gan)),
    FOREIGN KEY (ma_nguoi_dung) REFERENCES nguoi_dung(ma_nguoi_dung)
        ON UPDATE RESTRICT ON DELETE CASCADE,
    FOREIGN KEY (ma_vai_tro) REFERENCES vai_tro(ma_vai_tro)
        ON UPDATE RESTRICT ON DELETE CASCADE,
    FOREIGN KEY (nguoi_gan) REFERENCES nguoi_dung(ma_nguoi_dung)
        ON UPDATE RESTRICT ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS phan_hoi_nguoi_dung (
    ma_phan_hoi TEXT PRIMARY KEY,
    ma_nguoi_dung TEXT NOT NULL,
    loai_doi_tuong TEXT NOT NULL,
    ma_doi_tuong TEXT NOT NULL,
    loai_phan_hoi TEXT NOT NULL,
    noi_dung_phan_hoi TEXT,
    muc_do_huu_ich INTEGER CHECK (muc_do_huu_ich BETWEEN 1 AND 5),
    trang_thai_xu_ly TEXT NOT NULL DEFAULT 'Chưa xử lý'
        CHECK (trang_thai_xu_ly IN ('Chưa xử lý','Đang xử lý','Đã xử lý','Không áp dụng')),
    nguoi_xu_ly TEXT,
    ket_qua_xu_ly TEXT,
    ngay_gui TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ngay_xu_ly TEXT,
    ghi_chu TEXT,
    CHECK (
        trang_thai_xu_ly <> 'Đã xử lý'
        OR (nguoi_xu_ly IS NOT NULL AND ngay_xu_ly IS NOT NULL AND ket_qua_xu_ly IS NOT NULL)
    ),
    FOREIGN KEY (ma_nguoi_dung) REFERENCES nguoi_dung(ma_nguoi_dung)
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    FOREIGN KEY (nguoi_xu_ly) REFERENCES nguoi_dung(ma_nguoi_dung)
        ON UPDATE RESTRICT ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS lich_su_thay_doi (
    ma_lich_su TEXT PRIMARY KEY,
    loai_doi_tuong TEXT NOT NULL,
    ma_doi_tuong TEXT NOT NULL,
    hanh_dong TEXT NOT NULL,
    ten_truong_thay_doi TEXT,
    gia_tri_cu TEXT,
    gia_tri_moi TEXT,
    nguoi_thuc_hien TEXT NOT NULL,
    thoi_diem_thay_doi TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ly_do_thay_doi TEXT,
    nguon_thay_doi TEXT NOT NULL DEFAULT 'Người dùng'
        CHECK (nguon_thay_doi IN ('Người dùng','Quy tắc hệ thống','AI gợi ý','Tiến trình nhập dữ liệu','Khác')),
    dia_chi_ip TEXT,
    ma_phien_lam_viec TEXT,
    ghi_chu TEXT,
    FOREIGN KEY (nguoi_thuc_hien) REFERENCES nguoi_dung(ma_nguoi_dung)
        ON UPDATE RESTRICT ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS lich_su_truy_van_ai (
    ma_truy_van TEXT PRIMARY KEY,
    ma_nguoi_dung TEXT NOT NULL,
    ma_phien_hoi_thoai TEXT NOT NULL,
    cau_hoi TEXT NOT NULL,
    loai_yeu_cau TEXT NOT NULL,
    pham_vi_tro_choi TEXT,
    thoi_diem_hoi TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    cau_tra_loi TEXT,
    danh_sach_ckp_truy_xuat TEXT,
    danh_sach_bang_chung TEXT,
    co_nguon_tham_chieu INTEGER NOT NULL DEFAULT 0 CHECK (co_nguon_tham_chieu IN (0,1)),
    trang_thai_xu_ly TEXT NOT NULL DEFAULT 'Đang xử lý'
        CHECK (trang_thai_xu_ly IN ('Đang xử lý','Hoàn thành','Không tìm thấy tri thức','Có lỗi','Bị từ chối')),
    thoi_gian_phan_hoi_ms INTEGER CHECK (thoi_gian_phan_hoi_ms IS NULL OR thoi_gian_phan_hoi_ms >= 0),
    danh_gia_huu_ich INTEGER CHECK (danh_gia_huu_ich BETWEEN 1 AND 5),
    phan_hoi_nguoi_dung TEXT,
    thoi_diem_hoan_tat TEXT,
    ghi_chu_he_thong TEXT,
    CHECK (co_nguon_tham_chieu = 0 OR danh_sach_bang_chung IS NOT NULL),
    FOREIGN KEY (ma_nguoi_dung) REFERENCES nguoi_dung(ma_nguoi_dung)
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    FOREIGN KEY (pham_vi_tro_choi) REFERENCES tro_choi(ma_tro_choi)
        ON UPDATE RESTRICT ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS ix_muc_ke_hoach_game_date
ON muc_ke_hoach_noi_dung(ma_tro_choi, ngay_ke_hoach);

CREATE INDEX IF NOT EXISTS ix_tai_nguyen_game
ON tai_nguyen_truyen_thong(ma_tro_choi);

CREATE INDEX IF NOT EXISTS ix_hstt_game_date
ON ho_so_tri_thuc_noi_dung(ma_tro_choi, ngay_ke_hoach);

CREATE INDEX IF NOT EXISTS ix_hstt_category
ON ho_so_tri_thuc_noi_dung(ma_danh_muc);

CREATE INDEX IF NOT EXISTS ix_hstt_status
ON ho_so_tri_thuc_noi_dung(trang_thai_ho_so, trang_thai_xac_thuc, trang_thai_ckp);

COMMIT;
