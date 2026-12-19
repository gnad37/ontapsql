"""Dataset: Quản lý khám bệnh (UIT Đề 301 & 302)."""

DB_NAME = "UIT_PRACTICE_QLKB"
TITLE = "Quản lý khám bệnh (QLKB)"

TABLES_DELETE_ORDER = [
    "CHITIETDT",
    "DONTHUOC",
    "THUOC",
    "KHAMBENH",
    "BACSI",
    "BENHNHAN",
]

SCHEMA_META = [
    {
        "table": "BENHNHAN",
        "description": "Lưu trữ thông tin Bệnh nhân",
        "columns": [
            {"name": "MaBN", "type": "char(5)", "pk": True, "fk": None, "desc": "Mã bệnh nhân"},
            {"name": "HoTenBN", "type": "nvarchar(50)", "pk": False, "fk": None, "desc": "Họ tên bệnh nhân"},
            {"name": "NgaySinh", "type": "smalldatetime", "pk": False, "fk": None, "desc": "Ngày tháng năm sinh"},
            {"name": "CCCD", "type": "nvarchar(12)", "pk": False, "fk": None, "desc": "Số căn cước công dân"},
            {"name": "SoBHYT", "type": "nvarchar(15)", "pk": False, "fk": None, "desc": "Số bảo hiểm y tế"},
            {"name": "BHYTChiTra", "type": "float", "pk": False, "fk": None, "desc": "Tỉ lệ chi phí do BHYT chi trả"},
            {"name": "DiaChi", "type": "nvarchar(100)", "pk": False, "fk": None, "desc": "Địa chỉ cư trú của bệnh nhân"},
        ],
    },
    {
        "table": "BACSI",
        "description": "Lưu trữ thông tin Bác sĩ",
        "columns": [
            {"name": "MaBS", "type": "char(5)", "pk": True, "fk": None, "desc": "Mã bác sĩ"},
            {"name": "HoTenBS", "type": "nvarchar(50)", "pk": False, "fk": None, "desc": "Họ tên bác sĩ"},
            {"name": "NgayBDLV", "type": "smalldatetime", "pk": False, "fk": None, "desc": "Ngày bắt đầu làm việc"},
            {"name": "ChuyenKhoa", "type": "nvarchar(50)", "pk": False, "fk": None, "desc": "Chuyên khoa công tác"},
        ],
    },
    {
        "table": "KHAMBENH",
        "description": "Lưu trữ thông tin Khám bệnh của bệnh nhân",
        "columns": [
            {"name": "MaKB", "type": "char(5)", "pk": True, "fk": None, "desc": "Mã khám bệnh"},
            {"name": "MaBN", "type": "char(5)", "pk": False, "fk": "BENHNHAN(MaBN)", "desc": "Mã bệnh nhân"},
            {"name": "MaBS", "type": "char(5)", "pk": False, "fk": "BACSI(MaBS)", "desc": "Mã bác sĩ"},
            {"name": "NgayKham", "type": "smalldatetime", "pk": False, "fk": None, "desc": "Ngày khám bệnh"},
            {"name": "TrieuChung", "type": "nvarchar(255)", "pk": False, "fk": None, "desc": "Triệu chứng của bệnh nhân"},
            {"name": "KetLuan", "type": "nvarchar(255)", "pk": False, "fk": None, "desc": "Kết luận của bác sĩ"},
            {"name": "TaiKham", "type": "int", "pk": False, "fk": None, "desc": "Thời gian tái khám (ngày)"},
        ],
    },
    {
        "table": "THUOC",
        "description": "Lưu trữ thông tin Thuốc",
        "columns": [
            {"name": "MaThuoc", "type": "char(5)", "pk": True, "fk": None, "desc": "Mã thuốc"},
            {"name": "TenThuoc", "type": "nvarchar(50)", "pk": False, "fk": None, "desc": "Tên thuốc"},
            {"name": "LoaiThuoc", "type": "nvarchar(50)", "pk": False, "fk": None, "desc": "Loại thuốc"},
            {"name": "DVT", "type": "nvarchar(20)", "pk": False, "fk": None, "desc": "Đơn vị tính (viên, hộp, lọ, vỉ)"},
            {"name": "DonGia", "type": "money", "pk": False, "fk": None, "desc": "Đơn giá của thuốc (VNĐ)"},
        ],
    },
    {
        "table": "DONTHUOC",
        "description": "Lưu trữ thông tin Đơn thuốc của mỗi lần khám bệnh",
        "columns": [
            {"name": "MaDT", "type": "char(5)", "pk": True, "fk": None, "desc": "Mã đơn thuốc"},
            {"name": "MaKB", "type": "char(5)", "pk": False, "fk": "KHAMBENH(MaKB)", "desc": "Mã khám bệnh"},
            {"name": "TriGiaDT", "type": "money", "pk": False, "fk": None, "desc": "Trị giá đơn thuốc (trước BHYT)"},
            {"name": "BHYTChiTra", "type": "float", "pk": False, "fk": None, "desc": "Tỉ lệ chi phí do BHYT chi trả"},
            {"name": "NgayCapThuoc", "type": "smalldatetime", "pk": False, "fk": None, "desc": "Ngày cấp phát thuốc"},
            {"name": "TongTienTT", "type": "money", "pk": False, "fk": None, "desc": "Tổng tiền bệnh nhân thanh toán (sau BHYT)"},
            {"name": "TinhTrangDT", "type": "nvarchar(30)", "pk": False, "fk": None, "desc": "Tình trạng đơn thuốc (Chưa thanh toán, Đã thanh toán)"},
        ],
    },
    {
        "table": "CHITIETDT",
        "description": "Lưu trữ thông tin chi tiết các thuốc được kê trong đơn thuốc",
        "columns": [
            {"name": "MaDT", "type": "char(5)", "pk": True, "fk": "DONTHUOC(MaDT)", "desc": "Mã đơn thuốc"},
            {"name": "MaThuoc", "type": "char(5)", "pk": True, "fk": "THUOC(MaThuoc)", "desc": "Mã thuốc"},
            {"name": "SoLuong", "type": "int", "pk": False, "fk": None, "desc": "Số lượng thuốc cấp phát"},
            {"name": "ThanhTien", "type": "money", "pk": False, "fk": None, "desc": "Tổng số tiền thuốc"},
        ],
    },
]

