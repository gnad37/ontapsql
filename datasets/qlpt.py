"""Dataset: Quản lý cho thuê phòng trọ (UIT Đề 101 & 102)."""

DB_NAME = "UIT_PRACTICE_QLPT"
TITLE = "Quản lý cho thuê phòng trọ (QLPT)"

TABLES_DELETE_ORDER = [
    "CHITIETTTDV",
    "PHIEUTINHTIEN",
    "DICHVU",
    "HOPDONG",
    "CUDAN",
    "PHONGTRO",
]

SCHEMA_META = [
    {
        "table": "PHONGTRO",
        "description": "Lưu trữ thông tin Phòng trọ",
        "columns": [
            {"name": "MaPT", "type": "char(5)", "pk": True, "fk": None, "desc": "Mã phòng trọ"},
            {"name": "TenPT", "type": "nvarchar(50)", "pk": False, "fk": None, "desc": "Tên phòng trọ"},
            {"name": "DienTich", "type": "float", "pk": False, "fk": None, "desc": "Diện tích phòng trọ (m²)"},
            {"name": "GiaPT", "type": "money", "pk": False, "fk": None, "desc": "Giá thuê phòng trọ (VNĐ)"},
            {"name": "TinhTrangPT", "type": "nvarchar(20)", "pk": False, "fk": None, "desc": "Tình trạng phòng trọ (Trống, Đã cho thuê)"},
        ],
    },
    {
        "table": "CUDAN",
        "description": "Lưu trữ thông tin Cư dân",
        "columns": [
            {"name": "MaCD", "type": "char(5)", "pk": True, "fk": None, "desc": "Mã cư dân"},
            {"name": "HoTen", "type": "nvarchar(50)", "pk": False, "fk": None, "desc": "Họ tên cư dân"},
            {"name": "CCCD", "type": "nvarchar(12)", "pk": False, "fk": None, "desc": "Số căn cước công dân"},
            {"name": "DiaChi", "type": "nvarchar(100)", "pk": False, "fk": None, "desc": "Địa chỉ thường trú của cư dân"},
            {"name": "SoDT", "type": "varchar(15)", "pk": False, "fk": None, "desc": "Số điện thoại liên lạc"},
            {"name": "NgayThue", "type": "smalldatetime", "pk": False, "fk": None, "desc": "Ngày bắt đầu thuê phòng"},
            {"name": "TrangThaiCD", "type": "nvarchar(15)", "pk": False, "fk": None, "desc": "Trạng thái cư dân (Đang ở, Đã rời đi)"},
        ],
    },
    {
        "table": "HOPDONG",
        "description": "Lưu trữ thông tin Hợp đồng thuê phòng trọ",
        "columns": [
            {"name": "MaHD", "type": "char(5)", "pk": True, "fk": None, "desc": "Mã hợp đồng"},
            {"name": "MaCD", "type": "char(5)", "pk": False, "fk": "CUDAN(MaCD)", "desc": "Mã cư dân đại diện ký hợp đồng"},
            {"name": "MaPT", "type": "char(5)", "pk": False, "fk": "PHONGTRO(MaPT)", "desc": "Mã phòng trọ"},
            {"name": "NgayKy", "type": "smalldatetime", "pk": False, "fk": None, "desc": "Ngày ký hợp đồng"},
            {"name": "NgayHetHan", "type": "smalldatetime", "pk": False, "fk": None, "desc": "Ngày hết hạn hợp đồng"},
            {"name": "TrangThaiHD", "type": "nvarchar(20)", "pk": False, "fk": None, "desc": "Trạng thái hợp đồng (Đang thuê, Đã hết hạn, Đã hủy)"},
        ],
    },
    {
        "table": "DICHVU",
        "description": "Lưu trữ thông tin Dịch vụ",
        "columns": [
            {"name": "MaDV", "type": "char(5)", "pk": True, "fk": None, "desc": "Mã dịch vụ"},
            {"name": "TenDV", "type": "nvarchar(50)", "pk": False, "fk": None, "desc": "Tên dịch vụ (Điện, Nước, Internet,...)"},
            {"name": "DonGia", "type": "money", "pk": False, "fk": None, "desc": "Đơn giá dịch vụ (VNĐ)"},
        ],
    },
    {
        "table": "PHIEUTINHTIEN",
        "description": "Lưu trữ thông tin Phiếu tính tiền thuê phòng và các dịch vụ đã sử dụng",
        "columns": [
            {"name": "MaPTT", "type": "char(5)", "pk": True, "fk": None, "desc": "Mã phiếu tính tiền"},
            {"name": "MaHD", "type": "char(5)", "pk": False, "fk": "HOPDONG(MaHD)", "desc": "Mã hợp đồng"},
            {"name": "SoTienDichVu", "type": "money", "pk": False, "fk": None, "desc": "Số tiền của các dịch vụ đã sử dụng (VNĐ)"},
            {"name": "SoTienThuePT", "type": "money", "pk": False, "fk": None, "desc": "Số tiền thuê phòng (VNĐ)"},
            {"name": "TongTienTT", "type": "money", "pk": False, "fk": None, "desc": "Tổng tiền thanh toán = Số tiền DV + Số tiền thuê phòng"},
            {"name": "NgayTinhTien", "type": "smalldatetime", "pk": False, "fk": None, "desc": "Ngày tính tiền"},
            {"name": "TinhTrangTT", "type": "nvarchar(20)", "pk": False, "fk": None, "desc": "Tình trạng thanh toán (Chưa thanh toán, Đã thanh toán)"},
            {"name": "PhuongThucTT", "type": "nvarchar(20)", "pk": False, "fk": None, "desc": "Phương thức thanh toán (Chuyển khoản, Tiền mặt)"},
        ],
    },
    {
        "table": "CHITIETTTDV",
        "description": "Lưu trữ thông tin chi tiết các dịch vụ đã sử dụng trong phiếu tính tiền",
        "columns": [
            {"name": "MaPTT", "type": "char(5)", "pk": True, "fk": "PHIEUTINHTIEN(MaPTT)", "desc": "Mã phiếu tính tiền"},
            {"name": "MADV", "type": "char(5)", "pk": True, "fk": "DICHVU(MaDV)", "desc": "Mã dịch vụ đã sử dụng"},
            {"name": "ChiSoDV", "type": "float", "pk": False, "fk": None, "desc": "Chỉ số dịch vụ đã sử dụng"},
            {"name": "ThanhTien", "type": "money", "pk": False, "fk": None, "desc": "Số tiền của dịch vụ đã sử dụng"},
        ],
    },
]

