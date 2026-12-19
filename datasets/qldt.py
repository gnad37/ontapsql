"""Dataset: Quản lý đào tạo & thi cử (Bộ đề chuẩn QLGV nâng cao — Đề 501 & 502)."""

DB_NAME = "UIT_PRACTICE_QLDT"
TITLE = "Quản lý đào tạo & thi cử (QLDT)"

TABLES_DELETE_ORDER = [
    "KETQUAHP",
    "LOPHOCPHAN",
    "HOCPHAN",
    "SINHVIEN",
    "GIANGVIEN",
    "KHOABM",
]

SCHEMA_META = [
    {
        "table": "KHOABM",
        "description": "Lưu trữ thông tin Khoa / Bộ môn",
        "columns": [
            {"name": "MaKhoa", "type": "char(5)", "pk": True, "fk": None, "desc": "Mã khoa / bộ môn"},
            {"name": "TenKhoa", "type": "nvarchar(60)", "pk": False, "fk": None, "desc": "Tên khoa / bộ môn"},
            {"name": "NamTL", "type": "int", "pk": False, "fk": None, "desc": "Năm thành lập"},
        ],
    },
    {
        "table": "GIANGVIEN",
        "description": "Lưu trữ thông tin Giảng viên",
        "columns": [
            {"name": "MaGV", "type": "char(5)", "pk": True, "fk": None, "desc": "Mã giảng viên"},
            {"name": "HoTenGV", "type": "nvarchar(50)", "pk": False, "fk": None, "desc": "Họ tên giảng viên"},
            {"name": "HocVi", "type": "nvarchar(20)", "pk": False, "fk": None, "desc": "Học vị (Tiến sĩ, Thạc sĩ)"},
            {"name": "MucLuong", "type": "money", "pk": False, "fk": None, "desc": "Mức lương (VNĐ)"},
            {"name": "MaKhoa", "type": "char(5)", "pk": False, "fk": "KHOABM(MaKhoa)", "desc": "Mã khoa trực thuộc"},
        ],
    },
    {
        "table": "SINHVIEN",
        "description": "Lưu trữ thông tin Sinh viên",
        "columns": [
            {"name": "MaSV", "type": "char(5)", "pk": True, "fk": None, "desc": "Mã sinh viên"},
            {"name": "HoTenSV", "type": "nvarchar(50)", "pk": False, "fk": None, "desc": "Họ tên sinh viên"},
            {"name": "NgaySinh", "type": "smalldatetime", "pk": False, "fk": None, "desc": "Ngày sinh"},
            {"name": "MaKhoa", "type": "char(5)", "pk": False, "fk": "KHOABM(MaKhoa)", "desc": "Mã khoa đang theo học"},
            {"name": "TongTinChi", "type": "int", "pk": False, "fk": None, "desc": "Tổng số tín chỉ tích lũy"},
        ],
    },
    {
        "table": "HOCPHAN",
        "description": "Lưu trữ thông tin Học phần",
        "columns": [
            {"name": "MaHP", "type": "char(5)", "pk": True, "fk": None, "desc": "Mã học phần"},
            {"name": "TenHP", "type": "nvarchar(60)", "pk": False, "fk": None, "desc": "Tên học phần"},
            {"name": "SoTC", "type": "int", "pk": False, "fk": None, "desc": "Số tín chỉ"},
            {"name": "MaKhoa", "type": "char(5)", "pk": False, "fk": "KHOABM(MaKhoa)", "desc": "Mã khoa phụ trách học phần"},
        ],
    },
    {
        "table": "LOPHOCPHAN",
        "description": "Lưu trữ thông tin Lớp học phần giảng dạy",
        "columns": [
            {"name": "MaLHP", "type": "char(5)", "pk": True, "fk": None, "desc": "Mã lớp học phần"},
            {"name": "MaHP", "type": "char(5)", "pk": False, "fk": "HOCPHAN(MaHP)", "desc": "Mã học phần"},
            {"name": "MaGV", "type": "char(5)", "pk": False, "fk": "GIANGVIEN(MaGV)", "desc": "Mã giảng viên giảng dạy"},
            {"name": "HocKy", "type": "int", "pk": False, "fk": None, "desc": "Học kỳ (1, 2, 3)"},
            {"name": "NamHoc", "type": "int", "pk": False, "fk": None, "desc": "Năm học"},
            {"name": "TuNgay", "type": "smalldatetime", "pk": False, "fk": None, "desc": "Ngày bắt đầu lớp học phần"},
            {"name": "DenNgay", "type": "smalldatetime", "pk": False, "fk": None, "desc": "Ngày kết thúc lớp học phần"},
            {"name": "SiSo", "type": "int", "pk": False, "fk": None, "desc": "Sĩ số sinh viên đăng ký lớp"},
        ],
    },
    {
        "table": "KETQUAHP",
        "description": "Lưu trữ thông tin Kết quả thi học phần của sinh viên",
        "columns": [
            {"name": "MaLHP", "type": "char(5)", "pk": True, "fk": "LOPHOCPHAN(MaLHP)", "desc": "Mã lớp học phần"},
            {"name": "MaSV", "type": "char(5)", "pk": True, "fk": "SINHVIEN(MaSV)", "desc": "Mã sinh viên"},
            {"name": "NgayThi", "type": "smalldatetime", "pk": False, "fk": None, "desc": "Ngày thi kết thúc học phần"},
            {"name": "DiemThi", "type": "float", "pk": False, "fk": None, "desc": "Điểm thi (thang điểm 10)"},
            {"name": "KetQua", "type": "nvarchar(15)", "pk": False, "fk": None, "desc": "Kết quả (Đạt, Không đạt)"},
        ],
    },
]

