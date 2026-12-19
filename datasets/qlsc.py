"""Dataset: Quản lý sửa chữa ô tô (Bộ đề luyện chuẩn UIT - Đề 201 & 202)."""

DB_NAME = "UIT_PRACTICE_QLSC"
TITLE = "Quản lý sửa chữa ô tô (QLSC)"

TABLES_DELETE_ORDER = [
    "CHITIETHDSC",
    "HOADONSC",
    "PHUTUNG",
    "PHIEUSUACHUA",
    "KYTHUATVIEN",
    "KHACHHANG",
]

SCHEMA_META = [
    {
        "table": "KHACHHANG",
        "description": "Lưu trữ thông tin Khách hàng",
        "columns": [
            {"name": "MaKH", "type": "char(5)", "pk": True, "fk": None, "desc": "Mã khách hàng"},
            {"name": "HoTenKH", "type": "nvarchar(50)", "pk": False, "fk": None, "desc": "Họ tên khách hàng"},
            {"name": "CCCD", "type": "nvarchar(12)", "pk": False, "fk": None, "desc": "Số căn cước công dân"},
            {"name": "SoDT", "type": "varchar(15)", "pk": False, "fk": None, "desc": "Số điện thoại liên lạc"},
            {"name": "DiaChi", "type": "nvarchar(100)", "pk": False, "fk": None, "desc": "Địa chỉ cư trú"},
            {"name": "SoTheVIP", "type": "nvarchar(15)", "pk": False, "fk": None, "desc": "Số thẻ thành viên VIP (NULL nếu không có)"},
            {"name": "TiLeGiamGia", "type": "float", "pk": False, "fk": None, "desc": "Tỉ lệ giảm giá dành cho khách hàng"},
        ],
    },
    {
        "table": "KYTHUATVIEN",
        "description": "Lưu trữ thông tin Kỹ thuật viên",
        "columns": [
            {"name": "MaKTV", "type": "char(5)", "pk": True, "fk": None, "desc": "Mã kỹ thuật viên"},
            {"name": "HoTenKTV", "type": "nvarchar(50)", "pk": False, "fk": None, "desc": "Họ tên kỹ thuật viên"},
            {"name": "NgayBDLV", "type": "smalldatetime", "pk": False, "fk": None, "desc": "Ngày bắt đầu làm việc"},
            {"name": "ChuyenMon", "type": "nvarchar(50)", "pk": False, "fk": None, "desc": "Chuyên môn (Động cơ, Điện - Điện tử, Đồng sơn, Gầm máy)"},
        ],
    },
    {
        "table": "PHIEUSUACHUA",
        "description": "Lưu trữ thông tin Phiếu tiếp nhận sửa chữa",
        "columns": [
            {"name": "MaPSC", "type": "char(5)", "pk": True, "fk": None, "desc": "Mã phiếu sửa chữa"},
            {"name": "MaKH", "type": "char(5)", "pk": False, "fk": "KHACHHANG(MaKH)", "desc": "Mã khách hàng"},
            {"name": "MaKTV", "type": "char(5)", "pk": False, "fk": "KYTHUATVIEN(MaKTV)", "desc": "Mã kỹ thuật viên phụ trách chính"},
            {"name": "BienSoXe", "type": "varchar(15)", "pk": False, "fk": None, "desc": "Biển số xe"},
            {"name": "NgayTiepNhan", "type": "smalldatetime", "pk": False, "fk": None, "desc": "Ngày tiếp nhận xe"},
            {"name": "MoTaLoi", "type": "nvarchar(255)", "pk": False, "fk": None, "desc": "Mô tả hư hỏng của xe"},
            {"name": "ThoiGianBaoHanh", "type": "int", "pk": False, "fk": None, "desc": "Thời gian bảo hành (tháng)"},
        ],
    },
    {
        "table": "PHUTUNG",
        "description": "Lưu trữ thông tin Phụ tùng thay thế",
        "columns": [
            {"name": "MaPT", "type": "char(5)", "pk": True, "fk": None, "desc": "Mã phụ tùng"},
            {"name": "TenPT", "type": "nvarchar(50)", "pk": False, "fk": None, "desc": "Tên phụ tùng"},
            {"name": "LoaiPT", "type": "nvarchar(50)", "pk": False, "fk": None, "desc": "Loại phụ tùng (Dầu nhớt, Phanh, Lọc gió, Lốp xe,...)"},
            {"name": "DVT", "type": "nvarchar(20)", "pk": False, "fk": None, "desc": "Đơn vị tính (Cái, Bộ, Chai, Hộp)"},
            {"name": "DonGia", "type": "money", "pk": False, "fk": None, "desc": "Đơn giá phụ tùng (VNĐ)"},
        ],
    },
    {
        "table": "HOADONSC",
        "description": "Lưu trữ thông tin Hóa đơn sửa chữa",
        "columns": [
            {"name": "MaHDSC", "type": "char(5)", "pk": True, "fk": None, "desc": "Mã hóa đơn sửa chữa"},
            {"name": "MaPSC", "type": "char(5)", "pk": False, "fk": "PHIEUSUACHUA(MaPSC)", "desc": "Mã phiếu sửa chữa"},
            {"name": "TriGiaHD", "type": "money", "pk": False, "fk": None, "desc": "Trị giá hóa đơn (trước giảm giá)"},
            {"name": "TiLeGiamGia", "type": "float", "pk": False, "fk": None, "desc": "Tỉ lệ giảm giá áp dụng"},
            {"name": "NgayLapHD", "type": "smalldatetime", "pk": False, "fk": None, "desc": "Ngày lập hóa đơn"},
            {"name": "TongTienTT", "type": "money", "pk": False, "fk": None, "desc": "Tổng tiền khách thanh toán (sau giảm giá)"},
            {"name": "TinhTrangHD", "type": "nvarchar(30)", "pk": False, "fk": None, "desc": "Tình trạng hóa đơn (Chưa thanh toán, Đã thanh toán)"},
        ],
    },
    {
        "table": "CHITIETHDSC",
        "description": "Lưu trữ thông tin Chi tiết hóa đơn sửa chữa",
        "columns": [
            {"name": "MaHDSC", "type": "char(5)", "pk": True, "fk": "HOADONSC(MaHDSC)", "desc": "Mã hóa đơn sửa chữa"},
            {"name": "MaPT", "type": "char(5)", "pk": True, "fk": "PHUTUNG(MaPT)", "desc": "Mã phụ tùng đã thay thế"},
            {"name": "SoLuong", "type": "int", "pk": False, "fk": None, "desc": "Số lượng phụ tùng sử dụng"},
            {"name": "ThanhTien", "type": "money", "pk": False, "fk": None, "desc": "Thành tiền phụ tùng (VNĐ)"},
        ],
    },
]

