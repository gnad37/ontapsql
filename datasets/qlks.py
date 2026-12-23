"""Dataset: Quản lý đặt phòng khách sạn (QLKS — Đề test mẫu #4_TEST_RS)."""

DB_NAME = "UIT_PRACTICE_QLKS"
SCHEMA_NAME = "qlks"
TITLE = "Quản lý đặt phòng khách sạn (QLKS)"

TABLES_DELETE_ORDER = [
    "CTDICHVU",
    "THANHTOAN",
    "DATPHONG",
    "KHACHHANG",
    "DICHVU",
    "PHONG",
]

SCHEMA_META = [
    {
        "table": "PHONG",
        "description": "Lưu trữ thông tin Phòng khách sạn",
        "columns": [
            {"name": "MaPH", "type": "char(5)", "pk": True, "fk": None, "desc": "Mã phòng"},
            {"name": "LoaiPhong", "type": "varchar(50)", "pk": False, "fk": None, "desc": "Loại phòng (Deluxe, Suite, Standard, VIP)"},
            {"name": "GiaPhong", "type": "money", "pk": False, "fk": None, "desc": "Giá thuê phòng / đêm (VNĐ)"},
            {"name": "TinhTrangPhong", "type": "nvarchar(20)", "pk": False, "fk": None, "desc": "Tình trạng phòng"},
            {"name": "DienTich", "type": "float", "pk": False, "fk": None, "desc": "Diện tích phòng (m²)"},
        ],
    },
    {
        "table": "DICHVU",
        "description": "Lưu trữ thông tin Dịch vụ khách sạn",
        "columns": [
            {"name": "MaDV", "type": "char(5)", "pk": True, "fk": None, "desc": "Mã dịch vụ"},
            {"name": "TenDV", "type": "nvarchar(50)", "pk": False, "fk": None, "desc": "Tên dịch vụ"},
            {"name": "DonGia", "type": "money", "pk": False, "fk": None, "desc": "Đơn giá dịch vụ (VNĐ)"},
        ],
    },
    {
        "table": "KHACHHANG",
        "description": "Lưu trữ thông tin Khách hàng",
        "columns": [
            {"name": "MaKH", "type": "char(5)", "pk": True, "fk": None, "desc": "Mã khách hàng"},
            {"name": "HoTen", "type": "nvarchar(50)", "pk": False, "fk": None, "desc": "Họ tên khách hàng"},
            {"name": "CCCD", "type": "varchar(12)", "pk": False, "fk": None, "desc": "Số căn cước công dân"},
            {"name": "NgaySinh", "type": "smalldatetime", "pk": False, "fk": None, "desc": "Ngày sinh"},
            {"name": "GioiTinh", "type": "nvarchar(10)", "pk": False, "fk": None, "desc": "Giới tính"},
            {"name": "SoDT", "type": "varchar(15)", "pk": False, "fk": None, "desc": "Số điện thoại"},
            {"name": "Email", "type": "varchar(50)", "pk": False, "fk": None, "desc": "Địa chỉ email"},
            {"name": "DiaChi", "type": "nvarchar(150)", "pk": False, "fk": None, "desc": "Địa chỉ liên hệ"},
        ],
    },
    {
        "table": "DATPHONG",
        "description": "Lưu trữ thông tin Đơn đặt phòng",
        "columns": [
            {"name": "MaDatPhong", "type": "char(5)", "pk": True, "fk": None, "desc": "Mã đặt phòng"},
            {"name": "MaKH", "type": "char(5)", "pk": False, "fk": "KHACHHANG(MaKH)", "desc": "Mã khách hàng"},
            {"name": "MaPH", "type": "char(5)", "pk": False, "fk": "PHONG(MaPH)", "desc": "Mã phòng"},
            {"name": "NgayDat", "type": "smalldatetime", "pk": False, "fk": None, "desc": "Ngày đặt phòng"},
            {"name": "NgayCheckIn", "type": "smalldatetime", "pk": False, "fk": None, "desc": "Ngày nhận phòng (check-in)"},
            {"name": "NgayCheckOut", "type": "smalldatetime", "pk": False, "fk": None, "desc": "Ngày trả phòng (check-out)"},
            {"name": "TrangThai", "type": "nvarchar(20)", "pk": False, "fk": None, "desc": "Trạng thái đơn (Đã xác nhận, Đã hủy, ...)"},
        ],
    },
    {
        "table": "THANHTOAN",
        "description": "Lưu trữ thông tin Thanh toán cho đơn đặt phòng",
        "columns": [
            {"name": "MaThanhToan", "type": "char(5)", "pk": True, "fk": None, "desc": "Mã thanh toán"},
            {"name": "MaDatPhong", "type": "char(5)", "pk": False, "fk": "DATPHONG(MaDatPhong)", "desc": "Mã đặt phòng"},
            {"name": "SoTien", "type": "money", "pk": False, "fk": None, "desc": "Số tiền thanh toán (VNĐ)"},
            {"name": "PTThanhToan", "type": "nvarchar(20)", "pk": False, "fk": None, "desc": "Phương thức thanh toán"},
            {"name": "TTThanhToan", "type": "nvarchar(30)", "pk": False, "fk": None, "desc": "Tình trạng thanh toán (Đã thanh toán, Chưa thanh toán)"},
            {"name": "NgayThanhToan", "type": "smalldatetime", "pk": False, "fk": None, "desc": "Ngày thanh toán"},
        ],
    },
    {
        "table": "CTDICHVU",
        "description": "Chi tiết sử dụng dịch vụ theo từng lần đặt phòng và ngày sử dụng",
        "columns": [
            {"name": "MaDatPhong", "type": "char(5)", "pk": True, "fk": "DATPHONG(MaDatPhong)", "desc": "Mã đặt phòng"},
            {"name": "MaDV", "type": "char(5)", "pk": True, "fk": "DICHVU(MaDV)", "desc": "Mã dịch vụ"},
            {"name": "NgaySuDung", "type": "smalldatetime", "pk": True, "fk": None, "desc": "Ngày sử dụng dịch vụ"},
            {"name": "SoLuong", "type": "int", "pk": False, "fk": None, "desc": "Số lượng sử dụng"},
            {"name": "ThanhTien", "type": "money", "pk": False, "fk": None, "desc": "Thành tiền dịch vụ (VNĐ)"},
        ],
    },
]

