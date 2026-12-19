"""Exams 501 and 502 for UIT_PRACTICE_QLDT (QLGV Style & Advanced Boss Queries)."""

from datasets.qldt import DDL_SQL

_CAU_1_QLDT = {
    "id": "1",
    "label": "Câu 1",
    "points": 2.5,
    "type": "ddl",
    "prompt": "Tạo cơ sở dữ liệu tên “QLDT” bao gồm các quan hệ như bảng thuộc tính (xem tab Lược đồ). Khai báo đầy đủ khóa chính (PRIMARY KEY) và khóa ngoại (FOREIGN KEY) giữa các bảng.",
    "hint": "Tạo KHOABM trước -> GIANGVIEN, SINHVIEN, HOCPHAN -> LOPHOCPHAN -> KETQUAHP. Bảng KETQUAHP có khóa chính phức hợp: PRIMARY KEY (MaLHP, MaSV).",
    "solution": DDL_SQL.strip(),
}

EXAMS_QLDT = [
    {
        "id": "qldt_501",
        "code": "ĐỀ 501",
        "title": "Quản lý đào tạo & thi cử — Đề 501",
        "subtitle": "Bộ đề chuẩn form QLGV UIT (Trigger đa bảng & Truy vấn)",
        "db_key": "qldt",
        "duration_minutes": 75,
        "questions": [
            dict(_CAU_1_QLDT),
            {
                "id": "2.1",
                "label": "Câu 2.1",
                "points": 0.5,
                "type": "check",
                "prompt": "Ngày kết thúc lớp học phần (DenNgay) phải lớn hơn ngày bắt đầu lớp học phần (TuNgay).",
                "hint": "Dùng ALTER TABLE LOPHOCPHAN ADD CONSTRAINT ... CHECK (DenNgay > TuNgay).",
                "target_table": "LOPHOCPHAN",
                "solution": "ALTER TABLE LOPHOCPHAN\nADD CONSTRAINT CK_LHP_NGAY CHECK (DenNgay > TuNgay);",
                "valid_tests": [
                    {
                        "desc": "Hợp lệ DenNgay > TuNgay",
                        "sql": "INSERT INTO LOPHOCPHAN VALUES ('LHP91', 'HP001', 'GV002', 2, 2024, '2025-01-10', '2025-01-11', 0)",
                    },
                    {
                        "desc": "Hợp lệ khoảng cách 3 tháng",
                        "sql": "INSERT INTO LOPHOCPHAN VALUES ('LHP92', 'HP004', 'GV004', 2, 2024, '2025-01-10', '2025-04-10', 0)",
                    },
                ],
                "invalid_tests": [
                    {
                        "desc": "Biên bằng nhau (DenNgay = TuNgay) phải bị chặn",
                        "sql": "INSERT INTO LOPHOCPHAN VALUES ('LHP93', 'HP001', 'GV002', 2, 2024, '2025-01-10', '2025-01-10', 0)",
                    },
                    {
                        "desc": "DenNgay < TuNgay phải bị chặn",
                        "sql": "UPDATE LOPHOCPHAN SET DenNgay = '2024-08-01' WHERE MaLHP = 'LHP01'",
                    },
                ],
            },
            {
                "id": "2.2",
                "label": "Câu 2.2",
                "points": 1.0,
                "type": "trigger",
                "prompt": "Giảng viên được phân công giảng dạy một lớp học phần phải thuộc đúng khoa (MaKhoa) phụ trách học phần đó. Hãy viết trigger trên LOPHOCPHAN cho thao tác thêm và sửa.",
                "hint": "Gắn Trigger ON LOPHOCPHAN FOR INSERT, UPDATE. JOIN 3 bảng inserted i -> GIANGVIEN gv -> HOCPHAN hp, kiểm tra WHERE gv.MaKhoa <> hp.MaKhoa -> RAISERROR & ROLLBACK TRANSACTION.",
                "target_table": "LOPHOCPHAN",
                "expected_event": "INSERT",
                "expected_events": ["INSERT", "UPDATE"],
                "mode": "validate_only",
                "solution": (
                    "CREATE TRIGGER TRG_LHP_CUNGKHOA\n"
                    "ON LOPHOCPHAN\n"
                    "FOR INSERT, UPDATE\n"
                    "AS\n"
                    "BEGIN\n"
                    "    IF EXISTS (\n"
                    "        SELECT 1\n"
                    "        FROM inserted i\n"
                    "        JOIN GIANGVIEN gv ON i.MaGV = gv.MaGV\n"
                    "        JOIN HOCPHAN hp ON i.MaHP = hp.MaHP\n"
                    "        WHERE gv.MaKhoa <> hp.MaKhoa\n"
                    "    )\n"
                    "    BEGIN\n"
                    "        RAISERROR(N'Lỗi: Giảng viên dạy lớp học phần phải thuộc cùng khoa với học phần.', 16, 1)\n"
                    "        ROLLBACK TRANSACTION\n"
                    "    END\n"
                    "END;"
                ),
                "validation_cases": [
                    {
                        "desc": "Thêm lớp cùng khoa (HP001 KHMT - GV002 KHMT) phải hợp lệ",
                        "sql": "INSERT INTO LOPHOCPHAN VALUES ('LHP91', 'HP001', 'GV002', 2, 2024, '2025-01-10', '2025-04-15', 0)",
                        "should_succeed": True,
                    },
                    {
                        "desc": "Thêm lớp khác khoa (HP001 KHMT - GV003 HTTT) phải bị chặn & ROLLBACK",
                        "sql": "INSERT INTO LOPHOCPHAN VALUES ('LHP92', 'HP001', 'GV003', 2, 2024, '2025-01-10', '2025-04-15', 0)",
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM LOPHOCPHAN WHERE MaLHP = 'LHP92'",
                        "expected": 0,
                    },
                    {
                        "desc": "Thêm nhiều dòng cùng khoa hợp lệ",
                        "sql": "INSERT INTO LOPHOCPHAN VALUES ('LHP93', 'HP004', 'GV004', 2, 2024, '2025-01-10', '2025-04-15', 0), ('LHP94', 'HP005', 'GV005', 3, 2024, '2025-05-01', '2025-07-01', 0)",
                        "should_succeed": True,
                    },
                    {
                        "desc": "Thêm nhiều dòng có 1 dòng khác khoa phải bị chặn toàn bộ",
                        "sql": "INSERT INTO LOPHOCPHAN VALUES ('LHP95', 'HP004', 'GV004', 2, 2024, '2025-01-10', '2025-04-15', 0), ('LHP96', 'HP007', 'GV001', 2, 2024, '2025-01-10', '2025-04-15', 0)",
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM LOPHOCPHAN WHERE MaLHP IN ('LHP95', 'LHP96')",
                        "expected": 0,
                    },
                    {
                        "desc": "Sửa giảng viên (UPDATE) sang khoa khác phải bị chặn",
                        "sql": "UPDATE LOPHOCPHAN SET MaGV = 'GV003' WHERE MaLHP = 'LHP01'",
                        "should_succeed": False,
                        "verify_sql": "SELECT MaGV FROM LOPHOCPHAN WHERE MaLHP = 'LHP01'",
                        "expected": "GV001",
                    },
                ],
            },
            {
                "id": "2.3",
                "label": "Câu 2.3",
                "points": 1.0,
                "type": "trigger",
                "difficulty": "hard",
                "prompt": "Ngày thi (NgayThi) trong kết quả học phần phải lớn hơn hoặc bằng ngày kết thúc lớp học phần (DenNgay) tương ứng. Hãy viết trigger trên KETQUAHP cho thao tác thêm và sửa.",
                "hint": "Gắn Trigger ON KETQUAHP FOR INSERT, UPDATE. JOIN inserted i với LOPHOCPHAN lhp ON i.MaLHP = lhp.MaLHP WHERE i.NgayThi < lhp.DenNgay -> RAISERROR & ROLLBACK TRANSACTION.",
                "target_table": "KETQUAHP",
                "expected_event": "INSERT",
                "expected_events": ["INSERT", "UPDATE"],
                "mode": "validate_only",
                "solution": (
                    "CREATE TRIGGER TRG_KQHP_NGAYTHI\n"
                    "ON KETQUAHP\n"
                    "FOR INSERT, UPDATE\n"
                    "AS\n"
                    "BEGIN\n"
                    "    IF EXISTS (\n"
                    "        SELECT 1\n"
                    "        FROM inserted i\n"
                    "        JOIN LOPHOCPHAN lhp ON i.MaLHP = lhp.MaLHP\n"
                    "        WHERE i.NgayThi < lhp.DenNgay\n"
                    "    )\n"
                    "    BEGIN\n"
                    "        RAISERROR(N'Lỗi: Ngày thi phải lớn hơn hoặc bằng ngày kết thúc lớp học phần.', 16, 1)\n"
                    "        ROLLBACK TRANSACTION\n"
                    "    END\n"
                    "END;"
                ),
                "validation_cases": [
                    {
                        "desc": "Biên hợp lệ NgayThi = DenNgay (LHP01 kết thúc 2024-11-30)",
                        "sql": "INSERT INTO KETQUAHP VALUES ('LHP01', 'SV004', '2024-11-30', 7.0, N'Đạt')",
                        "should_succeed": True,
                    },
                    {
                        "desc": "NgayThi < DenNgay (2024-11-29 < 2024-11-30) phải bị chặn & ROLLBACK",
                        "sql": "INSERT INTO KETQUAHP VALUES ('LHP01', 'SV005', '2024-11-29', 7.0, N'Đạt')",
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM KETQUAHP WHERE MaLHP = 'LHP01' AND MaSV = 'SV005'",
                        "expected": 0,
                    },
                    {
                        "desc": "Thêm nhiều dòng hợp lệ (LHP06 DenNgay = 2025-04-20)",
                        "sql": "INSERT INTO KETQUAHP VALUES ('LHP06', 'SV001', '2025-04-20', 8.0, N'Đạt'), ('LHP06', 'SV002', '2025-04-25', 7.5, N'Đạt')",
                        "should_succeed": True,
                    },
                    {
                        "desc": "Thêm nhiều dòng có 1 dòng NgayThi < DenNgay phải bị chặn toàn bộ",
                        "sql": "INSERT INTO KETQUAHP VALUES ('LHP06', 'SV003', '2025-04-21', 8.0, N'Đạt'), ('LHP06', 'SV004', '2025-04-19', 7.0, N'Đạt')",
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM KETQUAHP WHERE MaLHP = 'LHP06' AND MaSV IN ('SV003', 'SV004')",
                        "expected": 0,
                    },
                    {
                        "desc": "Sửa NgayThi (UPDATE) về trước DenNgay phải bị chặn",
                        "sql": "UPDATE KETQUAHP SET NgayThi = '2024-11-25' WHERE MaLHP = 'LHP01' AND MaSV = 'SV001'",
                        "should_succeed": False,
                        "verify_sql": "SELECT NgayThi FROM KETQUAHP WHERE MaLHP = 'LHP01' AND MaSV = 'SV001'",
                        "expected": "2024-12-05",
                    },
                ],
            },
            {
                "id": "3.1",
                "label": "Câu 3.1",
                "points": 1.0,
                "type": "select",
                "prompt": "Liệt kê các giảng viên có học vị ‘Tiến sĩ’ (MaGV, HoTenGV) cùng thông tin các học phần (MaHP, TenHP) mà giảng viên đó giảng dạy trong năm học 2024 (không trùng lặp).",
                "hint": "JOIN GIANGVIEN -> LOPHOCPHAN -> HOCPHAN, lọc gv.HocVi = N'Tiến sĩ' AND lhp.NamHoc = 2024, nhớ DISTINCT.",
                "solution": (
                    "SELECT DISTINCT gv.MaGV, gv.HoTenGV, hp.MaHP, hp.TenHP\n"
                    "FROM GIANGVIEN gv\n"
                    "JOIN LOPHOCPHAN lhp ON gv.MaGV = lhp.MaGV\n"
                    "JOIN HOCPHAN hp ON lhp.MaHP = hp.MaHP\n"
                    "WHERE gv.HocVi = N'Tiến sĩ'\n"
                    "  AND lhp.NamHoc = 2024;"
                ),
            },
            {
                "id": "3.2",
                "label": "Câu 3.2",
                "points": 1.0,
                "type": "select",
                "prompt": "Tìm các sinh viên (MaSV, HoTenSV) đã thi đạt (DiemThi >= 5) cả hai học phần có tên ‘Cơ sở dữ liệu’ và ‘Cấu trúc dữ liệu’.",
                "hint": "Dùng INTERSECT giữa 2 tập sinh viên thi đạt (DiemThi >= 5) từng học phần (JOIN SINHVIEN -> KETQUAHP -> LOPHOCPHAN -> HOCPHAN).",
                "solution": (
                    "SELECT sv.MaSV, sv.HoTenSV\n"
                    "FROM SINHVIEN sv\n"
                    "JOIN KETQUAHP kq ON sv.MaSV = kq.MaSV\n"
                    "JOIN LOPHOCPHAN lhp ON kq.MaLHP = lhp.MaLHP\n"
                    "JOIN HOCPHAN hp ON lhp.MaHP = hp.MaHP\n"
                    "WHERE kq.DiemThi >= 5 AND hp.TenHP = N'Cơ sở dữ liệu'\n"
                    "INTERSECT\n"
                    "SELECT sv.MaSV, sv.HoTenSV\n"
                    "FROM SINHVIEN sv\n"
                    "JOIN KETQUAHP kq ON sv.MaSV = kq.MaSV\n"
                    "JOIN LOPHOCPHAN lhp ON kq.MaLHP = lhp.MaLHP\n"
                    "JOIN HOCPHAN hp ON lhp.MaHP = hp.MaHP\n"
                    "WHERE kq.DiemThi >= 5 AND hp.TenHP = N'Cấu trúc dữ liệu';"
                ),
            },
            {
                "id": "3.3",
                "label": "Câu 3.3",
                "points": 1.0,
                "type": "select",
                "difficulty": "hard",
                "prompt": "Tìm các sinh viên (MaSV, HoTenSV) đã thi đạt (DiemThi >= 5) tất cả các học phần thuộc khoa ‘Khoa học máy tính’.",
                "hint": "Phép chia! Lọc kq.DiemThi >= 5 AND k.TenKhoa = N'Khoa học máy tính', GROUP BY sv.MaSV, sv.HoTenSV HAVING COUNT(DISTINCT hp.MaHP) = (SELECT COUNT(*) FROM HOCPHAN hp2 JOIN KHOABM k2 ... WHERE k2.TenKhoa = N'Khoa học máy tính').",
                "solution": (
                    "SELECT sv.MaSV, sv.HoTenSV\n"
                    "FROM SINHVIEN sv\n"
                    "JOIN KETQUAHP kq ON sv.MaSV = kq.MaSV\n"
                    "JOIN LOPHOCPHAN lhp ON kq.MaLHP = lhp.MaLHP\n"
                    "JOIN HOCPHAN hp ON lhp.MaHP = hp.MaHP\n"
                    "JOIN KHOABM k ON hp.MaKhoa = k.MaKhoa\n"
                    "WHERE kq.DiemThi >= 5\n"
                    "  AND k.TenKhoa = N'Khoa học máy tính'\n"
                    "GROUP BY sv.MaSV, sv.HoTenSV\n"
                    "HAVING COUNT(DISTINCT hp.MaHP) = (\n"
                    "    SELECT COUNT(*)\n"
                    "    FROM HOCPHAN hp2\n"
                    "    JOIN KHOABM k2 ON hp2.MaKhoa = k2.MaKhoa\n"
                    "    WHERE k2.TenKhoa = N'Khoa học máy tính'\n"
                    ");"
                ),
            },
            {
                "id": "3.4",
                "label": "Câu 3.4",
                "points": 1.0,
                "type": "select",
                "prompt": "Với mỗi sinh viên, hãy cho biết tổng số tín chỉ của các học phần mà sinh viên đó đã thi đạt (DiemThi >= 5) (kể cả sinh viên chưa đạt học phần nào). Thông tin hiển thị: MaSV, HoTenSV, TongTC.",
                "hint": "Dùng LEFT JOIN từ SINHVIEN sang bảng con gồm các học phần đã thi đạt (DiemThi >= 5, dùng DISTINCT (MaSV, MaHP, SoTC) phòng thi nhiều lần) rồi ISNULL(SUM(t.SoTC), 0).",
                "solution": (
                    "SELECT sv.MaSV, sv.HoTenSV, ISNULL(SUM(t.SoTC), 0) AS TongTC\n"
                    "FROM SINHVIEN sv\n"
                    "LEFT JOIN (\n"
                    "    SELECT DISTINCT kq.MaSV, hp.MaHP, hp.SoTC\n"
                    "    FROM KETQUAHP kq\n"
                    "    JOIN LOPHOCPHAN lhp ON kq.MaLHP = lhp.MaLHP\n"
                    "    JOIN HOCPHAN hp ON lhp.MaHP = hp.MaHP\n"
                    "    WHERE kq.DiemThi >= 5\n"
                    ") t ON sv.MaSV = t.MaSV\n"
                    "GROUP BY sv.MaSV, sv.HoTenSV;"
                ),
            },
            {
                "id": "3.5",
                "label": "Câu 3.5",
                "points": 1.0,
                "type": "select",
                "difficulty": "hard",
                "prompt": "Với mỗi học phần đã có sinh viên dự thi, hãy tìm sinh viên đạt điểm thi cao nhất của học phần đó (liệt kê tất cả nếu đồng điểm). Thông tin hiển thị: MaHP, TenHP, MaSV, HoTenSV, DiemThi.",
                "hint": "Dạng Max-per-group! Dùng CTE (hoặc subquery) lấy bảng (MaHP, TenHP, MaSV, HoTenSV, DiemThi) rồi lọc DiemThi >= ALL (cùng MaHP) hoặc RANK() OVER (PARTITION BY MaHP ORDER BY DiemThi DESC) = 1.",
                "solution": (
                    "WITH DiemHP AS (\n"
                    "    SELECT hp.MaHP, hp.TenHP, sv.MaSV, sv.HoTenSV, kq.DiemThi\n"
                    "    FROM KETQUAHP kq\n"
                    "    JOIN LOPHOCPHAN lhp ON kq.MaLHP = lhp.MaLHP\n"
                    "    JOIN HOCPHAN hp ON lhp.MaHP = hp.MaHP\n"
                    "    JOIN SINHVIEN sv ON kq.MaSV = sv.MaSV\n"
                    ")\n"
                    "SELECT MaHP, TenHP, MaSV, HoTenSV, DiemThi\n"
                    "FROM DiemHP d1\n"
                    "WHERE DiemThi >= ALL (\n"
                    "    SELECT d2.DiemThi\n"
                    "    FROM DiemHP d2\n"
                    "    WHERE d2.MaHP = d1.MaHP\n"
                    ");"
                ),
            },
        ],
    },
    {
        "id": "qldt_502",
        "code": "ĐỀ 502",
        "title": "Quản lý đào tạo & thi cử — Đề 502",
        "subtitle": "Bộ đề Chặn điểm Nâng cao (3-Event Trigger & Subquery Tương quan)",
        "db_key": "qldt",
        "duration_minutes": 75,
        "questions": [
            dict(_CAU_1_QLDT),
            {
                "id": "2.1",
                "label": "Câu 2.1",
                "points": 0.5,
                "type": "check",
                "prompt": "Điểm thi kết thúc học phần (DiemThi) có giá trị từ 0 đến 10.",
                "hint": "Dùng ALTER TABLE KETQUAHP ADD CONSTRAINT ... CHECK (DiemThi BETWEEN 0 AND 10).",
                "target_table": "KETQUAHP",
                "solution": "ALTER TABLE KETQUAHP\nADD CONSTRAINT CK_KQHP_DIEM CHECK (DiemThi BETWEEN 0 AND 10);",
                "valid_tests": [
                    {
                        "desc": "Biên dưới hợp lệ (DiemThi = 0)",
                        "sql": "UPDATE KETQUAHP SET DiemThi = 0 WHERE MaLHP = 'LHP01' AND MaSV = 'SV001'",
                    },
                    {
                        "desc": "Biên trên hợp lệ (DiemThi = 10)",
                        "sql": "UPDATE KETQUAHP SET DiemThi = 10 WHERE MaLHP = 'LHP01' AND MaSV = 'SV002'",
                    },
                ],
                "invalid_tests": [
                    {
                        "desc": "Điểm âm (-0.5) phải bị chặn",
                        "sql": "UPDATE KETQUAHP SET DiemThi = -0.5 WHERE MaLHP = 'LHP01' AND MaSV = 'SV001'",
                    },
                    {
                        "desc": "Điểm lớn hơn 10 (10.5) phải bị chặn",
                        "sql": "UPDATE KETQUAHP SET DiemThi = 10.5 WHERE MaLHP = 'LHP01' AND MaSV = 'SV002'",
                    },
                ],
            },
            {
                "id": "2.2",
                "label": "Câu 2.2",
                "points": 1.0,
                "type": "trigger",
                "difficulty": "hard",
                "prompt": "Sĩ số (SiSo) của một lớp học phần phải luôn bằng đúng số lượng sinh viên có trong KETQUAHP của lớp học phần đó. Hãy viết trigger trên KETQUAHP để tự động đồng bộ SiSo cho cả 3 thao tác thêm, sửa, xóa (INSERT, UPDATE, DELETE).",
                "hint": "Gắn Trigger ON KETQUAHP FOR INSERT, UPDATE, DELETE. Cập nhật LOPHOCPHAN.SiSo = (SELECT COUNT(*) FROM KETQUAHP WHERE MaLHP = LOPHOCPHAN.MaLHP) cho cả tập MaLHP từ inserted UNION deleted (để khi UPDATE chuyển SV sang lớp khác vẫn cập nhật cả lớp cũ lẫn lớp mới!).",
                "target_table": "KETQUAHP",
                "expected_event": "INSERT",
                "expected_events": ["INSERT", "UPDATE", "DELETE"],
                "mode": "aggregate_sync",
                "solution": (
                    "CREATE TRIGGER TRG_KETQUAHP_SISO\n"
                    "ON KETQUAHP\n"
                    "FOR INSERT, UPDATE, DELETE\n"
                    "AS\n"
                    "BEGIN\n"
                    "    UPDATE lhp\n"
                    "    SET lhp.SiSo = (\n"
                    "        SELECT COUNT(*)\n"
                    "        FROM KETQUAHP kq\n"
                    "        WHERE kq.MaLHP = lhp.MaLHP\n"
                    "    )\n"
                    "    FROM LOPHOCPHAN lhp\n"
                    "    WHERE lhp.MaLHP IN (\n"
                    "        SELECT MaLHP FROM inserted\n"
                    "        UNION\n"
                    "        SELECT MaLHP FROM deleted\n"
                    "    );\n"
                    "END;"
                ),
                "aggregate_tests": [
                    {
                        "desc": "INSERT nhiều sinh viên vào nhiều lớp (LHP06 và LHP05)",
                        "sql": "INSERT INTO KETQUAHP VALUES ('LHP06', 'SV001', '2025-04-21', 8.0, N'Đạt'), ('LHP05', 'SV006', '2025-04-21', 7.0, N'Đạt')",
                        "expectations": [
                            {
                                "verify_sql": "SELECT SiSo FROM LOPHOCPHAN WHERE MaLHP = 'LHP06'",
                                "expected": 1,
                                "label": "SiSo của LHP06 phải tăng từ 0 lên 1",
                            },
                            {
                                "verify_sql": "SELECT SiSo FROM LOPHOCPHAN WHERE MaLHP = 'LHP05'",
                                "expected": 2,
                                "label": "SiSo của LHP05 phải tăng từ 1 lên 2",
                            },
                        ],
                    },
                    {
                        "desc": "UPDATE chuyển sinh viên SV006 từ LHP05 sang LHP06 (phải cập nhật CẢ 2 lớp)",
                        "sql": "UPDATE KETQUAHP SET MaLHP = 'LHP06' WHERE MaLHP = 'LHP05' AND MaSV = 'SV006'",
                        "expectations": [
                            {
                                "verify_sql": "SELECT SiSo FROM LOPHOCPHAN WHERE MaLHP = 'LHP05'",
                                "expected": 1,
                                "label": "SiSo lớp cũ LHP05 phải giảm từ 2 xuống 1",
                            },
                            {
                                "verify_sql": "SELECT SiSo FROM LOPHOCPHAN WHERE MaLHP = 'LHP06'",
                                "expected": 2,
                                "label": "SiSo lớp mới LHP06 phải tăng từ 1 lên 2",
                            },
                        ],
                    },
                    {
                        "desc": "DELETE toàn bộ sinh viên khỏi LHP06 -> SiSo phải về 0",
                        "sql": "DELETE FROM KETQUAHP WHERE MaLHP = 'LHP06'",
                        "expectations": [
                            {
                                "verify_sql": "SELECT SiSo FROM LOPHOCPHAN WHERE MaLHP = 'LHP06'",
                                "expected": 0,
                                "label": "SiSo của LHP06 sau khi xóa hết phải bằng 0",
                            }
                        ],
                    },
                ],
            },
            {
                "id": "2.3",
                "label": "Câu 2.3",
                "points": 1.0,
                "type": "trigger",
                "difficulty": "hard",
                "prompt": "Trong cùng một học kỳ và năm học (HocKy, NamHoc), mỗi giảng viên chỉ được phân công giảng dạy tối đa 2 lớp học phần. Hãy viết trigger trên LOPHOCPHAN cho thao tác thêm và sửa để kiểm tra ràng buộc trên.",
                "hint": "Gắn Trigger ON LOPHOCPHAN FOR INSERT, UPDATE. Đếm số lớp trong LOPHOCPHAN theo (MaGV, HocKy, NamHoc) cho các bộ (MaGV, HocKy, NamHoc) xuất hiện trong inserted -> nếu HAVING COUNT(*) > 2 thì RAISERROR & ROLLBACK TRANSACTION.",
                "target_table": "LOPHOCPHAN",
                "expected_event": "INSERT",
                "expected_events": ["INSERT", "UPDATE"],
                "mode": "validate_only",
                "solution": (
                    "CREATE TRIGGER TRG_LHP_MAX2\n"
                    "ON LOPHOCPHAN\n"
                    "FOR INSERT, UPDATE\n"
                    "AS\n"
                    "BEGIN\n"
                    "    IF EXISTS (\n"
                    "        SELECT lhp.MaGV, lhp.HocKy, lhp.NamHoc\n"
                    "        FROM LOPHOCPHAN lhp\n"
                    "        JOIN (\n"
                    "            SELECT DISTINCT MaGV, HocKy, NamHoc\n"
                    "            FROM inserted\n"
                    "        ) i ON lhp.MaGV = i.MaGV\n"
                    "           AND lhp.HocKy = i.HocKy\n"
                    "           AND lhp.NamHoc = i.NamHoc\n"
                    "        GROUP BY lhp.MaGV, lhp.HocKy, lhp.NamHoc\n"
                    "        HAVING COUNT(*) > 2\n"
                    "    )\n"
                    "    BEGIN\n"
                    "        RAISERROR(N'Lỗi: Mỗi giảng viên chỉ được dạy tối đa 2 lớp học phần trong 1 học kỳ.', 16, 1)\n"
                    "        ROLLBACK TRANSACTION\n"
                    "    END\n"
                    "END;"
                ),
                "validation_cases": [
                    {
                        "desc": "GV003 đang dạy 1 lớp ở HK1-2024 -> thêm lớp thứ 2 phải hợp lệ",
                        "sql": "INSERT INTO LOPHOCPHAN VALUES ('LHP91', 'HP003', 'GV003', 1, 2024, '2024-09-05', '2024-12-05', 0)",
                        "should_succeed": True,
                    },
                    {
                        "desc": "GV001 đã đủ 2 lớp ở HK1-2024 -> thêm lớp thứ 3 cùng HK1-2024 phải bị chặn",
                        "sql": "INSERT INTO LOPHOCPHAN VALUES ('LHP92', 'HP001', 'GV001', 1, 2024, '2024-09-05', '2024-12-05', 0)",
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM LOPHOCPHAN WHERE MaLHP = 'LHP92'",
                        "expected": 0,
                    },
                    {
                        "desc": "GV001 dạy thêm lớp ở học kỳ khác (HK2-2024) phải hợp lệ",
                        "sql": "INSERT INTO LOPHOCPHAN VALUES ('LHP93', 'HP001', 'GV001', 2, 2024, '2025-01-10', '2025-04-15', 0)",
                        "should_succeed": True,
                    },
                    {
                        "desc": "Thêm 2 lớp cùng lúc đẩy GV004 từ 1 lên 3 lớp ở HK1-2024 phải bị chặn",
                        "sql": "INSERT INTO LOPHOCPHAN VALUES ('LHP94', 'HP004', 'GV004', 1, 2024, '2024-09-10', '2024-12-01', 0), ('LHP95', 'HP004', 'GV004', 1, 2024, '2024-09-10', '2024-12-01', 0)",
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM LOPHOCPHAN WHERE MaLHP IN ('LHP94', 'LHP95')",
                        "expected": 0,
                    },
                    {
                        "desc": "Nhiều giảng viên trong 1 INSERT (GV004 hợp lệ, GV001 vượt 2) phải bị chặn toàn bộ",
                        "sql": "INSERT INTO LOPHOCPHAN VALUES ('LHP96', 'HP004', 'GV004', 1, 2024, '2024-09-10', '2024-12-01', 0), ('LHP97', 'HP001', 'GV001', 1, 2024, '2024-09-05', '2024-12-05', 0)",
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM LOPHOCPHAN WHERE MaLHP IN ('LHP96', 'LHP97')",
                        "expected": 0,
                    },
                    {
                        "desc": "UPDATE đổi giảng viên của LHP91 sang GV001 (đẩy GV001 lên 3 lớp) phải bị chặn",
                        "sql": "UPDATE LOPHOCPHAN SET MaGV = 'GV001' WHERE MaLHP = 'LHP91'",
                        "should_succeed": False,
                        "verify_sql": "SELECT MaGV FROM LOPHOCPHAN WHERE MaLHP = 'LHP91'",
                        "expected": "GV003",
                    },
                ],
            },
            {
                "id": "3.1",
                "label": "Câu 3.1",
                "points": 1.0,
                "type": "select",
                "prompt": "Liệt kê thông tin các sinh viên thuộc khoa ‘Khoa học máy tính’ (MaSV, HoTenSV) cùng tên học phần (TenHP) và điểm thi (DiemThi) của những lần thi dưới 5.0 điểm.",
                "hint": "JOIN SINHVIEN -> KHOABM -> KETQUAHP -> LOPHOCPHAN -> HOCPHAN, lọc k.TenKhoa = N'Khoa học máy tính' AND kq.DiemThi < 5.",
                "solution": (
                    "SELECT sv.MaSV, sv.HoTenSV, hp.TenHP, kq.DiemThi\n"
                    "FROM SINHVIEN sv\n"
                    "JOIN KHOABM k ON sv.MaKhoa = k.MaKhoa\n"
                    "JOIN KETQUAHP kq ON sv.MaSV = kq.MaSV\n"
                    "JOIN LOPHOCPHAN lhp ON kq.MaLHP = lhp.MaLHP\n"
                    "JOIN HOCPHAN hp ON lhp.MaHP = hp.MaHP\n"
                    "WHERE k.TenKhoa = N'Khoa học máy tính'\n"
                    "  AND kq.DiemThi < 5;"
                ),
            },
            {
                "id": "3.2",
                "label": "Câu 3.2",
                "points": 1.0,
                "type": "select",
                "difficulty": "hard",
                "prompt": "Tìm các sinh viên (MaSV, HoTenSV) đã dự thi ít nhất 1 lớp học phần và TẤT CẢ các lần thi của sinh viên đó đều đạt (DiemThi >= 5, tức chưa từng thi rớt môn nào).",
                "hint": "Dạng Exclusivity ('TẤT CẢ đều đạt'): dùng EXISTS có thi ít nhất 1 lần VÀ NOT EXISTS lần thi nào có DiemThi < 5 (hoặc GROUP BY ... HAVING MIN(DiemThi) >= 5).",
                "solution": (
                    "SELECT sv.MaSV, sv.HoTenSV\n"
                    "FROM SINHVIEN sv\n"
                    "JOIN KETQUAHP kq ON sv.MaSV = kq.MaSV\n"
                    "GROUP BY sv.MaSV, sv.HoTenSV\n"
                    "HAVING MIN(kq.DiemThi) >= 5;"
                ),
            },
            {
                "id": "3.3",
                "label": "Câu 3.3",
                "points": 1.0,
                "type": "select",
                "difficulty": "hard",
                "prompt": "Tìm các giảng viên (MaGV, HoTenGV) đã giảng dạy tất cả các học phần từ 4 tín chỉ trở lên thuộc chính khoa của giảng viên đó.",
                "hint": "Phép chia có tập chia thay đổi theo từng giảng viên (Correlated Division)! Lọc hp.MaKhoa = gv.MaKhoa AND hp.SoTC >= 4 rồi HAVING COUNT(DISTINCT hp.MaHP) = (SELECT COUNT(*) FROM HOCPHAN hp2 WHERE hp2.MaKhoa = gv.MaKhoa AND hp2.SoTC >= 4).",
                "solution": (
                    "SELECT gv.MaGV, gv.HoTenGV\n"
                    "FROM GIANGVIEN gv\n"
                    "JOIN LOPHOCPHAN lhp ON gv.MaGV = lhp.MaGV\n"
                    "JOIN HOCPHAN hp ON lhp.MaHP = hp.MaHP\n"
                    "WHERE hp.MaKhoa = gv.MaKhoa\n"
                    "  AND hp.SoTC >= 4\n"
                    "GROUP BY gv.MaGV, gv.HoTenGV, gv.MaKhoa\n"
                    "HAVING COUNT(DISTINCT hp.MaHP) = (\n"
                    "    SELECT COUNT(*)\n"
                    "    FROM HOCPHAN hp2\n"
                    "    WHERE hp2.MaKhoa = gv.MaKhoa\n"
                    "      AND hp2.SoTC >= 4\n"
                    ");"
                ),
            },
            {
                "id": "3.4",
                "label": "Câu 3.4",
                "points": 1.0,
                "type": "select",
                "prompt": "Với mỗi khoa, hãy cho biết số lượng giảng viên có mức lương từ 20,000,000 VNĐ trở lên (kể cả khoa có 0 giảng viên thỏa điều kiện). Thông tin hiển thị: MaKhoa, TenKhoa, SoLuongGV.",
                "hint": "Dùng LEFT JOIN KHOABM -> GIANGVIEN đặt điều kiện gv.MucLuong >= 20000000 trong ON (KHÔNG đặt ở WHERE) và COUNT(gv.MaGV).",
                "solution": (
                    "SELECT k.MaKhoa, k.TenKhoa, COUNT(gv.MaGV) AS SoLuongGV\n"
                    "FROM KHOABM k\n"
                    "LEFT JOIN GIANGVIEN gv\n"
                    "    ON k.MaKhoa = gv.MaKhoa\n"
                    "   AND gv.MucLuong >= 20000000\n"
                    "GROUP BY k.MaKhoa, k.TenKhoa;"
                ),
            },
            {
                "id": "3.5",
                "label": "Câu 3.5",
                "points": 1.0,
                "type": "select",
                "difficulty": "hard",
                "prompt": "Tìm các sinh viên (MaSV, HoTenSV, MaKhoa) có điểm trung bình các môn đã thi cao hơn hẳn điểm trung bình chung tất cả các lượt thi của sinh viên thuộc chính khoa của mình.",
                "hint": "Subquery tương quan theo MaKhoa! GROUP BY sv.MaSV, sv.HoTenSV, sv.MaKhoa rồi HAVING AVG(kq.DiemThi) > (SELECT AVG(kq2.DiemThi) FROM KETQUAHP kq2 JOIN SINHVIEN sv2 ON kq2.MaSV = sv2.MaSV WHERE sv2.MaKhoa = sv.MaKhoa).",
                "solution": (
                    "SELECT sv.MaSV, sv.HoTenSV, sv.MaKhoa\n"
                    "FROM SINHVIEN sv\n"
                    "JOIN KETQUAHP kq ON sv.MaSV = kq.MaSV\n"
                    "GROUP BY sv.MaSV, sv.HoTenSV, sv.MaKhoa\n"
                    "HAVING AVG(kq.DiemThi) > (\n"
                    "    SELECT AVG(kq2.DiemThi)\n"
                    "    FROM KETQUAHP kq2\n"
                    "    JOIN SINHVIEN sv2 ON kq2.MaSV = sv2.MaSV\n"
                    "    WHERE sv2.MaKhoa = sv.MaKhoa\n"
                    ");"
                ),
            },
        ],
    },
]
