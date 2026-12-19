"""Dataset: Quản lý thư viện (Bộ đề nâng cao Trigger & Chặn điểm — Đề 401 & 402)."""

DB_NAME = "UIT_PRACTICE_QLTV"
TITLE = "Quản lý thư viện (QLTV)"

TABLES_DELETE_ORDER = [
    "CHITIETPM",
    "PHIEUMUON",
    "DAUSACH",
    "NHANVIENTV",
    "TACGIA",
    "DOCGIA",
]

SCHEMA_META = [
    {
        "table": "DOCGIA",
        "description": "Lưu trữ thông tin Độc giả thư viện",
        "columns": [
            {"name": "MaDG", "type": "char(5)", "pk": True, "fk": None, "desc": "Mã độc giả"},
            {"name": "HoTenDG", "type": "nvarchar(50)", "pk": False, "fk": None, "desc": "Họ tên độc giả"},
            {"name": "LoaiDG", "type": "nvarchar(20)", "pk": False, "fk": None, "desc": "Loại độc giả (Sinh viên, Giảng viên)"},
            {"name": "NgayLapThe", "type": "smalldatetime", "pk": False, "fk": None, "desc": "Ngày lập thẻ thư viện"},
            {"name": "Email", "type": "varchar(60)", "pk": False, "fk": None, "desc": "Địa chỉ email liên hệ"},
            {"name": "TrangThaiThe", "type": "nvarchar(20)", "pk": False, "fk": None, "desc": "Trạng thái thẻ (Hoạt động, Bị khóa)"},
        ],
    },
    {
        "table": "TACGIA",
        "description": "Lưu trữ thông tin Tác giả",
        "columns": [
            {"name": "MaTG", "type": "char(5)", "pk": True, "fk": None, "desc": "Mã tác giả"},
            {"name": "HoTenTG", "type": "nvarchar(50)", "pk": False, "fk": None, "desc": "Họ tên tác giả"},
            {"name": "QuocTich", "type": "nvarchar(30)", "pk": False, "fk": None, "desc": "Quốc tịch tác giả"},
        ],
    },
    {
        "table": "DAUSACH",
        "description": "Lưu trữ thông tin Đầu sách trong thư viện",
        "columns": [
            {"name": "MaSach", "type": "char(5)", "pk": True, "fk": None, "desc": "Mã đầu sách"},
            {"name": "TenSach", "type": "nvarchar(80)", "pk": False, "fk": None, "desc": "Tên đầu sách"},
            {"name": "TheLoai", "type": "nvarchar(40)", "pk": False, "fk": None, "desc": "Thể loại (Công nghệ thông tin, Văn học, Kỹ năng)"},
            {"name": "MaTG", "type": "char(5)", "pk": False, "fk": "TACGIA(MaTG)", "desc": "Mã tác giả"},
            {"name": "NamXB", "type": "int", "pk": False, "fk": None, "desc": "Năm xuất bản"},
            {"name": "SoLuongTon", "type": "int", "pk": False, "fk": None, "desc": "Số lượng bản sách còn trong kho"},
            {"name": "DonGia", "type": "money", "pk": False, "fk": None, "desc": "Đơn giá sách (VNĐ)"},
        ],
    },
    {
        "table": "NHANVIENTV",
        "description": "Lưu trữ thông tin Nhân viên thư viện",
        "columns": [
            {"name": "MaNV", "type": "char(5)", "pk": True, "fk": None, "desc": "Mã nhân viên"},
            {"name": "HoTenNV", "type": "nvarchar(50)", "pk": False, "fk": None, "desc": "Họ tên nhân viên"},
            {"name": "NgayVaoLam", "type": "smalldatetime", "pk": False, "fk": None, "desc": "Ngày vào làm"},
            {"name": "CaTruc", "type": "nvarchar(15)", "pk": False, "fk": None, "desc": "Ca trực (Sáng, Chiều, Tối)"},
        ],
    },
    {
        "table": "PHIEUMUON",
        "description": "Lưu trữ thông tin Phiếu mượn sách",
        "columns": [
            {"name": "MaPM", "type": "char(5)", "pk": True, "fk": None, "desc": "Mã phiếu mượn"},
            {"name": "MaDG", "type": "char(5)", "pk": False, "fk": "DOCGIA(MaDG)", "desc": "Mã độc giả mượn sách"},
            {"name": "MaNV", "type": "char(5)", "pk": False, "fk": "NHANVIENTV(MaNV)", "desc": "Mã nhân viên lập phiếu"},
            {"name": "NgayMuon", "type": "smalldatetime", "pk": False, "fk": None, "desc": "Ngày mượn sách"},
            {"name": "HanTra", "type": "smalldatetime", "pk": False, "fk": None, "desc": "Hạn phải trả sách"},
            {"name": "TongTienPhat", "type": "money", "pk": False, "fk": None, "desc": "Tổng tiền phạt của phiếu mượn (VNĐ)"},
        ],
    },
    {
        "table": "CHITIETPM",
        "description": "Lưu trữ thông tin Chi tiết phiếu mượn sách",
        "columns": [
            {"name": "MaPM", "type": "char(5)", "pk": True, "fk": "PHIEUMUON(MaPM)", "desc": "Mã phiếu mượn"},
            {"name": "MaSach", "type": "char(5)", "pk": True, "fk": "DAUSACH(MaSach)", "desc": "Mã đầu sách được mượn"},
            {"name": "NgayTra", "type": "smalldatetime", "pk": False, "fk": None, "desc": "Ngày trả thực tế (NULL nếu chưa trả)"},
            {"name": "TienPhat", "type": "money", "pk": False, "fk": None, "desc": "Tiền phạt quá hạn/hư hỏng (VNĐ)"},
            {"name": "TinhTrangTra", "type": "nvarchar(25)", "pk": False, "fk": None, "desc": "Tình trạng (Đang mượn, Đúng hạn, Quá hạn)"},
        ],
    },
]