DDL_SQL = """
CREATE TABLE BENHNHAN (
    MaBN char(5) NOT NULL PRIMARY KEY,
    HoTenBN nvarchar(50) NULL,
    NgaySinh smalldatetime NULL,
    CCCD nvarchar(12) NULL,
    SoBHYT nvarchar(15) NULL,
    BHYTChiTra float NULL,
    DiaChi nvarchar(100) NULL
);

CREATE TABLE BACSI (
    MaBS char(5) NOT NULL PRIMARY KEY,
    HoTenBS nvarchar(50) NULL,
    NgayBDLV smalldatetime NULL,
    ChuyenKhoa nvarchar(50) NULL
);

CREATE TABLE KHAMBENH (
    MaKB char(5) NOT NULL PRIMARY KEY,
    MaBN char(5) NULL,
    MaBS char(5) NULL,
    NgayKham smalldatetime NULL,
    TrieuChung nvarchar(255) NULL,
    KetLuan nvarchar(255) NULL,
    TaiKham int NULL,
    CONSTRAINT FK_KHAMBENH_BENHNHAN FOREIGN KEY (MaBN) REFERENCES BENHNHAN(MaBN),
    CONSTRAINT FK_KHAMBENH_BACSI FOREIGN KEY (MaBS) REFERENCES BACSI(MaBS)
);

CREATE TABLE THUOC (
    MaThuoc char(5) NOT NULL PRIMARY KEY,
    TenThuoc nvarchar(50) NULL,
    LoaiThuoc nvarchar(50) NULL,
    DVT nvarchar(20) NULL,
    DonGia money NULL
);

CREATE TABLE DONTHUOC (
    MaDT char(5) NOT NULL PRIMARY KEY,
    MaKB char(5) NULL,
    TriGiaDT money NULL,
    BHYTChiTra float NULL,
    NgayCapThuoc smalldatetime NULL,
    TongTienTT money NULL,
    TinhTrangDT nvarchar(30) NULL,
    CONSTRAINT FK_DONTHUOC_KHAMBENH FOREIGN KEY (MaKB) REFERENCES KHAMBENH(MaKB)
);

CREATE TABLE CHITIETDT (
    MaDT char(5) NOT NULL,
    MaThuoc char(5) NOT NULL,
    SoLuong int NULL,
    ThanhTien money NULL,
    CONSTRAINT PK_CHITIETDT PRIMARY KEY (MaDT, MaThuoc),
    CONSTRAINT FK_CTDT_DT FOREIGN KEY (MaDT) REFERENCES DONTHUOC(MaDT),
    CONSTRAINT FK_CTDT_THUOC FOREIGN KEY (MaThuoc) REFERENCES THUOC(MaThuoc)
);
"""