DDL_SQL = """
CREATE TABLE KHOABM (
    MaKhoa char(5) NOT NULL PRIMARY KEY,
    TenKhoa nvarchar(60) NULL,
    NamTL int NULL
);

CREATE TABLE GIANGVIEN (
    MaGV char(5) NOT NULL PRIMARY KEY,
    HoTenGV nvarchar(50) NULL,
    HocVi nvarchar(20) NULL,
    MucLuong money NULL,
    MaKhoa char(5) NULL,
    CONSTRAINT FK_GV_KHOA FOREIGN KEY (MaKhoa) REFERENCES KHOABM(MaKhoa)
);

CREATE TABLE SINHVIEN (
    MaSV char(5) NOT NULL PRIMARY KEY,
    HoTenSV nvarchar(50) NULL,
    NgaySinh smalldatetime NULL,
    MaKhoa char(5) NULL,
    TongTinChi int NULL,
    CONSTRAINT FK_SV_KHOA FOREIGN KEY (MaKhoa) REFERENCES KHOABM(MaKhoa)
);

CREATE TABLE HOCPHAN (
    MaHP char(5) NOT NULL PRIMARY KEY,
    TenHP nvarchar(60) NULL,
    SoTC int NULL,
    MaKhoa char(5) NULL,
    CONSTRAINT FK_HP_KHOA FOREIGN KEY (MaKhoa) REFERENCES KHOABM(MaKhoa)
);

CREATE TABLE LOPHOCPHAN (
    MaLHP char(5) NOT NULL PRIMARY KEY,
    MaHP char(5) NULL,
    MaGV char(5) NULL,
    HocKy int NULL,
    NamHoc int NULL,
    TuNgay smalldatetime NULL,
    DenNgay smalldatetime NULL,
    SiSo int NULL,
    CONSTRAINT FK_LHP_HP FOREIGN KEY (MaHP) REFERENCES HOCPHAN(MaHP),
    CONSTRAINT FK_LHP_GV FOREIGN KEY (MaGV) REFERENCES GIANGVIEN(MaGV)
);

CREATE TABLE KETQUAHP (
    MaLHP char(5) NOT NULL,
    MaSV char(5) NOT NULL,
    NgayThi smalldatetime NULL,
    DiemThi float NULL,
    KetQua nvarchar(15) NULL,
    CONSTRAINT PK_KETQUAHP PRIMARY KEY (MaLHP, MaSV),
    CONSTRAINT FK_KQHP_LHP FOREIGN KEY (MaLHP) REFERENCES LOPHOCPHAN(MaLHP),
    CONSTRAINT FK_KQHP_SV FOREIGN KEY (MaSV) REFERENCES SINHVIEN(MaSV)
);
"""