DDL_SQL = """
CREATE TABLE DOCGIA (
    MaDG char(5) NOT NULL PRIMARY KEY,
    HoTenDG nvarchar(50) NULL,
    LoaiDG nvarchar(20) NULL,
    NgayLapThe smalldatetime NULL,
    Email varchar(60) NULL,
    TrangThaiThe nvarchar(20) NULL
);

CREATE TABLE TACGIA (
    MaTG char(5) NOT NULL PRIMARY KEY,
    HoTenTG nvarchar(50) NULL,
    QuocTich nvarchar(30) NULL
);

CREATE TABLE DAUSACH (
    MaSach char(5) NOT NULL PRIMARY KEY,
    TenSach nvarchar(80) NULL,
    TheLoai nvarchar(40) NULL,
    MaTG char(5) NULL,
    NamXB int NULL,
    SoLuongTon int NULL,
    DonGia money NULL,
    CONSTRAINT FK_DAUSACH_TACGIA FOREIGN KEY (MaTG) REFERENCES TACGIA(MaTG)
);

CREATE TABLE NHANVIENTV (
    MaNV char(5) NOT NULL PRIMARY KEY,
    HoTenNV nvarchar(50) NULL,
    NgayVaoLam smalldatetime NULL,
    CaTruc nvarchar(15) NULL
);

CREATE TABLE PHIEUMUON (
    MaPM char(5) NOT NULL PRIMARY KEY,
    MaDG char(5) NULL,
    MaNV char(5) NULL,
    NgayMuon smalldatetime NULL,
    HanTra smalldatetime NULL,
    TongTienPhat money NULL,
    CONSTRAINT FK_PM_DOCGIA FOREIGN KEY (MaDG) REFERENCES DOCGIA(MaDG),
    CONSTRAINT FK_PM_NHANVIEN FOREIGN KEY (MaNV) REFERENCES NHANVIENTV(MaNV)
);

CREATE TABLE CHITIETPM (
    MaPM char(5) NOT NULL,
    MaSach char(5) NOT NULL,
    NgayTra smalldatetime NULL,
    TienPhat money NULL,
    TinhTrangTra nvarchar(25) NULL,
    CONSTRAINT PK_CHITIETPM PRIMARY KEY (MaPM, MaSach),
    CONSTRAINT FK_CTPM_PM FOREIGN KEY (MaPM) REFERENCES PHIEUMUON(MaPM),
    CONSTRAINT FK_CTPM_SACH FOREIGN KEY (MaSach) REFERENCES DAUSACH(MaSach)
);
"""