DDL_SQL = """
CREATE TABLE PHONGTRO (
    MaPT char(5) NOT NULL PRIMARY KEY,
    TenPT nvarchar(50) NULL,
    DienTich float NULL,
    GiaPT money NULL,
    TinhTrangPT nvarchar(20) NULL
);

CREATE TABLE CUDAN (
    MaCD char(5) NOT NULL PRIMARY KEY,
    HoTen nvarchar(50) NULL,
    CCCD nvarchar(12) NULL,
    DiaChi nvarchar(100) NULL,
    SoDT varchar(15) NULL,
    NgayThue smalldatetime NULL,
    TrangThaiCD nvarchar(15) NULL
);

CREATE TABLE HOPDONG (
    MaHD char(5) NOT NULL PRIMARY KEY,
    MaCD char(5) NULL,
    MaPT char(5) NULL,
    NgayKy smalldatetime NULL,
    NgayHetHan smalldatetime NULL,
    TrangThaiHD nvarchar(20) NULL,
    CONSTRAINT FK_HOPDONG_CUDAN FOREIGN KEY (MaCD) REFERENCES CUDAN(MaCD),
    CONSTRAINT FK_HOPDONG_PHONGTRO FOREIGN KEY (MaPT) REFERENCES PHONGTRO(MaPT)
);

CREATE TABLE DICHVU (
    MaDV char(5) NOT NULL PRIMARY KEY,
    TenDV nvarchar(50) NULL,
    DonGia money NULL
);

CREATE TABLE PHIEUTINHTIEN (
    MaPTT char(5) NOT NULL PRIMARY KEY,
    MaHD char(5) NULL,
    SoTienDichVu money NULL,
    SoTienThuePT money NULL,
    TongTienTT money NULL,
    NgayTinhTien smalldatetime NULL,
    TinhTrangTT nvarchar(20) NULL,
    PhuongThucTT nvarchar(20) NULL,
    CONSTRAINT FK_PTT_HOPDONG FOREIGN KEY (MaHD) REFERENCES HOPDONG(MaHD)
);

CREATE TABLE CHITIETTTDV (
    MaPTT char(5) NOT NULL,
    MADV char(5) NOT NULL,
    ChiSoDV float NULL,
    ThanhTien money NULL,
    CONSTRAINT PK_CHITIETTTDV PRIMARY KEY (MaPTT, MADV),
    CONSTRAINT FK_CTDV_PTT FOREIGN KEY (MaPTT) REFERENCES PHIEUTINHTIEN(MaPTT),
    CONSTRAINT FK_CTDV_DV FOREIGN KEY (MADV) REFERENCES DICHVU(MaDV)
);
"""