DDL_SQL = """
CREATE TABLE KHACHHANG (
    MaKH char(5) NOT NULL PRIMARY KEY,
    HoTenKH nvarchar(50) NULL,
    CCCD nvarchar(12) NULL,
    SoDT varchar(15) NULL,
    DiaChi nvarchar(100) NULL,
    SoTheVIP nvarchar(15) NULL,
    TiLeGiamGia float NULL
);

CREATE TABLE KYTHUATVIEN (
    MaKTV char(5) NOT NULL PRIMARY KEY,
    HoTenKTV nvarchar(50) NULL,
    NgayBDLV smalldatetime NULL,
    ChuyenMon nvarchar(50) NULL
);

CREATE TABLE PHIEUSUACHUA (
    MaPSC char(5) NOT NULL PRIMARY KEY,
    MaKH char(5) NULL,
    MaKTV char(5) NULL,
    BienSoXe varchar(15) NULL,
    NgayTiepNhan smalldatetime NULL,
    MoTaLoi nvarchar(255) NULL,
    ThoiGianBaoHanh int NULL,
    CONSTRAINT FK_PSC_KH FOREIGN KEY (MaKH) REFERENCES KHACHHANG(MaKH),
    CONSTRAINT FK_PSC_KTV FOREIGN KEY (MaKTV) REFERENCES KYTHUATVIEN(MaKTV)
);

CREATE TABLE PHUTUNG (
    MaPT char(5) NOT NULL PRIMARY KEY,
    TenPT nvarchar(50) NULL,
    LoaiPT nvarchar(50) NULL,
    DVT nvarchar(20) NULL,
    DonGia money NULL
);

CREATE TABLE HOADONSC (
    MaHDSC char(5) NOT NULL PRIMARY KEY,
    MaPSC char(5) NULL,
    TriGiaHD money NULL,
    TiLeGiamGia float NULL,
    NgayLapHD smalldatetime NULL,
    TongTienTT money NULL,
    TinhTrangHD nvarchar(30) NULL,
    CONSTRAINT FK_HDSC_PSC FOREIGN KEY (MaPSC) REFERENCES PHIEUSUACHUA(MaPSC)
);

CREATE TABLE CHITIETHDSC (
    MaHDSC char(5) NOT NULL,
    MaPT char(5) NOT NULL,
    SoLuong int NULL,
    ThanhTien money NULL,
    CONSTRAINT PK_CHITIETHDSC PRIMARY KEY (MaHDSC, MaPT),
    CONSTRAINT FK_CTHDSC_HDSC FOREIGN KEY (MaHDSC) REFERENCES HOADONSC(MaHDSC),
    CONSTRAINT FK_CTHDSC_PT FOREIGN KEY (MaPT) REFERENCES PHUTUNG(MaPT)
);
"""