SEED_SQL = """
INSERT INTO DOCGIA (MaDG, HoTenDG, LoaiDG, NgayLapThe, Email, TrangThaiThe) VALUES
('DG001', N'Nguyễn Minh Tuấn',  N'Sinh viên',  '2023-09-01', 'tuan@uit.edu.vn', N'Hoạt động'),
('DG002', N'Trần Thảo Vy',      N'Sinh viên',  '2024-01-10', 'vy@uit.edu.vn',   N'Hoạt động'),
('DG003', N'Lê Hoàng Phúc',     N'Giảng viên', '2023-05-15', 'phuc@uit.edu.vn', N'Hoạt động'),
('DG004', N'Phạm Gia Bảo',      N'Sinh viên',  '2024-02-01', 'bao@uit.edu.vn',  N'Hoạt động'),
('DG005', N'Võ Khánh Linh',     N'Sinh viên',  '2024-03-01', 'linh@uit.edu.vn', N'Hoạt động'),
('DG006', N'Đặng Quốc Huy',     N'Sinh viên',  '2023-10-01', 'huy@uit.edu.vn',  N'Bị khóa');

INSERT INTO TACGIA (MaTG, HoTenTG, QuocTich) VALUES
('TG001', N'Nguyễn Nhật Ánh',       N'Việt Nam'),
('TG002', N'Nguyễn Văn Hoàng',      N'Việt Nam'),
('TG003', N'Abraham Silberschatz',  N'Mỹ'),
('TG004', N'Thomas H. Cormen',      N'Mỹ');

INSERT INTO DAUSACH (MaSach, TenSach, TheLoai, MaTG, NamXB, SoLuongTon, DonGia) VALUES
('S0001', N'Mắt biếc',                        N'Văn học',             'TG001', 2019, 5, 85000),
('S0002', N'Cho tôi xin một vé đi tuổi thơ',  N'Văn học',             'TG001', 2018, 4, 75000),
('S0003', N'Hệ cơ sở dữ liệu',                N'Công nghệ thông tin', 'TG003', 2021, 6, 180000),
('S0004', N'Nhập môn giải thuật',             N'Công nghệ thông tin', 'TG004', 2022, 5, 240000),
('S0005', N'Mạng máy tính căn bản',           N'Công nghệ thông tin', 'TG002', 2023, 5, 150000),
('S0006', N'Kỹ năng tư duy phản biện',        N'Kỹ năng',             'TG002', 2020, 1, 95000),
('S0007', N'Lập trình hệ thống nhúng',        N'Kỹ năng',             'TG002', 2024, 3, 160000);

INSERT INTO NHANVIENTV (MaNV, HoTenNV, NgayVaoLam, CaTruc) VALUES
('NV001', N'Ngô Thị Lan',    '2020-04-01', N'Sáng'),
('NV002', N'Bùi Văn Cường',  '2021-08-15', N'Chiều'),
('NV003', N'Trịnh Minh Tâm', '2022-01-10', N'Tối'),
('NV004', N'Hoàng Kim Chi',  '2023-06-01', N'Sáng');

INSERT INTO PHIEUMUON (MaPM, MaDG, MaNV, NgayMuon, HanTra, TongTienPhat) VALUES
('PM001', 'DG001', 'NV001', '2024-02-01', '2024-02-15', 20000),
('PM002', 'DG001', 'NV002', '2024-05-10', '2024-05-24', 0),
('PM003', 'DG002', 'NV001', '2024-03-01', '2024-03-15', 0),
('PM004', 'DG003', 'NV002', '2024-04-01', '2024-04-15', 40000),
('PM005', 'DG003', 'NV003', '2024-06-01', '2024-06-15', 20000),
('PM006', 'DG004', 'NV001', '2024-07-01', '2024-07-15', 10000),
('PM007', 'DG004', 'NV003', '2024-12-01', '2024-12-15', 0),
('PM008', 'DG005', 'NV002', '2024-08-10', '2024-08-24', 0),
('PM009', 'DG005', 'NV001', '2024-11-10', '2024-11-24', 0);

INSERT INTO CHITIETPM (MaPM, MaSach, NgayTra, TienPhat, TinhTrangTra) VALUES
('PM001', 'S0001', '2024-02-20', 20000, N'Quá hạn'),
('PM001', 'S0002', '2024-02-14', 0,     N'Đúng hạn'),
('PM002', 'S0003', '2024-05-20', 0,     N'Đúng hạn'),
('PM003', 'S0003', '2024-03-12', 0,     N'Đúng hạn'),
('PM003', 'S0004', '2024-03-14', 0,     N'Đúng hạn'),
('PM004', 'S0001', '2024-04-10', 0,     N'Đúng hạn'),
('PM004', 'S0002', '2024-04-22', 40000, N'Quá hạn'),
('PM005', 'S0003', '2024-06-20', 20000, N'Quá hạn'),
('PM005', 'S0005', '2024-06-14', 0,     N'Đúng hạn'),
('PM006', 'S0001', '2024-07-10', 0,     N'Đúng hạn'),
('PM006', 'S0006', '2024-07-18', 10000, N'Quá hạn'),
('PM007', 'S0003', NULL,         0,     N'Đang mượn'),
('PM007', 'S0004', NULL,         0,     N'Đang mượn'),
('PM008', 'S0004', '2024-08-20', 0,     N'Đúng hạn'),
('PM009', 'S0004', '2024-11-22', 0,     N'Đúng hạn');
"""
