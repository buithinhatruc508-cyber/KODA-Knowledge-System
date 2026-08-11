PRAGMA foreign_keys = ON;

BEGIN TRANSACTION;

INSERT OR IGNORE INTO tro_choi
(ma_tro_choi, ten_tro_choi, ten_ngan, trang_thai)
VALUES
('MG17', 'Hào Khí Chiến Hồn', 'Hào Khí Chiến Hồn', 'Đang hoạt động'),
('MG19', 'Hào Khí Du Hiệp', 'Hào Khí Du Hiệp', 'Đang hoạt động');

INSERT OR IGNORE INTO vai_tro
(ma_vai_tro, ten_vai_tro, mo_ta, muc_do_quyen)
VALUES
('ADMIN', 'Quản trị viên', 'Quản trị toàn bộ hệ thống', 4),
('COMMUNITY', 'Nhân viên Community', 'Quản lý kế hoạch, HSTT và xác thực nội dung', 2),
('DESIGNER', 'Nhân viên thiết kế', 'Quản lý và xác nhận tài nguyên truyền thông', 2),
('MARKETING_MANAGER', 'Quản lý Marketing', 'Phê duyệt tri thức, báo cáo và phân tích', 3);

INSERT OR IGNORE INTO danh_muc_noi_dung
(ma_danh_muc, ten_danh_muc, thu_tu_hien_thi)
VALUES
('DM001', 'Nội dung truyền thông', 1),
('DM002', 'Thông báo', 2),
('DM003', 'Sự kiện', 3),
('DM004', 'Hướng dẫn', 4),
('DM005', 'Cập nhật game', 5),
('DM006', 'Giới thiệu tính năng', 6),
('DM007', 'Giới thiệu nhân vật', 7),
('DM008', 'Nội dung cộng đồng', 8),
('DM009', 'Nội dung video', 9),
('DM010', 'Mini game', 10),
('DM011', 'Phát trực tiếp', 11),
('DM012', 'Ưu đãi và nạp', 12),
('DM013', 'Định hướng truyền thông', 13),
('DM014', 'Hoạt động hỗ trợ', 14),
('DM015', 'Chỉ số/KPI', 15),
('DM016', 'Khác', 16);

INSERT OR IGNORE INTO the_tri_thuc
(ma_the, ten_the, ten_khong_dau, nhom_the, tu_dong_nghia)
VALUES
('THE001', 'Máy chủ', 'may chu', 'Chủ đề', 'server; server mới; SV mới'),
('THE002', 'Mã quà tặng', 'ma qua tang', 'Chủ đề', 'giftcode; code; mã quà'),
('THE003', 'Bảng xếp hạng', 'bang xep hang', 'Chủ đề', 'BXH; ranking; đua top'),
('THE004', 'Phát trực tiếp', 'phat truc tiep', 'Định dạng nội dung', 'livestream; live'),
('THE005', 'Cập nhật game', 'cap nhat game', 'Chủ đề', 'update; phiên bản mới; big update'),
('THE006', 'Mini game', 'mini game', 'Định dạng nội dung', 'minigame; mini-game'),
('THE007', 'Cộng đồng', 'cong dong', 'Hoạt động cộng đồng', 'group; fanpage; UGC'),
('THE008', 'Tải game', 'tai game', 'Hành động người dùng', 'download; mở tải'),
('THE009', 'Đăng ký trước', 'dang ky truoc', 'Hành động người dùng', 'đăng ký sớm; ĐKS'),
('THE010', 'Nạp game', 'nap game', 'Hành động người dùng', 'nạp; ưu đãi nạp'),
('THE011', 'Sự kiện', 'su kien', 'Sự kiện', 'event; event ingame; event web'),
('THE012', 'Hướng dẫn', 'huong dan', 'Chủ đề', 'guide; cách chơi'),
('THE013', 'Nhân vật/Tướng', 'nhan vat tuong', 'Nhân vật', 'tướng; hero; nhân vật'),
('THE014', 'Tính năng game', 'tinh nang game', 'Tính năng', 'gameplay; hệ; môn phái'),
('THE015', 'Video/Clip', 'video clip', 'Định dạng nội dung', 'video; clip; teaser; trailer'),
('THE016', 'Quà tặng', 'qua tang', 'Chủ đề', 'quà; phần thưởng; phúc lợi'),
('THE017', 'Bảo trì', 'bao tri', 'Chủ đề', 'maintenance'),
('THE018', 'Ra mắt game', 'ra mat game', 'Chủ đề', 'launching; open beta; khai mở');

COMMIT;