SEED_SQL = """
INSERT INTO BENHNHAN (MaBN, HoTenBN, NgaySinh, CCCD, SoBHYT, BHYTChiTra, DiaChi) VALUES
('BN001', N'Nguyễn Minh Anh',   '1995-03-14', N'079095001111', N'DN479000111', 0.2, N'Tp.HCM'),
('BN002', N'Trần Hoàng Bảo',    '1992-08-22', N'079092002222', N'DN479000222', 0.1, N'Tp.HCM'),
('BN003', N'Lê Thị Cẩm',        '1988-11-05', N'079088003333', N'DN479000333', 0.3, N'Đồng Nai'),
('BN004', N'Phạm Quốc Đạt',     '2000-01-19', N'079100004444', NULL,           0.0, N'Bình Dương'),
('BN005', N'Hoàng Gia Hân',     '1998-06-30', N'079098005555', NULL,           0.0, N'Long An'),
('BN006', N'Vũ Ngọc Khánh',     '1990-12-10', N'079090006666', N'DN479000666', 0.5, N'Tp.HCM'),
('BN007', N'Đặng Thành Long',   '1996-04-25', N'079096007777', NULL,           0.0, N'Cần Thơ');

INSERT INTO BACSI (MaBS, HoTenBS, NgayBDLV, ChuyenKhoa) VALUES
('BS001', N'BS. Lê Văn Hùng',    '2015-06-01', N'Nội khoa'),
('BS002', N'BS. Nguyễn Thị Lan', '2017-09-15', N'Tai mũi họng'),
('BS003', N'BS. Trần Minh Phúc', '2019-02-10', N'Tai mũi họng'),
('BS004', N'BS. Phạm Thu Hà',    '2020-08-01', N'Da liễu'),
('BS005', N'BS. Võ Quang Vinh',  '2021-01-15', N'Tim mạch');

INSERT INTO KHAMBENH (MaKB, MaBN, MaBS, NgayKham, TrieuChung, KetLuan, TaiKham) VALUES
('KB001', 'BN001', 'BS001', '2024-03-10', N'Sốt nhẹ, mệt mỏi',     N'Cảm cúm',           7),
('KB002', 'BN001', 'BS002', '2024-07-15', N'Đau họng, nghẹt mũi',  N'Viêm họng cấp',     14),
('KB003', 'BN001', 'BS001', '2024-12-01', N'Đau đầu, nhức mỏi',    N'Đau đầu căng cơ',   30),
('KB004', 'BN002', 'BS002', '2023-11-20', N'Ù tai, ho khan',       N'Viêm tai giữa',     14),
('KB005', 'BN002', 'BS001', '2024-05-12', N'Ho kéo dài',           N'Viêm phế quản nhẹ', 10),
('KB006', 'BN002', 'BS001', '2024-12-01', N'Đau nhức khớp',        N'Căng cơ nhẹ',       14),
('KB007', 'BN003', 'BS001', '2024-04-18', N'Sốt cao, ho đờm',      N'Viêm phổi nhẹ',     14),
('KB008', 'BN003', 'BS002', '2024-10-05', N'Đau rát họng',         N'Viêm amidan',       7),
('KB009', 'BN004', 'BS004', '2024-06-20', N'Nổi mẩn ngứa',         N'Dị ứng da',         7),
('KB010', 'BN004', 'BS001', '2024-09-10', N'Rối loạn tiêu hóa',    N'Viêm dạ dày nhẹ',   15),
('KB011', 'BN005', 'BS003', '2024-08-14', N'Sổ mũi, đau đầu',      N'Viêm xoang nhẹ',    10),
('KB012', 'BN006', 'BS003', '2024-11-02', N'Khàn tiếng, đau họng', N'Viêm thanh quản',   14),
('KB013', 'BN007', 'BS004', '2024-08-22', N'Phát ban đỏ',          N'Viêm da cơ địa',    14),
('KB014', 'BN007', 'BS004', '2024-12-01', N'Ngứa kéo dài',         N'Chàm tiếp xúc',     21);

INSERT INTO THUOC (MaThuoc, TenThuoc, LoaiThuoc, DVT, DonGia) VALUES
('T0001', N'Loratadin 10mg',   N'Thuốc dị ứng',   N'viên', 10000),
('T0002', N'Cetirizin 10mg',   N'Thuốc dị ứng',   N'vỉ',   25000),
('T0003', N'Paracetamol 500',  N'Thuốc giảm đau', N'hộp',  40000),
('T0004', N'Ibuprofen 400',    N'Thuốc giảm đau', N'lọ',   50000),
('T0005', N'Amoxicillin 500',  N'Kháng sinh',     N'vỉ',   30000),
('T0006', N'Azithromycin 500', N'Kháng sinh',     N'hộp',  120000);

INSERT INTO DONTHUOC (MaDT, MaKB, TriGiaDT, BHYTChiTra, NgayCapThuoc, TongTienTT, TinhTrangDT) VALUES
('DT001', 'KB001', 150000, 0.2, '2024-03-12', 120000, N'Đã thanh toán'),
('DT002', 'KB002', 240000, 0.2, '2024-07-16', 192000, N'Đã thanh toán'),
('DT003', 'KB003', 120000, 0.2, '2024-12-01',  96000, N'Đã thanh toán'),
('DT004', 'KB005', 100000, 0.1, '2024-05-12',  90000, N'Đã thanh toán'),
('DT005', 'KB006', 100000, 0.1, '2024-12-01',  90000, N'Đã thanh toán'),
('DT006', 'KB007', 480000, 0.3, '2024-04-20', 336000, N'Đã thanh toán'),
('DT007', 'KB009', 100000, 0.0, '2024-06-21', 100000, N'Đã thanh toán'),
('DT008', 'KB014', 360000, 0.0, '2024-12-01', 360000, N'Chưa thanh toán'),
('DT009', 'KB011',  80000, 0.0, '2024-08-15',  80000, N'Đã thanh toán'),
('DT010', 'KB012', 360000, 0.5, '2024-11-03', 180000, N'Đã thanh toán');

INSERT INTO CHITIETDT (MaDT, MaThuoc, SoLuong, ThanhTien) VALUES
-- DT001: đủ cả 2 Thuốc dị ứng (T0001, T0002) + T0005
('DT001', 'T0001', 2,  20000),
('DT001', 'T0002', 4, 100000),
('DT001', 'T0005', 1,  30000),
-- DT002:
('DT002', 'T0006', 2, 240000),
-- DT003 (ngày 01/12/2024, đã TT): T0003, T0004, T0005
('DT003', 'T0003', 1,  40000),
('DT003', 'T0004', 1,  50000),
('DT003', 'T0005', 1,  30000),
-- DT004 (decoy 301 3.3: chỉ 1/2 dị ứng + 1 giảm đau):
('DT004', 'T0001', 2,  20000),
('DT004', 'T0003', 2,  80000),
-- DT005 (ngày 01/12/2024, đã TT): T0003, T0005 (không có T0004)
('DT005', 'T0003', 1,  40000),
('DT005', 'T0005', 2,  60000),
-- DT006:
('DT006', 'T0006', 4, 480000),
-- DT007:
('DT007', 'T0001', 5,  50000),
('DT007', 'T0004', 1,  50000),
-- DT008 (ngày 01/12/2024, CHƯA TT):
('DT008', 'T0006', 3, 360000),
-- DT009:
('DT009', 'T0003', 2,  80000),
-- DT010:
('DT010', 'T0006', 3, 360000);
"""