DDL_SQL = """
CREATE TABLE PHONG (
    MaPH char(5) PRIMARY KEY,
    LoaiPhong varchar(50),
    GiaPhong money,
    TinhTrangPhong nvarchar(20),
    DienTich float
);

CREATE TABLE DICHVU (
    MaDV char(5) PRIMARY KEY,
    TenDV nvarchar(50),
    DonGia money
);

CREATE TABLE KHACHHANG (
    MaKH char(5) PRIMARY KEY,
    HoTen nvarchar(50),
    CCCD varchar(12),
    NgaySinh smalldatetime,
    GioiTinh nvarchar(10),
    SoDT varchar(15),
    Email varchar(50),
    DiaChi nvarchar(150)
);

CREATE TABLE DATPHONG (
    MaDatPhong char(5) PRIMARY KEY,
    MaKH char(5) FOREIGN KEY REFERENCES KHACHHANG(MaKH),
    MaPH char(5) FOREIGN KEY REFERENCES PHONG(MaPH),
    NgayDat smalldatetime,
    NgayCheckIn smalldatetime,
    NgayCheckOut smalldatetime,
    TrangThai nvarchar(20)
);

CREATE TABLE THANHTOAN (
    MaThanhToan char(5) PRIMARY KEY,
    MaDatPhong char(5) FOREIGN KEY REFERENCES DATPHONG(MaDatPhong),
    SoTien money,
    PTThanhToan nvarchar(20),
    TTThanhToan nvarchar(30),
    NgayThanhToan smalldatetime
);

CREATE TABLE CTDICHVU (
    MaDatPhong char(5) FOREIGN KEY REFERENCES DATPHONG(MaDatPhong),
    MaDV char(5) FOREIGN KEY REFERENCES DICHVU(MaDV),
    NgaySuDung smalldatetime,
    SoLuong int,
    ThanhTien money,
    PRIMARY KEY (MaDatPhong, MaDV, NgaySuDung)
);
"""