SEED_SQL = """
INSERT INTO PHONGTRO (MaPT, TenPT, DienTich, GiaPT, TinhTrangPT) VALUES
('PT001', N'Phòng 101', 20, 3500000, N'Đã cho thuê'),
('PT002', N'Phòng 102', 25, 5000000, N'Đã cho thuê'),
('PT003', N'Phòng 201', 30, 5500000, N'Đã cho thuê'),
('PT004', N'Phòng 202', 35, 6500000, N'Đã cho thuê'),
('PT005', N'Phòng 301', 45, 8000000, N'Đã cho thuê'),
('PT006', N'Phòng 302', 18, 3000000, N'Trống');

INSERT INTO CUDAN (MaCD, HoTen, CCCD, DiaChi, SoDT, NgayThue, TrangThaiCD) VALUES
('CD001', N'Nguyễn Văn An',   N'079095000001', N'Tp.HCM',     '0901000001', '2023-05-01', N'Đang ở'),
('CD002', N'Trần Thị Bình',   N'079096000002', N'Đồng Nai',   '0901000002', '2024-01-10', N'Đang ở'),
('CD003', N'Lê Minh Cường',   N'079097000003', N'Bình Dương', '0901000003', '2024-02-01', N'Đang ở'),
('CD004', N'Phạm Thu Dung',   N'079098000004', N'Long An',    '0901000004', '2023-11-15', N'Đã rời đi'),
('CD005', N'Hoàng Quốc Em',   N'079099000005', N'Cần Thơ',    '0901000005', '2024-03-01', N'Đã rời đi'),
('CD006', N'Võ Thị Phương',   N'079094000006', N'Tp.HCM',     '0901000006', '2023-06-01', N'Đã rời đi');

INSERT INTO HOPDONG (MaHD, MaCD, MaPT, NgayKy, NgayHetHan, TrangThaiHD) VALUES
('HD001', 'CD001', 'PT003', '2024-01-05', '2025-01-05', N'Đang thuê'),
('HD002', 'CD001', 'PT004', '2024-06-01', '2025-06-01', N'Đang thuê'),
('HD009', 'CD001', 'PT001', '2023-01-01', '2024-01-01', N'Đã hết hạn'),
('HD003', 'CD002', 'PT005', '2023-08-01', '2024-08-01', N'Đã hết hạn'),
('HD004', 'CD002', 'PT002', '2024-09-01', '2025-09-01', N'Đang thuê'),
('HD010', 'CD002', 'PT001', '2022-05-01', '2023-05-01', N'Đã hết hạn'),
('HD005', 'CD003', 'PT005', '2024-05-01', '2024-11-30', N'Đã hết hạn'),
('HD011', 'CD003', 'PT001', '2024-12-01', '2025-12-01', N'Đang thuê'),
('HD006', 'CD004', 'PT002', '2024-02-01', '2024-10-31', N'Đã hết hạn'),
('HD007', 'CD005', 'PT001', '2024-03-01', '2024-09-30', N'Đã hết hạn'),
('HD008', 'CD006', 'PT001', '2023-06-01', '2023-12-31', N'Đã hết hạn');

INSERT INTO DICHVU (MaDV, TenDV, DonGia) VALUES
('DV001', N'Điện',       4000),
('DV002', N'Nước',       20000),
('DV003', N'Internet',   150000),
('DV004', N'Gửi xe',     120000),
('DV005', N'Dọn phòng',  200000);

INSERT INTO PHIEUTINHTIEN (MaPTT, MaHD, SoTienDichVu, SoTienThuePT, TongTienTT, NgayTinhTien, TinhTrangTT, PhuongThucTT) VALUES
('PTT01', 'HD001', 870000, 5500000, 6370000, '2024-10-15', N'Đã thanh toán',   N'Chuyển khoản'),
('PTT02', 'HD002', 830000, 6500000, 7330000, '2024-11-15', N'Đã thanh toán',   N'Chuyển khoản'),
('PTT03', 'HD002', 200000, 6500000, 6700000, '2024-12-10', N'Chưa thanh toán', N'Chuyển khoản'),
('PTT04', 'HD002', 410000, 6500000, 6910000, '2024-12-15', N'Đã thanh toán',   N'Chuyển khoản'),
('PTT05', 'HD004', 202000, 5000000, 5202000, '2024-12-15', N'Đã thanh toán',   N'Chuyển khoản'),
('PTT06', 'HD005', 270000, 8000000, 8270000, '2024-08-15', N'Đã thanh toán',   N'Tiền mặt'),
('PTT07', 'HD011', 158000, 3500000, 3658000, '2024-12-20', N'Đã thanh toán',   N'Tiền mặt'),
('PTT08', 'HD005', 150000, 8000000, 8150000, '2024-09-15', N'Đã thanh toán',   N'Chuyển khoản'),
('PTT09', 'HD006', 136000, 5000000, 5136000, '2024-06-15', N'Đã thanh toán',   N'Chuyển khoản'),
('PTT10', 'HD007', 250000, 3500000, 3750000, '2024-07-15', N'Đã thanh toán',   N'Tiền mặt'),
('PTT11', 'HD008',  80000, 3500000, 3580000, '2023-12-15', N'Đã thanh toán',   N'Chuyển khoản'),
('PTT12', 'HD003',   8000, 8000000, 8008000, '2024-05-15', N'Chưa thanh toán', N'Tiền mặt');

INSERT INTO CHITIETTTDV (MaPTT, MADV, ChiSoDV, ThanhTien) VALUES
-- PTT01: dùng đủ 4 DV <= 150,000 + DV005
('PTT01', 'DV001', 50, 200000),
('PTT01', 'DV002', 10, 200000),
('PTT01', 'DV003',  1, 150000),
('PTT01', 'DV004',  1, 120000),
('PTT01', 'DV005',  1, 200000),
-- PTT02: HD002 tháng 11 (đã TT): DV001, DV003, DV004, DV005 -> 400k + 150k + 120k? wait 400k+150k+240k+200k = 990k! Let's use ChiSoDV=60 for DV001 -> 240k + 150k + 240k + 200k = 830k!
('PTT02', 'DV001', 60, 240000),
('PTT02', 'DV003',  1, 150000),
('PTT02', 'DV004',  2, 240000),
('PTT02', 'DV005',  1, 200000),
-- PTT03: HD002 tháng 12 (chưa TT): DV005
('PTT03', 'DV005',  1, 200000),
-- PTT04: HD002 tháng 12 (đã TT, ngày 15/12/2024): DV001, DV002, DV003
('PTT04', 'DV001', 40, 160000),
('PTT04', 'DV002',  5, 100000),
('PTT04', 'DV003',  1, 150000),
-- PTT05: ngày 15/12/2024 (đã TT): DV001, DV002, DV003 (ChiSoDV < 5)
('PTT05', 'DV001',  3,  12000),
('PTT05', 'DV002',  2,  40000),
('PTT05', 'DV003',  1, 150000),
-- PTT06: HD005 (ChiSoDV >= 5)
('PTT06', 'DV002',  6, 120000),
('PTT06', 'DV003',  1, 150000),
-- PTT07: HD011 (ChiSoDV < 5)
('PTT07', 'DV001',  2,   8000),
('PTT07', 'DV003',  1, 150000),
-- PTT08: HD005
('PTT08', 'DV003',  1, 150000),
-- PTT09: HD006 (ChiSoDV < 5)
('PTT09', 'DV001',  4,  16000),
('PTT09', 'DV004',  1, 120000),
-- PTT10: HD007 (ChiSoDV = 5 exact boundary)
('PTT10', 'DV002',  5, 100000),
('PTT10', 'DV003',  1, 150000),
-- PTT11: HD008 (năm 2023)
('PTT11', 'DV001', 10,  40000),
('PTT11', 'DV002',  2,  40000),
-- PTT12: HD003 (chưa TT)
('PTT12', 'DV001',  2,   8000);
"""