SEED_SQL = """
INSERT INTO KHOABM (MaKhoa, TenKhoa, NamTL) VALUES
('KHMT', N'Khoa học máy tính',   2006),
('HTTT', N'Hệ thống thông tin',  2006),
('CNPM', N'Công nghệ phần mềm',  2007),
('KTMT', N'Kỹ thuật máy tính',   2008);

INSERT INTO GIANGVIEN (MaGV, HoTenGV, HocVi, MucLuong, MaKhoa) VALUES
('GV001', N'TS. Nguyễn Minh Trí',    N'Tiến sĩ', 25000000, 'KHMT'),
('GV002', N'ThS. Lê Thị Ngọc',       N'Thạc sĩ', 16000000, 'KHMT'),
('GV003', N'PGS.TS. Trần Đức Hòa',   N'Tiến sĩ', 32000000, 'HTTT'),
('GV004', N'ThS. Phạm Văn Long',     N'Thạc sĩ', 22000000, 'HTTT'),
('GV005', N'TS. Võ Hoàng Anh',       N'Tiến sĩ', 24000000, 'CNPM'),
('GV006', N'ThS. Đỗ Tấn Khoa',       N'Thạc sĩ', 15000000, 'KTMT');

INSERT INTO HOCPHAN (MaHP, TenHP, SoTC, MaKhoa) VALUES
('HP001', N'Cấu trúc dữ liệu',   4, 'KHMT'),
('HP002', N'Trí tuệ nhân tạo',   4, 'KHMT'),
('HP003', N'Cơ sở dữ liệu',      4, 'HTTT'),
('HP004', N'Hệ quản trị CSDL',   3, 'HTTT'),
('HP005', N'Nhập môn CNPM',      4, 'CNPM'),
('HP006', N'Kiến trúc máy tính', 3, 'KTMT'),
('HP007', N'Mạng máy tính',      4, 'KTMT');

INSERT INTO SINHVIEN (MaSV, HoTenSV, NgaySinh, MaKhoa, TongTinChi) VALUES
('SV001', N'Nguyễn Anh Quân',  '2005-02-14', 'KHMT', 12),
('SV002', N'Trần Bảo Châu',    '2005-06-20', 'KHMT', 8),
('SV003', N'Lê Quang Minh',    '2004-11-08', 'HTTT', 11),
('SV004', N'Phạm Thảo Nguyên', '2005-09-12', 'HTTT', 7),
('SV005', N'Hoàng Gia Huy',    '2005-01-25', 'CNPM', 8),
('SV006', N'Vũ Khánh An',      '2005-04-30', 'KHMT', 0);

INSERT INTO LOPHOCPHAN (MaLHP, MaHP, MaGV, HocKy, NamHoc, TuNgay, DenNgay, SiSo) VALUES
('LHP01', 'HP001', 'GV001', 1, 2024, '2024-09-02', '2024-11-30', 3),
('LHP02', 'HP002', 'GV001', 1, 2024, '2024-09-02', '2024-12-10', 3),
('LHP03', 'HP003', 'GV003', 1, 2024, '2024-09-05', '2024-12-05', 5),
('LHP04', 'HP004', 'GV004', 1, 2024, '2024-09-10', '2024-12-01', 2),
('LHP05', 'HP005', 'GV005', 2, 2024, '2025-01-10', '2025-04-15', 1),
('LHP06', 'HP006', 'GV006', 2, 2024, '2025-01-15', '2025-04-20', 0);

INSERT INTO KETQUAHP (MaLHP, MaSV, NgayThi, DiemThi, KetQua) VALUES
('LHP01', 'SV001', '2024-12-05', 9.0, N'Đạt'),
('LHP01', 'SV002', '2024-12-05', 9.0, N'Đạt'),
('LHP01', 'SV003', '2024-12-05', 7.5, N'Đạt'),
('LHP02', 'SV001', '2024-12-15', 8.5, N'Đạt'),
('LHP02', 'SV002', '2024-12-15', 4.0, N'Không đạt'),
('LHP02', 'SV005', '2024-12-15', 8.5, N'Đạt'),
('LHP03', 'SV001', '2024-12-10', 8.0, N'Đạt'),
('LHP03', 'SV002', '2024-12-10', 6.5, N'Đạt'),
('LHP03', 'SV003', '2024-12-10', 8.5, N'Đạt'),
('LHP03', 'SV004', '2024-12-10', 6.0, N'Đạt'),
('LHP03', 'SV006', '2024-12-10', 3.5, N'Không đạt'),
('LHP04', 'SV003', '2024-12-06', 8.0, N'Đạt'),
('LHP04', 'SV004', '2024-12-06', 5.5, N'Đạt'),
('LHP05', 'SV005', '2025-04-20', 7.5, N'Đạt');
"""
