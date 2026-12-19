"""Exams 401 and 402 for UIT_PRACTICE_QLTV (Trigger & Advanced Query Set)."""

from datasets.qltv import DDL_SQL

_CAU_1_QLTV = {
    "id": "1",
    "label": "Câu 1",
    "points": 2.5,
    "type": "ddl",
    "prompt": "Tạo cơ sở dữ liệu tên “QLTV” bao gồm các quan hệ như bảng thuộc tính (xem tab Lược đồ). Khai báo đầy đủ khóa chính (PRIMARY KEY) và khóa ngoại (FOREIGN KEY) giữa các bảng.",
    "hint": "Tạo bảng cha trước, bảng con sau (DOCGIA, TACGIA, NHANVIENTV -> DAUSACH -> PHIEUMUON -> CHITIETPM). Bảng CHITIETPM có khóa chính phức hợp: PRIMARY KEY (MaPM, MaSach).",
    "solution": DDL_SQL.strip(),
}

EXAMS_QLTV = [
    {
        "id": "qltv_401",
        "code": "ĐỀ 401",
        "title": "Quản lý thư viện — Đề 401",
        "subtitle": "Bộ đề nâng cao Trigger ràng buộc & Câu chặn điểm",
        "db_key": "qltv",
        "duration_minutes": 75,
        "questions": [
            dict(_CAU_1_QLTV),
            {
                "id": "2.1",
                "label": "Câu 2.1",
                "points": 0.5,
                "type": "check",
                "prompt": "Hạn trả sách (HanTra) của phiếu mượn phải lớn hơn hoặc bằng ngày mượn (NgayMuon).",
                "hint": "CHECK so sánh 2 cột cùng bảng: ALTER TABLE PHIEUMUON ADD CONSTRAINT ... CHECK (HanTra >= NgayMuon).",
                "target_table": "PHIEUMUON",
                "solution": "ALTER TABLE PHIEUMUON\nADD CONSTRAINT CK_PM_HANTRA CHECK (HanTra >= NgayMuon);",
                "valid_tests": [
                    {
                        "desc": "Biên hợp lệ HanTra = NgayMuon",
                        "sql": "INSERT INTO PHIEUMUON VALUES ('PM901', 'DG001', 'NV001', '2024-12-01', '2024-12-01', 0)",
                    },
                    {
                        "desc": "Biên hợp lệ HanTra > NgayMuon",
                        "sql": "INSERT INTO PHIEUMUON VALUES ('PM902', 'DG001', 'NV001', '2024-12-01', '2024-12-10', 0)",
                    },
                ],
                "invalid_tests": [
                    {
                        "desc": "Thêm HanTra < NgayMuon phải bị chặn",
                        "sql": "INSERT INTO PHIEUMUON VALUES ('PM903', 'DG001', 'NV001', '2024-12-10', '2024-12-05', 0)",
                    },
                    {
                        "desc": "Sửa HanTra < NgayMuon phải bị chặn",
                        "sql": "UPDATE PHIEUMUON SET HanTra = '2024-01-01' WHERE MaPM = 'PM001'",
                    },
                ],
            },
            {
                "id": "2.2",
                "label": "Câu 2.2",
                "points": 1.0,
                "type": "trigger",
                "prompt": "Ngày mượn sách (NgayMuon) của phiếu mượn phải lớn hơn hoặc bằng ngày lập thẻ (NgayLapThe) của độc giả đó, đồng thời thẻ độc giả phải đang ở trạng thái ‘Hoạt động’. Hãy viết trigger để tạo ràng buộc trên cho thao tác thêm và sửa trên PHIEUMUON.",
                "hint": "Gắn Trigger ON PHIEUMUON FOR INSERT, UPDATE. JOIN inserted i với DOCGIA dg ON i.MaDG = dg.MaDG, kiểm tra IF EXISTS (... WHERE i.NgayMuon < dg.NgayLapThe OR dg.TrangThaiThe <> N'Hoạt động') thì RAISERROR và ROLLBACK TRANSACTION.",
                "target_table": "PHIEUMUON",
                "expected_event": "INSERT",
                "expected_events": ["INSERT", "UPDATE"],
                "mode": "validate_only",
                "solution": (
                    "CREATE TRIGGER TRG_PHIEUMUON_DOCGIA\n"
                    "ON PHIEUMUON\n"
                    "FOR INSERT, UPDATE\n"
                    "AS\n"
                    "BEGIN\n"
                    "    IF EXISTS (\n"
                    "        SELECT 1\n"
                    "        FROM inserted i\n"
                    "        JOIN DOCGIA dg ON i.MaDG = dg.MaDG\n"
                    "        WHERE i.NgayMuon < dg.NgayLapThe\n"
                    "           OR dg.TrangThaiThe <> N'Hoạt động'\n"
                    "    )\n"
                    "    BEGIN\n"
                    "        RAISERROR(N'Lỗi: NgayMuon < NgayLapThe hoặc thẻ độc giả đang bị khóa.', 16, 1)\n"
                    "        ROLLBACK TRANSACTION\n"
                    "    END\n"
                    "END;"
                ),
                "validation_cases": [
                    {
                        "desc": "Thêm phiếu hợp lệ (thẻ Hoạt động, NgayMuon >= NgayLapThe)",
                        "sql": "INSERT INTO PHIEUMUON VALUES ('PM901', 'DG001', 'NV001', '2024-12-01', '2024-12-15', 0)",
                        "should_succeed": True,
                    },
                    {
                        "desc": "Thêm phiếu có NgayMuon < NgayLapThe phải bị chặn & ROLLBACK",
                        "sql": "INSERT INTO PHIEUMUON VALUES ('PM902', 'DG002', 'NV001', '2024-01-05', '2024-01-20', 0)",
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM PHIEUMUON WHERE MaPM = 'PM902'",
                        "expected": 0,
                    },
                    {
                        "desc": "Thêm phiếu cho độc giả thẻ 'Bị khóa' (DG006) phải bị chặn",
                        "sql": "INSERT INTO PHIEUMUON VALUES ('PM903', 'DG006', 'NV001', '2024-12-01', '2024-12-15', 0)",
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM PHIEUMUON WHERE MaPM = 'PM903'",
                        "expected": 0,
                    },
                    {
                        "desc": "Thêm nhiều dòng hợp lệ (gồm biên NgayMuon = NgayLapThe)",
                        "sql": "INSERT INTO PHIEUMUON VALUES ('PM904', 'DG001', 'NV001', '2024-12-01', '2024-12-10', 0), ('PM905', 'DG005', 'NV002', '2024-03-01', '2024-03-10', 0)",
                        "should_succeed": True,
                    },
                    {
                        "desc": "Thêm nhiều dòng có dòng cuối vi phạm thẻ khóa phải bị chặn toàn bộ",
                        "sql": "INSERT INTO PHIEUMUON VALUES ('PM906', 'DG001', 'NV001', '2024-12-01', '2024-12-10', 0), ('PM907', 'DG006', 'NV001', '2024-12-01', '2024-12-10', 0)",
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM PHIEUMUON WHERE MaPM IN ('PM906', 'PM907')",
                        "expected": 0,
                    },
                    {
                        "desc": "Thêm nhiều dòng có dòng đầu sai NgayMuon phải bị chặn toàn bộ",
                        "sql": "INSERT INTO PHIEUMUON VALUES ('PM908', 'DG004', 'NV001', '2024-01-15', '2024-01-30', 0), ('PM909', 'DG001', 'NV001', '2024-12-01', '2024-12-10', 0)",
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM PHIEUMUON WHERE MaPM IN ('PM908', 'PM909')",
                        "expected": 0,
                    },
                    {
                        "desc": "Sửa phiếu (UPDATE) sang độc giả bị khóa phải bị chặn",
                        "sql": "UPDATE PHIEUMUON SET MaDG = 'DG006' WHERE MaPM = 'PM001'",
                        "should_succeed": False,
                        "verify_sql": "SELECT MaDG FROM PHIEUMUON WHERE MaPM = 'PM001'",
                        "expected": "DG001",
                    },
                ],
            },
            {
                "id": "2.3",
                "label": "Câu 2.3",
                "points": 1.0,
                "type": "trigger",
                "difficulty": "hard",
                "prompt": "Mỗi độc giả tại cùng một thời điểm chỉ được giữ tối đa 3 cuốn sách chưa trả (NgayTra IS NULL). Hãy viết trigger trên bảng CHITIETPM cho thao tác thêm và sửa để bảo đảm ràng buộc trên.",
                "hint": "Gắn Trigger ON CHITIETPM FOR INSERT, UPDATE. Đếm tổng số dòng NgayTra IS NULL trong CHITIETPM JOIN PHIEUMUON cho các MaDG bị tác động (GROUP BY pm.MaDG HAVING COUNT(*) > 3) -> RAISERROR & ROLLBACK TRANSACTION. Tuyệt đối không dùng DECLARE @MaDG!",
                "target_table": "CHITIETPM",
                "expected_event": "INSERT",
                "expected_events": ["INSERT", "UPDATE"],
                "mode": "validate_only",
                "solution": (
                    "CREATE TRIGGER TRG_CHITIETPM_QUOTA3\n"
                    "ON CHITIETPM\n"
                    "FOR INSERT, UPDATE\n"
                    "AS\n"
                    "BEGIN\n"
                    "    IF EXISTS (\n"
                    "        SELECT pm.MaDG\n"
                    "        FROM CHITIETPM ct\n"
                    "        JOIN PHIEUMUON pm ON ct.MaPM = pm.MaPM\n"
                    "        WHERE ct.NgayTra IS NULL\n"
                    "          AND pm.MaDG IN (\n"
                    "              SELECT pm2.MaDG\n"
                    "              FROM inserted i\n"
                    "              JOIN PHIEUMUON pm2 ON i.MaPM = pm2.MaPM\n"
                    "          )\n"
                    "        GROUP BY pm.MaDG\n"
                    "        HAVING COUNT(*) > 3\n"
                    "    )\n"
                    "    BEGIN\n"
                    "        RAISERROR(N'Lỗi: Mỗi độc giả chỉ được giữ tối đa 3 cuốn sách chưa trả.', 16, 1)\n"
                    "        ROLLBACK TRANSACTION\n"
                    "    END\n"
                    "END;"
                ),
                "validation_cases": [
                    {
                        "desc": "Độc giả DG004 đang mượn 2 cuốn -> thêm cuốn thứ 3 (chưa trả) phải hợp lệ",
                        "sql": "INSERT INTO CHITIETPM VALUES ('PM007', 'S0005', NULL, 0, N'Đang mượn')",
                        "should_succeed": True,
                    },
                    {
                        "desc": "DG004 đã có 3 cuốn -> thêm cuốn thứ 4 (chưa trả) phải bị chặn & ROLLBACK",
                        "sql": "INSERT INTO CHITIETPM VALUES ('PM007', 'S0006', NULL, 0, N'Đang mượn')",
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM CHITIETPM WHERE MaPM = 'PM007' AND NgayTra IS NULL",
                        "expected": 3,
                    },
                    {
                        "desc": "Trả 1 cuốn (UPDATE NgayTra IS NOT NULL) đưa DG004 về 2 cuốn phải hợp lệ",
                        "sql": "UPDATE CHITIETPM SET NgayTra = '2024-12-10', TinhTrangTra = N'Đúng hạn' WHERE MaPM = 'PM007' AND MaSach = 'S0005'",
                        "should_succeed": True,
                    },
                    {
                        "desc": "Thêm 2 cuốn cùng lúc làm DG004 vượt quá 3 cuốn (2 -> 4) phải bị chặn",
                        "sql": "INSERT INTO CHITIETPM VALUES ('PM007', 'S0001', NULL, 0, N'Đang mượn'), ('PM007', 'S0002', NULL, 0, N'Đang mượn')",
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM CHITIETPM WHERE MaPM = 'PM007' AND NgayTra IS NULL",
                        "expected": 2,
                    },
                    {
                        "desc": "Nhiều độc giả cùng 1 INSERT (DG004 vượt 3 ở đầu, DG001 hợp lệ ở cuối) phải bị chặn",
                        "sql": "INSERT INTO CHITIETPM VALUES ('PM007', 'S0001', NULL, 0, N'Đang mượn'), ('PM007', 'S0002', NULL, 0, N'Đang mượn'), ('PM002', 'S0004', NULL, 0, N'Đang mượn')",
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM CHITIETPM WHERE MaPM = 'PM002' AND MaSach = 'S0004'",
                        "expected": 0,
                    },
                    {
                        "desc": "Nhiều độc giả cùng 1 INSERT (DG001 hợp lệ ở đầu, DG004 vượt 3 ở cuối) phải bị chặn",
                        "sql": "INSERT INTO CHITIETPM VALUES ('PM002', 'S0004', NULL, 0, N'Đang mượn'), ('PM007', 'S0001', NULL, 0, N'Đang mượn'), ('PM007', 'S0002', NULL, 0, N'Đang mượn')",
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM CHITIETPM WHERE MaPM = 'PM002' AND MaSach = 'S0004'",
                        "expected": 0,
                    },
                    {
                        "desc": "DG004 mượn lại đủ 3 cuốn rồi UPDATE 1 dòng cũ thành NgayTra = NULL (3 -> 4) phải bị chặn",
                        "sql": (
                            "INSERT INTO CHITIETPM VALUES ('PM007', 'S0001', NULL, 0, N'Đang mượn');\n"
                            "UPDATE CHITIETPM SET NgayTra = NULL, TinhTrangTra = N'Đang mượn' WHERE MaPM = 'PM006' AND MaSach = 'S0006';"
                        ),
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM CHITIETPM WHERE MaPM = 'PM006' AND MaSach = 'S0006' AND NgayTra IS NULL",
                        "expected": 0,
                    },
                ],
            },
            {
                "id": "3.1",
                "label": "Câu 3.1",
                "points": 1.0,
                "type": "select",
                "prompt": "Liệt kê thông tin các độc giả (MaDG, HoTenDG) và đầu sách (MaSach, TenSach) có ngày trả thực tế vượt quá hạn trả (NgayTra > HanTra) trong các phiếu mượn năm 2024.",
                "hint": "JOIN DOCGIA -> PHIEUMUON -> CHITIETPM -> DAUSACH, lọc YEAR(pm.NgayMuon) = 2024 AND ct.NgayTra > pm.HanTra.",
                "solution": (
                    "SELECT dg.MaDG, dg.HoTenDG, ds.MaSach, ds.TenSach\n"
                    "FROM DOCGIA dg\n"
                    "JOIN PHIEUMUON pm ON dg.MaDG = pm.MaDG\n"
                    "JOIN CHITIETPM ct ON pm.MaPM = ct.MaPM\n"
                    "JOIN DAUSACH ds ON ct.MaSach = ds.MaSach\n"
                    "WHERE YEAR(pm.NgayMuon) = 2024\n"
                    "  AND ct.NgayTra > pm.HanTra;"
                ),
            },
            {
                "id": "3.2",
                "label": "Câu 3.2",
                "points": 1.0,
                "type": "select",
                "difficulty": "hard",
                "prompt": "Tìm các độc giả (MaDG, HoTenDG) đã mượn sách trong năm 2024 và CHỈ mượn các đầu sách thuộc thể loại ‘Công nghệ thông tin’ (không mượn bất kỳ thể loại nào khác trong năm 2024).",
                "hint": "Dạng 'CHỈ mượn ...' (Exclusivity): dùng NOT EXISTS loại những độc giả có bất kỳ phiếu mượn năm 2024 nào với ds.TheLoai <> N'Công nghệ thông tin' (hoặc dùng EXCEPT), nhớ thêm DISTINCT.",
                "solution": (
                    "SELECT DISTINCT dg.MaDG, dg.HoTenDG\n"
                    "FROM DOCGIA dg\n"
                    "JOIN PHIEUMUON pm ON dg.MaDG = pm.MaDG\n"
                    "WHERE YEAR(pm.NgayMuon) = 2024\n"
                    "  AND NOT EXISTS (\n"
                    "      SELECT 1\n"
                    "      FROM PHIEUMUON pm2\n"
                    "      JOIN CHITIETPM ct2 ON pm2.MaPM = ct2.MaPM\n"
                    "      JOIN DAUSACH ds2 ON ct2.MaSach = ds2.MaSach\n"
                    "      WHERE pm2.MaDG = dg.MaDG\n"
                    "        AND YEAR(pm2.NgayMuon) = 2024\n"
                    "        AND ds2.TheLoai <> N'Công nghệ thông tin'\n"
                    "  );"
                ),
            },
            {
                "id": "3.3",
                "label": "Câu 3.3",
                "points": 1.0,
                "type": "select",
                "prompt": "Tìm các độc giả (MaDG, HoTenDG) đã mượn tất cả các đầu sách của tác giả ‘Nguyễn Nhật Ánh’ trong năm 2024.",
                "hint": "Phép chia! JOIN DOCGIA -> PHIEUMUON -> CHITIETPM -> DAUSACH -> TACGIA, lọc YEAR(pm.NgayMuon) = 2024 AND tg.HoTenTG = N'Nguyễn Nhật Ánh', GROUP BY dg.MaDG, dg.HoTenDG HAVING COUNT(DISTINCT ds.MaSach) = (SELECT COUNT(*) FROM DAUSACH JOIN TACGIA ...).",
                "solution": (
                    "SELECT dg.MaDG, dg.HoTenDG\n"
                    "FROM DOCGIA dg\n"
                    "JOIN PHIEUMUON pm ON dg.MaDG = pm.MaDG\n"
                    "JOIN CHITIETPM ct ON pm.MaPM = ct.MaPM\n"
                    "JOIN DAUSACH ds ON ct.MaSach = ds.MaSach\n"
                    "JOIN TACGIA tg ON ds.MaTG = tg.MaTG\n"
                    "WHERE YEAR(pm.NgayMuon) = 2024\n"
                    "  AND tg.HoTenTG = N'Nguyễn Nhật Ánh'\n"
                    "GROUP BY dg.MaDG, dg.HoTenDG\n"
                    "HAVING COUNT(DISTINCT ds.MaSach) = (\n"
                    "    SELECT COUNT(*)\n"
                    "    FROM DAUSACH ds2\n"
                    "    JOIN TACGIA tg2 ON ds2.MaTG = tg2.MaTG\n"
                    "    WHERE tg2.HoTenTG = N'Nguyễn Nhật Ánh'\n"
                    ");"
                ),
            },
            {
                "id": "3.4",
                "label": "Câu 3.4",
                "points": 1.0,
                "type": "select",
                "prompt": "Với mỗi đầu sách, hãy cho biết số lượt mượn và tổng tiền phạt phát sinh trong năm 2024 (kể cả đầu sách chưa từng được mượn). Thông tin hiển thị: MaSach, TenSach, SoLuotMuon, TongTienPhat.",
                "hint": "Dùng LEFT JOIN từ DAUSACH sang bảng con (lọc YEAR(pm.NgayMuon) = 2024), COUNT(t.MaPM) và ISNULL(SUM(t.TienPhat), 0) để không bị NULL khi 0 lượt!",
                "solution": (
                    "SELECT ds.MaSach,\n"
                    "       ds.TenSach,\n"
                    "       COUNT(t.MaPM) AS SoLuotMuon,\n"
                    "       ISNULL(SUM(t.TienPhat), 0) AS TongTienPhat\n"
                    "FROM DAUSACH ds\n"
                    "LEFT JOIN (\n"
                    "    SELECT ct.MaSach, pm.MaPM, ct.TienPhat\n"
                    "    FROM CHITIETPM ct\n"
                    "    JOIN PHIEUMUON pm ON ct.MaPM = pm.MaPM\n"
                    "    WHERE YEAR(pm.NgayMuon) = 2024\n"
                    ") t ON ds.MaSach = t.MaSach\n"
                    "GROUP BY ds.MaSach, ds.TenSach;"
                ),
            },
            {
                "id": "3.5",
                "label": "Câu 3.5",
                "points": 1.0,
                "type": "select",
                "difficulty": "hard",
                "prompt": "Với mỗi thể loại sách có lượt mượn trong năm 2024, hãy tìm các đầu sách có số lượt mượn nhiều nhất trong thể loại đó (liệt kê tất cả nếu đồng hạng). Thông tin hiển thị: TheLoai, MaSach, TenSach, SoLuot.",
                "hint": "Dạng Max-per-group! Gom nhóm đếm số lượt mượn từng sách theo thể loại trong 2024 (dùng CTE hoặc bảng tạm), rồi dùng RANK() OVER (PARTITION BY TheLoai ORDER BY SoLuot DESC) = 1 (hoặc HAVING COUNT(*) >= ALL (... cùng TheLoai)).",
                "solution": (
                    "WITH ThongKeMuon AS (\n"
                    "    SELECT ds.TheLoai, ds.MaSach, ds.TenSach, COUNT(*) AS SoLuot\n"
                    "    FROM DAUSACH ds\n"
                    "    JOIN CHITIETPM ct ON ds.MaSach = ct.MaSach\n"
                    "    JOIN PHIEUMUON pm ON ct.MaPM = pm.MaPM\n"
                    "    WHERE YEAR(pm.NgayMuon) = 2024\n"
                    "    GROUP BY ds.TheLoai, ds.MaSach, ds.TenSach\n"
                    ")\n"
                    "SELECT TheLoai, MaSach, TenSach, SoLuot\n"
                    "FROM ThongKeMuon t1\n"
                    "WHERE SoLuot >= ALL (\n"
                    "    SELECT t2.SoLuot\n"
                    "    FROM ThongKeMuon t2\n"
                    "    WHERE t2.TheLoai = t1.TheLoai\n"
                    ");"
                ),
            },
        ],
    },
    {
        "id": "qltv_402",
        "code": "ĐỀ 402",
        "title": "Quản lý thư viện — Đề 402",
        "subtitle": "Bộ đề nâng cao Trigger tồn kho & Câu chặn điểm",
        "db_key": "qltv",
        "duration_minutes": 75,
        "questions": [
            dict(_CAU_1_QLTV),
            {
                "id": "2.1",
                "label": "Câu 2.1",
                "points": 0.5,
                "type": "check",
                "prompt": "Năm xuất bản của đầu sách có giá trị từ 1900 đến 2025 và số lượng tồn kho phải lớn hơn hoặc bằng 0.",
                "hint": "Dùng ALTER TABLE DAUSACH ADD CONSTRAINT ... CHECK (NamXB BETWEEN 1900 AND 2025 AND SoLuongTon >= 0).",
                "target_table": "DAUSACH",
                "solution": "ALTER TABLE DAUSACH\nADD CONSTRAINT CK_DAUSACH_NAM_TON CHECK (NamXB BETWEEN 1900 AND 2025 AND SoLuongTon >= 0);",
                "valid_tests": [
                    {
                        "desc": "Biên hợp lệ (NamXB = 1900, SoLuongTon = 0)",
                        "sql": "INSERT INTO DAUSACH VALUES ('S901', N'Test Min', N'Văn học', 'TG001', 1900, 0, 50000)",
                    },
                    {
                        "desc": "Biên hợp lệ (NamXB = 2025, SoLuongTon = 10)",
                        "sql": "INSERT INTO DAUSACH VALUES ('S902', N'Test Max', N'Văn học', 'TG001', 2025, 10, 50000)",
                    },
                ],
                "invalid_tests": [
                    {
                        "desc": "NamXB < 1900 (1899) phải bị chặn",
                        "sql": "INSERT INTO DAUSACH VALUES ('S903', N'Test Old', N'Văn học', 'TG001', 1899, 5, 50000)",
                    },
                    {
                        "desc": "SoLuongTon < 0 (-1) phải bị chặn",
                        "sql": "UPDATE DAUSACH SET SoLuongTon = -1 WHERE MaSach = 'S0001'",
                    },
                ],
            },
            {
                "id": "2.2",
                "label": "Câu 2.2",
                "points": 1.0,
                "type": "trigger",
                "prompt": "Ngày trả sách thực tế (NgayTra) của chi tiết phiếu mượn nếu đã được cập nhật (NgayTra IS NOT NULL) thì phải lớn hơn hoặc bằng ngày mượn (NgayMuon) của phiếu mượn đó (cho phép NgayTra IS NULL khi đang mượn). Hãy viết trigger cho thao tác thêm và sửa trên CHITIETPM.",
                "hint": "Gắn Trigger ON CHITIETPM FOR INSERT, UPDATE. JOIN inserted i với PHIEUMUON pm ON i.MaPM = pm.MaPM WHERE i.NgayTra IS NOT NULL AND i.NgayTra < pm.NgayMuon -> RAISERROR & ROLLBACK.",
                "target_table": "CHITIETPM",
                "expected_event": "INSERT",
                "expected_events": ["INSERT", "UPDATE"],
                "mode": "validate_only",
                "solution": (
                    "CREATE TRIGGER TRG_CHITIETPM_NGAYTRA\n"
                    "ON CHITIETPM\n"
                    "FOR INSERT, UPDATE\n"
                    "AS\n"
                    "BEGIN\n"
                    "    IF EXISTS (\n"
                    "        SELECT 1\n"
                    "        FROM inserted i\n"
                    "        JOIN PHIEUMUON pm ON i.MaPM = pm.MaPM\n"
                    "        WHERE i.NgayTra IS NOT NULL\n"
                    "          AND i.NgayTra < pm.NgayMuon\n"
                    "    )\n"
                    "    BEGIN\n"
                    "        RAISERROR(N'Lỗi: Ngày trả thực tế không được nhỏ hơn ngày mượn.', 16, 1)\n"
                    "        ROLLBACK TRANSACTION\n"
                    "    END\n"
                    "END;"
                ),
                "validation_cases": [
                    {
                        "desc": "Thêm sách đang mượn (NgayTra IS NULL) phải hợp lệ",
                        "sql": "INSERT INTO CHITIETPM VALUES ('PM008', 'S0001', NULL, 0, N'Đang mượn')",
                        "should_succeed": True,
                    },
                    {
                        "desc": "Thêm sách có biên NgayTra = NgayMuon phải hợp lệ",
                        "sql": "INSERT INTO CHITIETPM VALUES ('PM008', 'S0002', '2024-08-10', 0, N'Đúng hạn')",
                        "should_succeed": True,
                    },
                    {
                        "desc": "Thêm sách có NgayTra < NgayMuon phải bị chặn & ROLLBACK",
                        "sql": "INSERT INTO CHITIETPM VALUES ('PM008', 'S0003', '2024-08-09', 0, N'Đúng hạn')",
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM CHITIETPM WHERE MaPM = 'PM008' AND MaSach = 'S0003'",
                        "expected": 0,
                    },
                    {
                        "desc": "Thêm nhiều dòng có 1 dòng sai ngày trả phải bị chặn toàn bộ",
                        "sql": "INSERT INTO CHITIETPM VALUES ('PM009', 'S0001', '2024-11-15', 0, N'Đúng hạn'), ('PM009', 'S0002', '2024-11-01', 0, N'Đúng hạn')",
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM CHITIETPM WHERE MaPM = 'PM009' AND MaSach IN ('S0001', 'S0002')",
                        "expected": 0,
                    },
                    {
                        "desc": "Sửa ngày trả (UPDATE) thành nhỏ hơn NgayMuon phải bị chặn",
                        "sql": "UPDATE CHITIETPM SET NgayTra = '2024-11-30' WHERE MaPM = 'PM007' AND MaSach = 'S0003'",
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM CHITIETPM WHERE MaPM = 'PM007' AND MaSach = 'S0003' AND NgayTra IS NULL",
                        "expected": 1,
                    },
                ],
            },
            {
                "id": "2.3",
                "label": "Câu 2.3",
                "points": 1.0,
                "type": "trigger",
                "difficulty": "hard",
                "prompt": "Khi thêm chi tiết phiếu mượn mới mà sách đang mượn (NgayTra IS NULL), phải tự động giảm SoLuongTon của đầu sách tương ứng đi đúng số lượng được mượn (1 bản cho mỗi dòng chi tiết). Nếu số lượng tồn kho không đủ (SoLuongTon < 0) thì báo lỗi và hủy giao dịch (ROLLBACK TRANSACTION).",
                "hint": "Gắn Trigger ON CHITIETPM FOR INSERT. Gom nhóm COUNT(*) theo MaSach trên bảng inserted (chỉ các dòng WHERE NgayTra IS NULL) để trừ đúng khi cùng 1 lệnh thêm nhiều phiếu mượn cùng một mã sách! Sau đó kiểm tra IF EXISTS (... ds.SoLuongTon < 0) -> RAISERROR & ROLLBACK.",
                "target_table": "CHITIETPM",
                "expected_event": "INSERT",
                "mode": "aggregate_sync",
                "solution": (
                    "CREATE TRIGGER TRG_CHITIETPM_GIAMTON\n"
                    "ON CHITIETPM\n"
                    "FOR INSERT\n"
                    "AS\n"
                    "BEGIN\n"
                    "    UPDATE ds\n"
                    "    SET ds.SoLuongTon = ds.SoLuongTon - t.SoMuon\n"
                    "    FROM DAUSACH ds\n"
                    "    JOIN (\n"
                    "        SELECT MaSach, COUNT(*) AS SoMuon\n"
                    "        FROM inserted\n"
                    "        WHERE NgayTra IS NULL\n"
                    "        GROUP BY MaSach\n"
                    "    ) t ON ds.MaSach = t.MaSach;\n"
                    "\n"
                    "    IF EXISTS (\n"
                    "        SELECT 1\n"
                    "        FROM DAUSACH ds\n"
                    "        JOIN inserted i ON ds.MaSach = i.MaSach\n"
                    "        WHERE ds.SoLuongTon < 0\n"
                    "    )\n"
                    "    BEGIN\n"
                    "        RAISERROR(N'Lỗi: Số lượng tồn kho của đầu sách không đủ.', 16, 1)\n"
                    "        ROLLBACK TRANSACTION\n"
                    "    END\n"
                    "END;"
                ),
                "aggregate_tests": [
                    {
                        "desc": "Thêm 1 chi tiết đang mượn (S0001 tồn 5 -> giảm còn 4)",
                        "sql": "INSERT INTO CHITIETPM VALUES ('PM008', 'S0001', NULL, 0, N'Đang mượn')",
                        "expectations": [
                            {
                                "verify_sql": "SELECT SoLuongTon FROM DAUSACH WHERE MaSach = 'S0001'",
                                "expected": 4,
                                "label": "SoLuongTon của S0001 phải giảm từ 5 xuống 4",
                            }
                        ],
                    },
                    {
                        "desc": "Thêm 2 dòng cùng mượn 1 mã sách S0005 trong 1 lệnh (tồn 5 -> giảm 2 còn 3)",
                        "sql": "INSERT INTO CHITIETPM VALUES ('PM008', 'S0005', NULL, 0, N'Đang mượn'), ('PM009', 'S0005', NULL, 0, N'Đang mượn')",
                        "expectations": [
                            {
                                "verify_sql": "SELECT SoLuongTon FROM DAUSACH WHERE MaSach = 'S0005'",
                                "expected": 3,
                                "label": "SoLuongTon của S0005 phải giảm đủ 2 cuốn từ 5 xuống 3",
                            }
                        ],
                    },
                    {
                        "desc": "Thêm chi tiết đã trả (NgayTra IS NOT NULL) -> không làm giảm SoLuongTon",
                        "sql": "INSERT INTO CHITIETPM VALUES ('PM009', 'S0002', '2024-11-20', 0, N'Đúng hạn')",
                        "expectations": [
                            {
                                "verify_sql": "SELECT SoLuongTon FROM DAUSACH WHERE MaSach = 'S0002'",
                                "expected": 4,
                                "label": "Sách nhập lịch sử đã trả thì SoLuongTon của S0002 giữ nguyên 4",
                            }
                        ],
                    },
                    {
                        "desc": "Mượn 2 cuốn S0006 khi kho chỉ còn 1 cuốn phải báo lỗi & ROLLBACK giữ tồn = 1",
                        "sql": "INSERT INTO CHITIETPM VALUES ('PM008', 'S0006', NULL, 0, N'Đang mượn'), ('PM009', 'S0006', NULL, 0, N'Đang mượn')",
                        "should_fail": True,
                        "expectations": [
                            {
                                "verify_sql": "SELECT SoLuongTon FROM DAUSACH WHERE MaSach = 'S0006'",
                                "expected": 1,
                                "label": "SoLuongTon của S0006 phải giữ nguyên 1 sau ROLLBACK",
                            }
                        ],
                    },
                ],
            },
            {
                "id": "3.1",
                "label": "Câu 3.1",
                "points": 1.0,
                "type": "select",
                "prompt": "Liệt kê các nhân viên trực ca ‘Sáng’ (MaNV, HoTenNV) cùng thông tin các độc giả loại ‘Sinh viên’ (MaDG, HoTenDG) đã được nhân viên đó lập phiếu mượn trong năm 2024 (không trùng lặp).",
                "hint": "JOIN NHANVIENTV -> PHIEUMUON -> DOCGIA, lọc CaTruc = N'Sáng', LoaiDG = N'Sinh viên', YEAR(NgayMuon) = 2024 và nhớ DISTINCT.",
                "solution": (
                    "SELECT DISTINCT nv.MaNV, nv.HoTenNV, dg.MaDG, dg.HoTenDG\n"
                    "FROM NHANVIENTV nv\n"
                    "JOIN PHIEUMUON pm ON nv.MaNV = pm.MaNV\n"
                    "JOIN DOCGIA dg ON pm.MaDG = dg.MaDG\n"
                    "WHERE nv.CaTruc = N'Sáng'\n"
                    "  AND dg.LoaiDG = N'Sinh viên'\n"
                    "  AND YEAR(pm.NgayMuon) = 2024;"
                ),
            },
            {
                "id": "3.2",
                "label": "Câu 3.2",
                "points": 1.0,
                "type": "select",
                "prompt": "Liệt kê các độc giả (MaDG, HoTenDG) đã từng mượn sách trong năm 2024 nhưng chưa từng bị phạt quá hạn (tức không có chi tiết mượn nào năm 2024 có TienPhat > 0).",
                "hint": "Tìm độc giả có PHIEUMUON năm 2024 rồi dùng NOT EXISTS kiểm tra không có CHITIETPM năm 2024 nào có TienPhat > 0.",
                "solution": (
                    "SELECT DISTINCT dg.MaDG, dg.HoTenDG\n"
                    "FROM DOCGIA dg\n"
                    "JOIN PHIEUMUON pm ON dg.MaDG = pm.MaDG\n"
                    "WHERE YEAR(pm.NgayMuon) = 2024\n"
                    "  AND NOT EXISTS (\n"
                    "      SELECT 1\n"
                    "      FROM PHIEUMUON pm2\n"
                    "      JOIN CHITIETPM ct2 ON pm2.MaPM = ct2.MaPM\n"
                    "      WHERE pm2.MaDG = dg.MaDG\n"
                    "        AND YEAR(pm2.NgayMuon) = 2024\n"
                    "        AND ct2.TienPhat > 0\n"
                    "  );"
                ),
            },
            {
                "id": "3.3",
                "label": "Câu 3.3",
                "points": 1.0,
                "type": "select",
                "difficulty": "hard",
                "prompt": "Tìm các độc giả khác ‘DG001’ (MaDG, HoTenDG) đã mượn tất cả các đầu sách mà độc giả ‘DG001’ đã từng mượn.",
                "hint": "Phép chia động (tập chia là tập sách của DG001)! Lọc dg.MaDG <> 'DG001' AND ct.MaSach IN (SELECT ct2.MaSach FROM PHIEUMUON pm2 JOIN CHITIETPM ct2 ... WHERE pm2.MaDG = 'DG001'), rồi HAVING COUNT(DISTINCT ct.MaSach) = (SELECT COUNT(DISTINCT ct3.MaSach) ... WHERE pm3.MaDG = 'DG001').",
                "solution": (
                    "SELECT dg.MaDG, dg.HoTenDG\n"
                    "FROM DOCGIA dg\n"
                    "JOIN PHIEUMUON pm ON dg.MaDG = pm.MaDG\n"
                    "JOIN CHITIETPM ct ON pm.MaPM = ct.MaPM\n"
                    "WHERE dg.MaDG <> 'DG001'\n"
                    "  AND ct.MaSach IN (\n"
                    "      SELECT ct2.MaSach\n"
                    "      FROM PHIEUMUON pm2\n"
                    "      JOIN CHITIETPM ct2 ON pm2.MaPM = ct2.MaPM\n"
                    "      WHERE pm2.MaDG = 'DG001'\n"
                    "  )\n"
                    "GROUP BY dg.MaDG, dg.HoTenDG\n"
                    "HAVING COUNT(DISTINCT ct.MaSach) = (\n"
                    "    SELECT COUNT(DISTINCT ct3.MaSach)\n"
                    "    FROM PHIEUMUON pm3\n"
                    "    JOIN CHITIETPM ct3 ON pm3.MaPM = ct3.MaPM\n"
                    "    WHERE pm3.MaDG = 'DG001'\n"
                    ");"
                ),
            },
            {
                "id": "3.4",
                "label": "Câu 3.4",
                "points": 1.0,
                "type": "select",
                "difficulty": "hard",
                "prompt": "Tìm nhân viên thư viện (MaNV, HoTenNV) lập ít phiếu mượn nhất trong năm 2024 (tính cả nhân viên chưa lập phiếu mượn nào).",
                "hint": "Cẩn thận bẫy 0 phiếu! Phải dùng LEFT JOIN từ NHANVIENTV sang PHIEUMUON (đặt YEAR(pm.NgayMuon) = 2024 ở ON), ORDER BY COUNT(pm.MaPM) ASC và TOP 1 WITH TIES!",
                "solution": (
                    "SELECT TOP 1 WITH TIES nv.MaNV, nv.HoTenNV\n"
                    "FROM NHANVIENTV nv\n"
                    "LEFT JOIN PHIEUMUON pm\n"
                    "    ON nv.MaNV = pm.MaNV\n"
                    "   AND YEAR(pm.NgayMuon) = 2024\n"
                    "GROUP BY nv.MaNV, nv.HoTenNV\n"
                    "ORDER BY COUNT(pm.MaPM) ASC;"
                ),
            },
            {
                "id": "3.5",
                "label": "Câu 3.5",
                "points": 1.0,
                "type": "select",
                "difficulty": "hard",
                "prompt": "Tìm các độc giả (MaDG, HoTenDG, TongPhat) có tổng tiền phạt (SUM(TienPhat)) trong năm 2024 lớn hơn mức trung bình tổng tiền phạt của những độc giả có phát sinh tiền phạt (TienPhat > 0) trong năm 2024.",
                "hint": "Gom nhóm tổng tiền phạt từng độc giả có phát sinh phạt trong năm 2024 rồi so sánh HAVING SUM(ct.TienPhat) > (SELECT AVG(t.Tong) FROM (SELECT SUM(ct2.TienPhat) AS Tong ... HAVING SUM(ct2.TienPhat) > 0) t).",
                "solution": (
                    "WITH Phat2024 AS (\n"
                    "    SELECT dg.MaDG, dg.HoTenDG, SUM(ct.TienPhat) AS TongPhat\n"
                    "    FROM DOCGIA dg\n"
                    "    JOIN PHIEUMUON pm ON dg.MaDG = pm.MaDG\n"
                    "    JOIN CHITIETPM ct ON pm.MaPM = ct.MaPM\n"
                    "    WHERE YEAR(pm.NgayMuon) = 2024\n"
                    "    GROUP BY dg.MaDG, dg.HoTenDG\n"
                    "    HAVING SUM(ct.TienPhat) > 0\n"
                    ")\n"
                    "SELECT MaDG, HoTenDG, TongPhat\n"
                    "FROM Phat2024\n"
                    "WHERE TongPhat > (SELECT AVG(TongPhat) FROM Phat2024);"
                ),
            },
        ],
    },
]