SEED_SQL = """
SET DATEFORMAT ymd;

INSERT INTO PHONG (MaPH, LoaiPhong, GiaPhong, TinhTrangPhong, DienTich) VALUES
('PH001', 'Deluxe',   2500000, N'Đang sử dụng', 45.0),
('PH002', 'Deluxe',   2200000, N'Trống',        42.0),
('PH003', 'Suite',    3500000, N'Đang sử dụng', 65.0),
('PH004', 'Deluxe',   2000000, N'Trống',        38.0),
('PH005', 'Standard',  450000, N'Trống',        30.0),
('PH006', 'VIP',      5000000, N'Bảo trì',      95.0);

INSERT INTO DICHVU (MaDV, TenDV, DonGia) VALUES
('DV001', N'Spa',              500000),
('DV002', N'Massage',          600000),
('DV003', N'Ăn sáng Buffet',   300000),
('DV004', N'Giặt ủi',          150000),
('DV005', N'Đưa đón sân bay',  400000);

INSERT INTO KHACHHANG (MaKH, HoTen, CCCD, NgaySinh, GioiTinh, SoDT, Email, DiaChi) VALUES
('KH001', N'Nguyễn Minh An',   '079201001122', '1995-03-12', N'Nam', '0901112233', 'an.nguyen@gmail.com',   N'Quận 1, TP.HCM'),
('KH002', N'Trần Thảo Vy',     '079201003344', '1998-07-24', N'Nữ',  '0902223344', 'vy.tran@uit.edu.vn',    N'TP. Thủ Đức, TP.HCM'),
('KH003', N'Lê Quốc Bảo',      '079201005566', '1990-11-05', N'Nam', '0903334455', 'bao.le@outlook.com',    N'Quận 3, TP.HCM'),
('KH004', N'Phạm Ngọc Hân',    '079201007788', '2000-01-19', N'Nữ',  '0904445566', 'han.pham@yahoo.com',    N'Quận 7, TP.HCM'),
('KH005', N'Võ Hoàng Long',    '079201009900', '1993-09-30', N'Nam', '0905556677', 'long.vo@company.vn',    N'Biên Hòa, Đồng Nai');

INSERT INTO DATPHONG (MaDatPhong, MaKH, MaPH, NgayDat, NgayCheckIn, NgayCheckOut, TrangThai) VALUES
('DP001', 'KH001', 'PH001', '2025-02-10', '2025-02-15', '2025-02-18', N'Đã xác nhận'),
('DP002', 'KH001', 'PH001', '2025-04-05', '2025-04-10', '2025-04-13', N'Đã xác nhận'),
('DP003', 'KH002', 'PH002', '2025-03-12', '2025-03-20', '2025-03-23', N'Đã xác nhận'),
('DP004', 'KH003', 'PH003', '2025-05-01', '2025-05-05', '2025-05-08', N'Đã xác nhận'),
('DP005', 'KH004', 'PH004', '2025-02-20', '2025-02-25', '2025-02-27', N'Đã hủy'),
('DP006', 'KH002', 'PH003', '2025-07-10', '2025-07-15', '2025-07-18', N'Đã xác nhận'),
('DP007', 'KH005', 'PH003', '2025-08-12', '2025-08-20', '2025-08-23', N'Đã xác nhận'),
('DP008', 'KH004', 'PH005', '2025-09-02', '2025-09-05', '2025-09-07', N'Đã xác nhận'),
('DP009', 'KH003', 'PH002', '2024-11-15', '2024-11-20', '2024-11-22', N'Đã xác nhận'),
('DP010', 'KH005', 'PH004', '2025-01-18', '2025-01-22', '2025-01-24', N'Đã xác nhận'),
('DP011', 'KH004', 'PH001', '2025-06-01', '2025-06-05', '2025-06-07', N'Đã xác nhận');

INSERT INTO THANHTOAN (MaThanhToan, MaDatPhong, SoTien, PTThanhToan, TTThanhToan, NgayThanhToan) VALUES
('TT001', 'DP001',  9500000, N'Chuyển khoản', N'Đã thanh toán',   '2025-02-18'),
('TT002', 'DP002',  8750000, N'Thẻ tín dụng', N'Đã thanh toán',   '2025-04-13'),
('TT003', 'DP003',  8300000, N'Chuyển khoản', N'Đã thanh toán',   '2025-03-23'),
('TT004', 'DP004', 11900000, N'Tiền mặt',     N'Đã thanh toán',   '2025-05-08'),
('TT005', 'DP006', 12200000, N'Chuyển khoản', N'Đã thanh toán',   '2025-07-18'),
('TT006', 'DP007', 11100000, N'Chuyển khoản', N'Đã thanh toán',   '2025-08-23'),
('TT007', 'DP008',  1300000, N'Tiền mặt',     N'Đã thanh toán',   '2025-09-07'),
('TT008', 'DP009',  5500000, N'Thẻ tín dụng', N'Đã thanh toán',   '2024-11-22'),
('TT009', 'DP010',  4400000, N'Chuyển khoản', N'Chưa thanh toán', '2025-01-24'),
('TT010', 'DP011',  5300000, N'Tiền mặt',     N'Đã thanh toán',   '2025-06-07');

INSERT INTO CTDICHVU (MaDatPhong, MaDV, NgaySuDung, SoLuong, ThanhTien) VALUES
('DP001', 'DV001', '2025-02-15',  1,  500000),
('DP001', 'DV002', '2025-02-15',  1,  600000),
('DP001', 'DV003', '2025-02-16',  2,  600000),
('DP001', 'DV004', '2025-02-18',  2,  300000),
('DP002', 'DV001', '2025-04-10',  1,  500000),
('DP002', 'DV002', '2025-04-11',  1,  600000),
('DP002', 'DV004', '2025-04-12',  1,  150000),
('DP011', 'DV003', '2025-06-06',  1,  300000),
('DP003', 'DV001', '2025-03-20',  1,  500000),
('DP003', 'DV002', '2025-03-20',  1,  600000),
('DP003', 'DV003', '2025-03-21',  2,  600000),
('DP009', 'DV001', '2024-11-20',  1,  500000),
('DP009', 'DV002', '2024-11-20',  1,  600000),
('DP004', 'DV001', '2025-05-05',  1,  500000),
('DP004', 'DV002', '2025-05-05',  1,  600000),
('DP004', 'DV003', '2025-05-06',  1,  300000),
('DP006', 'DV001', '2025-07-16',  2, 1000000),
('DP006', 'DV004', '2025-07-17',  2,  300000),
('DP006', 'DV005', '2025-07-18',  1,  400000),
('DP007', 'DV003', '2025-08-21',  2,  600000),
('DP005', 'DV004', '2025-02-26', 10, 1500000),
('DP010', 'DV005', '2025-01-23',  1,  400000),
('DP008', 'DV005', '2025-09-06',  1,  400000);
"""