SEED_SQL = """
INSERT INTO KHACHHANG (MaKH, HoTenKH, CCCD, SoDT, DiaChi, SoTheVIP, TiLeGiamGia) VALUES
('KH001', N'Nguyễn Tấn Phát',  N'079091001111', '0902000001', N'Tp.HCM',     N'VIP001', 0.2),
('KH002', N'Trần Bảo Ngọc',    N'079093002222', '0902000002', N'Tp.HCM',     N'VIP002', 0.1),
('KH003', N'Lê Hoàng Nam',     N'079090003333', '0902000003', N'Đồng Nai',   N'VIP003', 0.25),
('KH004', N'Phạm Minh Tuấn',   N'079094004444', '0902000004', N'Bình Dương', NULL,      0.0),
('KH005', N'Hoàng Thùy Linh',  N'079097005555', '0902000005', N'Tp.HCM',     NULL,      0.0),
('KH006', N'Vũ Đức Thịnh',     N'079089006666', '0902000006', N'Long An',    N'VIP004', 0.15),
('KH007', N'Đỗ Thanh Tâm',     N'079095007777', '0902000007', N'Cần Thơ',    NULL,      0.0);

INSERT INTO KYTHUATVIEN (MaKTV, HoTenKTV, NgayBDLV, ChuyenMon) VALUES
('KTV01', N'Trần Quang Khải',  '2016-04-01', N'Động cơ'),
('KTV02', N'Nguyễn Văn Lộc',   '2018-07-10', N'Điện - Điện tử'),
('KTV03', N'Lê Hữu Nghĩa',     '2019-11-20', N'Động cơ'),
('KTV04', N'Phạm Công Sơn',    '2021-03-05', N'Đồng sơn'),
('KTV05', N'Võ Minh Trí',      '2022-05-15', N'Gầm máy');

INSERT INTO PHIEUSUACHUA (MaPSC, MaKH, MaKTV, BienSoXe, NgayTiepNhan, MoTaLoi, ThoiGianBaoHanh) VALUES
('PSC01', 'KH001', 'KTV01', '51A-111.11', '2024-03-15', N'Rò rỉ dầu động cơ',        12),
('PSC02', 'KH001', 'KTV02', '51A-111.11', '2024-07-20', N'Lỗi hệ thống đề',          6),
('PSC03', 'KH001', 'KTV01', '51A-111.11', '2024-12-15', N'Bảo dưỡng phanh & lọc gió', 12),
('PSC04', 'KH002', 'KTV02', '51G-222.22', '2023-10-10', N'Hỏng cảm biến ABS',        6),
('PSC05', 'KH002', 'KTV01', '51G-222.22', '2024-05-18', N'Thay nhớt và lọc gió',     6),
('PSC06', 'KH002', 'KTV01', '51G-222.22', '2024-12-15', N'Mòn má phanh trước',       12),
('PSC07', 'KH003', 'KTV03', '60A-333.33', '2024-04-22', N'Động cơ rung lắc',         24),
('PSC08', 'KH003', 'KTV02', '60A-333.33', '2024-10-10', N'Lỗi đèn pha LED',          12),
('PSC09', 'KH004', 'KTV04', '61A-444.44', '2024-06-12', N'Trầy xước cản trước',      6),
('PSC10', 'KH004', 'KTV03', '61A-444.44', '2024-09-18', N'Thay đĩa phanh sau',       12),
('PSC11', 'KH005', 'KTV03', '51H-555.55', '2024-08-25', N'Bảo dưỡng định kỳ 2 vạn',  6),
('PSC12', 'KH006', 'KTV01', '62A-666.66', '2024-11-05', N'Phanh kêu bất thường',     12),
('PSC13', 'KH007', 'KTV04', '65A-777.77', '2024-08-30', N'Móp cửa sau',              6),
('PSC14', 'KH007', 'KTV04', '65A-777.77', '2024-12-15', N'Sơn lại toàn bộ thân xe',  24);

INSERT INTO PHUTUNG (MaPT, TenPT, LoaiPT, DVT, DonGia) VALUES
('PT001', N'Nhớt Castrol 5W-30', N'Dầu nhớt', N'Chai',  250000),
('PT002', N'Nhớt Shell Helix',   N'Dầu nhớt', N'Chai',  300000),
('PT003', N'Má phanh trước',     N'Phanh',    N'Bộ',   800000),
('PT004', N'Đĩa phanh sau',      N'Phanh',    N'Cái', 1200000),
('PT005', N'Lọc gió động cơ',    N'Lọc gió',  N'Cái',  350000),
('PT006', N'Bộ lọc điều hòa',    N'Lọc gió',  N'Hộp',  450000);

INSERT INTO HOADONSC (MaHDSC, MaPSC, TriGiaHD, TiLeGiamGia, NgayLapHD, TongTienTT, TinhTrangHD) VALUES
-- KH001 (3 sửa chữa - MAX): 2,000,000 + 2,800,000 + 2,160,000 = 6,960,000 > 5,000,000
('HD001', 'PSC01', 2500000, 0.2,  '2024-03-16', 2000000, N'Đã thanh toán'),
('HD002', 'PSC02', 3500000, 0.2,  '2024-07-21', 2800000, N'Đã thanh toán'),
('HD003', 'PSC03', 2700000, 0.2,  '2024-12-15', 2160000, N'Đã thanh toán'),
-- KH002 (3 sửa chữa - MAX): 2,250,000 + 1,035,000 = 3,285,000 <= 5,000,000
('HD004', 'PSC05', 2500000, 0.1,  '2024-05-19', 2250000, N'Đã thanh toán'),
('HD005', 'PSC06', 1150000, 0.1,  '2024-12-15', 1035000, N'Đã thanh toán'),
-- KH003 (2 sửa chữa): 5,700,000 > 5,000,000
('HD006', 'PSC07', 7600000, 0.25, '2024-04-23', 5700000, N'Đã thanh toán'),
-- KH004 (2 sửa chữa, non-VIP): TongTienTT = 2,000,000 (exact boundary >= 2M)
('HD007', 'PSC10', 2000000, 0.0,  '2024-09-19', 2000000, N'Đã thanh toán'),
-- KH007 (2 sửa chữa, non-VIP): CHƯA thanh toán ngày 15/12/2024
('HD008', 'PSC14', 3200000, 0.0,  '2024-12-15', 3200000, N'Chưa thanh toán'),
-- KH005 (1 sửa chữa - MIN, non-VIP): 1,100,000 < 1,500,000
('HD009', 'PSC11', 1100000, 0.0,  '2024-08-26', 1100000, N'Đã thanh toán'),
-- KH006 (1 sửa chữa - MIN, VIP): 2,040,000 >= 1,500,000
('HD010', 'PSC12', 2400000, 0.15, '2024-11-06', 2040000, N'Đã thanh toán');

INSERT INTO CHITIETHDSC (MaHDSC, MaPT, SoLuong, ThanhTien) VALUES
-- HD001: dùng ĐỦ cả 2 Dầu nhớt (PT001, PT002) + PT003
('HD001', 'PT001', 2,  500000),
('HD001', 'PT002', 4, 1200000),
('HD001', 'PT003', 1,  800000),
-- HD002: PT004 (1.2M) + PT005 (700k) + PT003 (1.6M) = 3,500,000
('HD002', 'PT004', 1, 1200000),
('HD002', 'PT005', 2,  700000),
('HD002', 'PT003', 2, 1600000),
-- HD003 (ngày 15/12/2024, đã TT): PT003, PT004, PT005
('HD003', 'PT003', 1,  800000),
('HD003', 'PT004', 1, 1200000),
('HD003', 'PT005', 2,  700000),
-- HD004 (decoy 201 3.3: chỉ 1/2 Dầu nhớt + 1 Phanh):
('HD004', 'PT001', 2,  500000),
('HD004', 'PT003', 1,  800000),
('HD004', 'PT004', 1, 1200000),
-- HD005 (ngày 15/12/2024, đã TT): PT003, PT005 (không có PT004)
('HD005', 'PT003', 1,  800000),
('HD005', 'PT005', 1,  350000),
-- HD006:
('HD006', 'PT004', 5, 6000000),
('HD006', 'PT003', 2, 1600000),
-- HD007:
('HD007', 'PT003', 1,  800000),
('HD007', 'PT004', 1, 1200000),
-- HD008 (ngày 15/12/2024, CHƯA TT):
('HD008', 'PT003', 4, 3200000),
-- HD009:
('HD009', 'PT001', 2,  500000),
('HD009', 'PT002', 2,  600000),
-- HD010:
('HD010', 'PT004', 2, 2400000);
"""
