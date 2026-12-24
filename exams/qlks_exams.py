"""Exams 701, 702, and 703 for QLKS (#4_TEST_RS hotel booking practice series)."""

from datasets.qlks import DDL_SQL

_CAU_1_QLKS = {
    "id": "1",
    "label": "Câu 1",
    "points": 3.0,
    "type": "ddl",
    "prompt": (
        "Tạo cơ sở dữ liệu tên “QLKS” bao gồm 6 quan hệ như bảng thuộc tính (xem tab Lược đồ): "
        "PHONG, DICHVU, KHACHHANG, DATPHONG, THANHTOAN, CTDICHVU. "
        "Khai báo đầy đủ khóa chính (lưu ý CTDICHVU có khóa chính gồm 3 cột: MaDatPhong, MaDV, NgaySuDung) "
        "và 5 khóa ngoại (FOREIGN KEY)."
    ),
    "hint": (
        "Tạo bảng cha trước: PHONG, DICHVU, KHACHHANG -> DATPHONG -> THANHTOAN và CTDICHVU. "
        "Với CTDICHVU dùng khóa chính phức hợp: PRIMARY KEY (MaDatPhong, MaDV, NgaySuDung)."
    ),
    "solution": DDL_SQL.strip(),
}

EXAMS_QLKS = [
    {
        "id": "qlks_701",
        "code": "ĐỀ 701",
        "title": "Quản lý đặt phòng khách sạn — Đề 701",
        "subtitle": "Đề test mẫu #4_TEST_RS (CHECK · Trigger · LEFT JOIN · TOP 3 Phép chia)",
        "db_key": "qlks",
        "duration_minutes": 75,
        "questions": [
            dict(_CAU_1_QLKS),
            {
                "id": "2.1",
                "label": "Câu 2.1",
                "points": 0.5,
                "type": "check",
                "prompt": "Tất cả các phòng loại 'Deluxe' phải có giá phòng (GiaPhong) lớn hơn 500,000 VNĐ.",
                "hint": (
                    "Dùng phép kéo theo logic (A -> B tương đương NOT A OR B): "
                    "ALTER TABLE PHONG ADD CONSTRAINT CK_PHONG_DELUXE CHECK (LoaiPhong <> 'Deluxe' OR GiaPhong > 500000)."
                ),
                "target_table": "PHONG",
                "solution": (
                    "ALTER TABLE PHONG\n"
                    "ADD CONSTRAINT CK_PHONG_LoaiPhong_Deluxe\n"
                    "CHECK (LoaiPhong <> 'Deluxe' OR GiaPhong > 500000);"
                ),
                "valid_tests": [
                    {
                        "desc": "Phòng 'Deluxe' giá 500,001 VNĐ (> 500,000) phải hợp lệ",
                        "sql": "INSERT INTO PHONG VALUES ('PH901', 'Deluxe', 500001, N'Trống', 40)",
                    },
                    {
                        "desc": "Phòng loại khác ('Standard') giá 400,000 VNĐ vẫn phải hợp lệ",
                        "sql": "INSERT INTO PHONG VALUES ('PH902', 'Standard', 400000, N'Trống', 28)",
                    },
                ],
                "invalid_tests": [
                    {
                        "desc": "Biên bằng nhau ('Deluxe' giá 500,000 VNĐ) phải bị chặn",
                        "sql": "INSERT INTO PHONG VALUES ('PH903', 'Deluxe', 500000, N'Trống', 40)",
                    },
                    {
                        "desc": "Phòng 'Deluxe' giá 350,000 VNĐ phải bị chặn",
                        "sql": "INSERT INTO PHONG VALUES ('PH904', 'Deluxe', 350000, N'Trống', 36)",
                    },
                ],
            },
            {
                "id": "2.2",
                "label": "Câu 2.2",
                "points": 0.5,
                "type": "check",
                "prompt": "Email của khách hàng (KHACHHANG.Email) không được phép NULL và phải chứa ký tự '@'.",
                "hint": (
                    "Cần kiểm tra đủ cả hai điều kiện: CHECK (Email IS NOT NULL AND Email LIKE '%@%'). "
                    "Nếu quên IS NOT NULL thì giá trị NULL sẽ lọt qua CHECK!"
                ),
                "target_table": "KHACHHANG",
                "solution": (
                    "ALTER TABLE KHACHHANG\n"
                    "ADD CONSTRAINT CK_KHACHHANG_EMAIL\n"
                    "CHECK (Email LIKE '%@%' AND Email IS NOT NULL);"
                ),
                "valid_tests": [
                    {
                        "desc": "INSERT khách hàng có Email hợp lệ 'test@uit.edu.vn'",
                        "sql": (
                            "INSERT INTO KHACHHANG VALUES "
                            "('KH901', N'Test User', '079209999999', '2001-01-01', N'Nam', '0909999999', 'test@uit.edu.vn', N'TP.HCM')"
                        ),
                    },
                    {
                        "desc": "UPDATE Email thành 'khach@gmail.com' phải hợp lệ",
                        "sql": "UPDATE KHACHHANG SET Email = 'khach@gmail.com' WHERE MaKH = 'KH001'",
                    },
                ],
                "invalid_tests": [
                    {
                        "desc": "Email thiếu ký tự '@' ('khongcoacong.com') phải bị chặn",
                        "sql": "UPDATE KHACHHANG SET Email = 'khongcoacong.com' WHERE MaKH = 'KH001'",
                    },
                    {
                        "desc": "Bẫy NULL: cập nhật Email thành NULL phải bị chặn",
                        "sql": "UPDATE KHACHHANG SET Email = NULL WHERE MaKH = 'KH002'",
                    },
                ],
            },
            {
                "id": "2.3",
                "label": "Câu 2.3",
                "points": 1.0,
                "type": "trigger",
                "difficulty": "hard",
                "prompt": (
                    "Ngày sử dụng dịch vụ (NgaySuDung) trong bảng CTDICHVU phải nằm trong khoảng thời gian lưu trú "
                    "từ ngày nhận phòng đến ngày trả phòng của đơn đặt phòng đó (NgayCheckIn <= NgaySuDung <= NgayCheckOut). "
                    "Hãy viết trigger trên CTDICHVU cho thao tác thêm và sửa (INSERT, UPDATE)."
                ),
                "hint": (
                    "Gắn Trigger ON CTDICHVU FOR INSERT, UPDATE. Nối inserted i JOIN DATPHONG dp ON i.MaDatPhong = dp.MaDatPhong. "
                    "Chú ý dấu biên: cho phép đúng ngày check-in và check-out nên điều kiện vi phạm là "
                    "i.NgaySuDung < dp.NgayCheckIn OR i.NgaySuDung > dp.NgayCheckOut (đừng viết <= / >= kẻo chặn oan!)."
                ),
                "target_table": "CTDICHVU",
                "expected_event": "INSERT",
                "expected_events": ["INSERT", "UPDATE"],
                "mode": "validate_only",
                "solution": (
                    "CREATE TRIGGER TRG_CTDICHVU_NGAYSUDUNG\n"
                    "ON CTDICHVU\n"
                    "FOR INSERT, UPDATE\n"
                    "AS\n"
                    "BEGIN\n"
                    "    IF EXISTS (\n"
                    "        SELECT 1\n"
                    "        FROM inserted i\n"
                    "        JOIN DATPHONG dp ON i.MaDatPhong = dp.MaDatPhong\n"
                    "        WHERE i.NgaySuDung < dp.NgayCheckIn\n"
                    "           OR i.NgaySuDung > dp.NgayCheckOut\n"
                    "    )\n"
                    "    BEGIN\n"
                    "        RAISERROR(N'Lỗi: Ngày sử dụng phải nằm trong khoảng [NgayCheckIn, NgayCheckOut].', 16, 1)\n"
                    "        ROLLBACK TRANSACTION\n"
                    "    END\n"
                    "END;"
                ),
                "validation_cases": [
                    {
                        "desc": "Biên dưới hợp lệ: NgaySuDung = NgayCheckIn (DP007: 2025-08-20) phải được lưu",
                        "sql": "INSERT INTO CTDICHVU VALUES ('DP007', 'DV001', '2025-08-20', 1, 500000)",
                        "should_succeed": True,
                    },
                    {
                        "desc": "Biên trên hợp lệ: NgaySuDung = NgayCheckOut (DP007: 2025-08-23) phải được lưu",
                        "sql": "INSERT INTO CTDICHVU VALUES ('DP007', 'DV002', '2025-08-23', 1, 600000)",
                        "should_succeed": True,
                    },
                    {
                        "desc": "Trước NgayCheckIn (DP007: 2025-08-19 < 2025-08-20) phải bị chặn & ROLLBACK",
                        "sql": "INSERT INTO CTDICHVU VALUES ('DP007', 'DV004', '2025-08-19', 1, 150000)",
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM CTDICHVU WHERE MaDatPhong = 'DP007' AND MaDV = 'DV004' AND NgaySuDung = '2025-08-19'",
                        "expected": 0,
                    },
                    {
                        "desc": "Sau NgayCheckOut (DP007: 2025-08-24 > 2025-08-23) phải bị chặn & ROLLBACK",
                        "sql": "INSERT INTO CTDICHVU VALUES ('DP007', 'DV004', '2025-08-24', 1, 150000)",
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM CTDICHVU WHERE MaDatPhong = 'DP007' AND MaDV = 'DV004' AND NgaySuDung = '2025-08-24'",
                        "expected": 0,
                    },
                    {
                        "desc": "INSERT nhiều dòng (1 hợp lệ 2025-09-06 + 1 sai 2025-09-08 trên DP008) phải ROLLBACK cả lô",
                        "sql": (
                            "INSERT INTO CTDICHVU VALUES "
                            "('DP008', 'DV004', '2025-09-06', 1, 150000), "
                            "('DP008', 'DV001', '2025-09-08', 1, 500000)"
                        ),
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM CTDICHVU WHERE MaDatPhong = 'DP008' AND MaDV IN ('DV004', 'DV001')",
                        "expected": 0,
                    },
                    {
                        "desc": "UPDATE sửa NgaySuDung của DP007/DV003 ra ngoài khoảng (2025-08-25) phải bị chặn & ROLLBACK",
                        "sql": "UPDATE CTDICHVU SET NgaySuDung = '2025-08-25' WHERE MaDatPhong = 'DP007' AND MaDV = 'DV003' AND NgaySuDung = '2025-08-21'",
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM CTDICHVU WHERE MaDatPhong = 'DP007' AND MaDV = 'DV003' AND NgaySuDung = '2025-08-21'",
                        "expected": 1,
                    },
                ],
            },
            {
                "id": "3.1",
                "label": "Câu 3.1",
                "points": 1.0,
                "type": "select",
                "prompt": (
                    "Liệt kê các dịch vụ (MaDV, TenDV — loại bỏ trùng lặp) đã được sử dụng trong các đơn đặt phòng "
                    "có trạng thái 'Đã xác nhận', đặt trong 6 tháng đầu năm 2025 (tháng 1 đến tháng 6/2025) "
                    "của những phòng có giá phòng (GiaPhong) lớn hơn 2,000,000 VNĐ."
                ),
                "hint": (
                    "JOIN 4 bảng DICHVU -> CTDICHVU -> DATPHONG -> PHONG, lọc MONTH(dp.NgayDat) BETWEEN 1 AND 6, "
                    "YEAR(dp.NgayDat) = 2025, dp.TrangThai = N'Đã xác nhận' và p.GiaPhong > 2000000; nhớ dùng DISTINCT."
                ),
                "solution": (
                    "SELECT DISTINCT dv.MaDV, dv.TenDV\n"
                    "FROM DICHVU dv\n"
                    "JOIN CTDICHVU ctdv ON dv.MaDV = ctdv.MaDV\n"
                    "JOIN DATPHONG dp ON dp.MaDatPhong = ctdv.MaDatPhong\n"
                    "JOIN PHONG p ON p.MaPH = dp.MaPH\n"
                    "WHERE MONTH(dp.NgayDat) IN (1, 2, 3, 4, 5, 6)\n"
                    "  AND YEAR(dp.NgayDat) = 2025\n"
                    "  AND dp.TrangThai = N'Đã xác nhận'\n"
                    "  AND p.GiaPhong > 2000000;"
                ),
            },
            {
                "id": "3.2",
                "label": "Câu 3.2",
                "points": 1.0,
                "type": "select",
                "prompt": (
                    "Với mỗi phòng trong khách sạn (kể cả phòng chưa có lượt đặt đã thanh toán nào), "
                    "hãy thống kê số lượng khách hàng khác nhau đã đặt phòng trong 6 tháng đầu năm 2025 "
                    "và đã thanh toán (TTThanhToan = N'Đã thanh toán'). Thông tin hiển thị: MaPH, LoaiPhong, SoKhachDat."
                ),
                "hint": (
                    "Dùng LEFT JOIN từ PHONG sang bảng con (DATPHONG JOIN THANHTOAN lọc 'Đã thanh toán' và 6 tháng đầu 2025), "
                    "sau đó dùng COUNT(DISTINCT dpt.MaKH) để tránh đếm trùng khách đặt cùng phòng nhiều lần (như KH001 đặt PH001 2 lần)."
                ),
                "solution": (
                    "SELECT p.MaPH, p.LoaiPhong, COUNT(DISTINCT dpt.MaKH) AS SoKhachDat\n"
                    "FROM PHONG p\n"
                    "LEFT JOIN (\n"
                    "    SELECT dp.MaPH, dp.MaKH\n"
                    "    FROM DATPHONG dp\n"
                    "    JOIN THANHTOAN tt ON dp.MaDatPhong = tt.MaDatPhong\n"
                    "    WHERE tt.TTThanhToan = N'Đã thanh toán'\n"
                    "      AND MONTH(dp.NgayDat) IN (1, 2, 3, 4, 5, 6)\n"
                    "      AND YEAR(dp.NgayDat) = 2025\n"
                    ") dpt ON p.MaPH = dpt.MaPH\n"
                    "GROUP BY p.MaPH, p.LoaiPhong\n"
                    "ORDER BY COUNT(DISTINCT dpt.MaKH) DESC;"
                ),
            },
            {
                "id": "3.3",
                "label": "Câu 3.3",
                "points": 1.0,
                "type": "select",
                "prompt": (
                    "Tìm các đơn đặt phòng (MaDatPhong) thuộc loại phòng 'Deluxe', được đặt trong năm 2025, "
                    "có sử dụng cả hai dịch vụ 'Spa' và 'Massage' ngay trong ngày nhận phòng (NgaySuDung = NgayCheckIn)."
                ),
                "hint": (
                    "Dùng INTERSECT giữa 2 câu SELECT (một bên TenDV = N'Spa', một bên TenDV = N'Massage'), "
                    "đều kiểm tra YEAR(dp.NgayDat) = 2025, ctdv.NgaySuDung = dp.NgayCheckIn và p.LoaiPhong = 'Deluxe'."
                ),
                "solution": (
                    "SELECT dp.MaDatPhong\n"
                    "FROM DATPHONG dp\n"
                    "JOIN CTDICHVU ctdv ON dp.MaDatPhong = ctdv.MaDatPhong\n"
                    "JOIN DICHVU dv ON ctdv.MaDV = dv.MaDV\n"
                    "JOIN PHONG p ON dp.MaPH = p.MaPH\n"
                    "WHERE YEAR(dp.NgayDat) = 2025\n"
                    "  AND ctdv.NgaySuDung = dp.NgayCheckIn\n"
                    "  AND p.LoaiPhong = 'Deluxe'\n"
                    "  AND dv.TenDV = N'Spa'\n"
                    "INTERSECT\n"
                    "SELECT dp.MaDatPhong\n"
                    "FROM DATPHONG dp\n"
                    "JOIN CTDICHVU ctdv ON dp.MaDatPhong = ctdv.MaDatPhong\n"
                    "JOIN DICHVU dv ON ctdv.MaDV = dv.MaDV\n"
                    "JOIN PHONG p ON dp.MaPH = p.MaPH\n"
                    "WHERE YEAR(dp.NgayDat) = 2025\n"
                    "  AND ctdv.NgaySuDung = dp.NgayCheckIn\n"
                    "  AND p.LoaiPhong = 'Deluxe'\n"
                    "  AND dv.TenDV = N'Massage';"
                ),
            },
            {
                "id": "3.4",
                "label": "Câu 3.4",
                "points": 1.0,
                "type": "select",
                "difficulty": "hard",
                "prompt": (
                    "Trong các phòng có diện tích lớn nhất từng được đặt trong quý 3/2025 (tháng 7, 8, 9/2025), "
                    "hãy tìm đơn đặt phòng trong quý 3/2025 có tổng tiền dịch vụ (SUM(ThanhTien)) ít nhất. "
                    "Thông tin hiển thị: MaPH, LoaiPhong, MaDatPhong, TongTienDV."
                ),
                "hint": (
                    "Lọc các phòng đặt quý 3/2025 có p.DienTich >= ALL (diện tích các phòng đặt quý 3/2025) — "
                    "lưu ý PH006 tuy lớn nhất khách sạn (95 m²) nhưng không được đặt trong quý 3/2025! "
                    "Sau đó GROUP BY theo đơn và dùng TOP 1 WITH TIES ... ORDER BY SUM(ctdv.ThanhTien) ASC."
                ),
                "solution": (
                    "SELECT TOP 1 WITH TIES p.MaPH, p.LoaiPhong, dp.MaDatPhong, SUM(ctdv.ThanhTien) AS TongTienDV\n"
                    "FROM PHONG p\n"
                    "JOIN DATPHONG dp ON p.MaPH = dp.MaPH\n"
                    "JOIN CTDICHVU ctdv ON dp.MaDatPhong = ctdv.MaDatPhong\n"
                    "WHERE MONTH(dp.NgayDat) IN (7, 8, 9)\n"
                    "  AND YEAR(dp.NgayDat) = 2025\n"
                    "  AND p.DienTich >= ALL (\n"
                    "      SELECT p2.DienTich\n"
                    "      FROM PHONG p2\n"
                    "      JOIN DATPHONG dp2 ON p2.MaPH = dp2.MaPH\n"
                    "      WHERE MONTH(dp2.NgayDat) IN (7, 8, 9)\n"
                    "        AND YEAR(dp2.NgayDat) = 2025\n"
                    "  )\n"
                    "GROUP BY p.MaPH, p.LoaiPhong, dp.MaDatPhong\n"
                    "ORDER BY SUM(ctdv.ThanhTien) ASC;"
                ),
            },
            {
                "id": "3.5",
                "label": "Câu 3.5",
                "points": 1.0,
                "type": "select",
                "difficulty": "hard",
                "prompt": (
                    "Tìm các dịch vụ (MaDV, TenDV) khác 'Massage' đã được sử dụng trong các đơn đặt phòng "
                    "có trạng thái 'Đã xác nhận' bởi TẤT CẢ 3 phòng đứng đầu (TOP 3) về tổng doanh thu dịch vụ "
                    "(chỉ tính đơn 'Đã xác nhận')."
                ),
                "hint": (
                    "Dạng Phép chia kết hợp TOP 3! Dùng subquery lấy TOP 3 dp2.MaPH có SUM(ctdv2.ThanhTien) cao nhất "
                    "trong các đơn 'Đã xác nhận'. Ở câu ngoài lọc dp.TrangThai = N'Đã xác nhận', dv.TenDV <> N'Massage', "
                    "dp.MaPH IN (...TOP 3...) và HAVING COUNT(DISTINCT dp.MaPH) = 3 (quên DISTINCT sẽ lọt DV004!)."
                ),
                "solution": (
                    "SELECT dv.MaDV, dv.TenDV\n"
                    "FROM DICHVU dv\n"
                    "JOIN CTDICHVU ctdv ON dv.MaDV = ctdv.MaDV\n"
                    "JOIN DATPHONG dp ON ctdv.MaDatPhong = dp.MaDatPhong\n"
                    "WHERE dp.TrangThai = N'Đã xác nhận'\n"
                    "  AND dv.TenDV <> N'Massage'\n"
                    "  AND dp.MaPH IN (\n"
                    "      SELECT TOP 3 dp2.MaPH\n"
                    "      FROM DATPHONG dp2\n"
                    "      JOIN CTDICHVU ctdv2 ON dp2.MaDatPhong = ctdv2.MaDatPhong\n"
                    "      WHERE dp2.TrangThai = N'Đã xác nhận'\n"
                    "      GROUP BY dp2.MaPH\n"
                    "      ORDER BY SUM(ctdv2.ThanhTien) DESC\n"
                    "  )\n"
                    "GROUP BY dv.MaDV, dv.TenDV\n"
                    "HAVING COUNT(DISTINCT dp.MaPH) = 3;"
                ),
            },
        ],
    },
    {
        "id": "qlks_702",
        "code": "ĐỀ 702",
        "title": "Quản lý đặt phòng khách sạn — Đề 702",
        "subtitle": "Bộ đề tương đương #4_TEST_RS (Trigger Thanh toán · EXCEPT · Phép chia lọc ngoài)",
        "db_key": "qlks",
        "duration_minutes": 75,
        "questions": [
            dict(_CAU_1_QLKS),
            {
                "id": "2.1",
                "label": "Câu 2.1",
                "points": 0.5,
                "type": "check",
                "prompt": (
                    "Ngày nhận phòng (NgayCheckIn) phải lớn hơn hoặc bằng ngày đặt phòng (NgayDat), "
                    "và ngày trả phòng (NgayCheckOut) phải lớn hơn ngày nhận phòng (NgayCheckIn)."
                ),
                "hint": "Dùng ALTER TABLE DATPHONG ADD CONSTRAINT ... CHECK (NgayCheckIn >= NgayDat AND NgayCheckOut > NgayCheckIn).",
                "target_table": "DATPHONG",
                "solution": (
                    "ALTER TABLE DATPHONG\n"
                    "ADD CONSTRAINT CK_DP_NGAY\n"
                    "CHECK (NgayCheckIn >= NgayDat AND NgayCheckOut > NgayCheckIn);"
                ),
                "valid_tests": [
                    {
                        "desc": "Biên hợp lệ: NgayCheckIn = NgayDat và NgayCheckOut = NgayCheckIn + 1",
                        "sql": "INSERT INTO DATPHONG VALUES ('DP901', 'KH001', 'PH005', '2025-10-01', '2025-10-01', '2025-10-02', N'Đã xác nhận')",
                    },
                    {
                        "desc": "Hợp lệ thông thường: NgayDat < NgayCheckIn < NgayCheckOut",
                        "sql": "INSERT INTO DATPHONG VALUES ('DP902', 'KH002', 'PH005', '2025-10-01', '2025-10-05', '2025-10-08', N'Đã xác nhận')",
                    },
                ],
                "invalid_tests": [
                    {
                        "desc": "NgayCheckIn < NgayDat phải bị chặn",
                        "sql": "INSERT INTO DATPHONG VALUES ('DP903', 'KH001', 'PH005', '2025-10-10', '2025-10-09', '2025-10-12', N'Đã xác nhận')",
                    },
                    {
                        "desc": "Biên bằng nhau (NgayCheckOut = NgayCheckIn) phải bị chặn",
                        "sql": "INSERT INTO DATPHONG VALUES ('DP904', 'KH001', 'PH005', '2025-10-01', '2025-10-05', '2025-10-05', N'Đã xác nhận')",
                    },
                ],
            },
            {
                "id": "2.2",
                "label": "Câu 2.2",
                "points": 0.5,
                "type": "check",
                "prompt": "Tất cả các phòng loại 'Suite' hoặc 'VIP' phải có diện tích (DienTich) từ 50 m² trở lên.",
                "hint": "Dùng kéo theo logic: CHECK (LoaiPhong NOT IN ('Suite', 'VIP') OR DienTich >= 50).",
                "target_table": "PHONG",
                "solution": (
                    "ALTER TABLE PHONG\n"
                    "ADD CONSTRAINT CK_PHONG_SUITE_VIP_DT\n"
                    "CHECK (LoaiPhong NOT IN ('Suite', 'VIP') OR DienTich >= 50);"
                ),
                "valid_tests": [
                    {
                        "desc": "Biên hợp lệ: phòng 'Suite' diện tích đúng 50 m²",
                        "sql": "INSERT INTO PHONG VALUES ('PH911', 'Suite', 3000000, N'Trống', 50.0)",
                    },
                    {
                        "desc": "Phòng loại khác ('Deluxe') diện tích 35 m² vẫn phải hợp lệ",
                        "sql": "INSERT INTO PHONG VALUES ('PH912', 'Deluxe', 1800000, N'Trống', 35.0)",
                    },
                ],
                "invalid_tests": [
                    {
                        "desc": "Phòng 'Suite' diện tích 49.5 m² (< 50) phải bị chặn",
                        "sql": "INSERT INTO PHONG VALUES ('PH913', 'Suite', 3000000, N'Trống', 49.5)",
                    },
                    {
                        "desc": "Phòng 'VIP' diện tích 45.0 m² (< 50) phải bị chặn",
                        "sql": "INSERT INTO PHONG VALUES ('PH914', 'VIP', 4500000, N'Trống', 45.0)",
                    },
                ],
            },
            {
                "id": "2.3",
                "label": "Câu 2.3",
                "points": 1.0,
                "type": "trigger",
                "difficulty": "hard",
                "prompt": (
                    "Ngày thanh toán (NgayThanhToan) trong bảng THANHTOAN phải lớn hơn hoặc bằng ngày đặt phòng (NgayDat) "
                    "của đơn đặt phòng tương ứng, đồng thời không được phép ghi nhận tình trạng 'Đã thanh toán' "
                    "cho đơn đặt phòng đang ở trạng thái 'Đã hủy'. Hãy viết trigger trên THANHTOAN cho thao tác thêm và sửa (INSERT, UPDATE)."
                ),
                "hint": (
                    "Gắn Trigger ON THANHTOAN FOR INSERT, UPDATE. Nối inserted i JOIN DATPHONG dp ON i.MaDatPhong = dp.MaDatPhong "
                    "và chặn khi i.NgayThanhToan < dp.NgayDat OR (i.TTThanhToan = N'Đã thanh toán' AND dp.TrangThai = N'Đã hủy'). "
                    "Lưu ý: phiếu 'Chưa thanh toán' trên đơn Đã hủy vẫn hợp lệ!"
                ),
                "target_table": "THANHTOAN",
                "expected_event": "INSERT",
                "expected_events": ["INSERT", "UPDATE"],
                "mode": "validate_only",
                "solution": (
                    "CREATE TRIGGER TRG_THANHTOAN_HOPLE\n"
                    "ON THANHTOAN\n"
                    "FOR INSERT, UPDATE\n"
                    "AS\n"
                    "BEGIN\n"
                    "    IF EXISTS (\n"
                    "        SELECT 1\n"
                    "        FROM inserted i\n"
                    "        JOIN DATPHONG dp ON i.MaDatPhong = dp.MaDatPhong\n"
                    "        WHERE i.NgayThanhToan < dp.NgayDat\n"
                    "           OR (i.TTThanhToan = N'Đã thanh toán' AND dp.TrangThai = N'Đã hủy')\n"
                    "    )\n"
                    "    BEGIN\n"
                    "        RAISERROR(N'Lỗi: Ngày thanh toán phải >= NgayDat và không được thanh toán đơn Đã hủy.', 16, 1)\n"
                    "        ROLLBACK TRANSACTION\n"
                    "    END\n"
                    "END;"
                ),
                "validation_cases": [
                    {
                        "desc": "Biên hợp lệ: NgayThanhToan = NgayDat (DP010: 2025-01-18) phải được lưu",
                        "sql": "INSERT INTO THANHTOAN VALUES ('TT901', 'DP010', 4400000, N'Chuyển khoản', N'Chưa thanh toán', '2025-01-18')",
                        "should_succeed": True,
                    },
                    {
                        "desc": "Phiếu 'Chưa thanh toán' trên đơn Đã hủy (DP005, NgayThanhToan >= NgayDat) vẫn phải hợp lệ",
                        "sql": "INSERT INTO THANHTOAN VALUES ('TT902', 'DP005', 1500000, N'Tiền mặt', N'Chưa thanh toán', '2025-02-21')",
                        "should_succeed": True,
                    },
                    {
                        "desc": "NgayThanhToan < NgayDat (DP001: 2025-02-09 < 2025-02-10) phải bị chặn & ROLLBACK",
                        "sql": "INSERT INTO THANHTOAN VALUES ('TT903', 'DP001', 1000000, N'Tiền mặt', N'Đã thanh toán', '2025-02-09')",
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM THANHTOAN WHERE MaThanhToan = 'TT903'",
                        "expected": 0,
                    },
                    {
                        "desc": "Ghi nhận 'Đã thanh toán' cho đơn Đã hủy (DP005) phải bị chặn & ROLLBACK",
                        "sql": "INSERT INTO THANHTOAN VALUES ('TT904', 'DP005', 1500000, N'Chuyển khoản', N'Đã thanh toán', '2025-02-22')",
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM THANHTOAN WHERE MaThanhToan = 'TT904'",
                        "expected": 0,
                    },
                    {
                        "desc": "INSERT nhiều dòng (1 hợp lệ DP008 + 1 vi phạm DP005 'Đã thanh toán') phải ROLLBACK cả lô",
                        "sql": (
                            "INSERT INTO THANHTOAN VALUES "
                            "('TT905', 'DP008', 500000, N'Tiền mặt', N'Đã thanh toán', '2025-09-05'), "
                            "('TT906', 'DP005', 500000, N'Tiền mặt', N'Đã thanh toán', '2025-02-25')"
                        ),
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM THANHTOAN WHERE MaThanhToan IN ('TT905', 'TT906')",
                        "expected": 0,
                    },
                    {
                        "desc": "UPDATE sửa TT001.NgayThanhToan < DP001.NgayDat (2025-02-01) phải bị chặn & ROLLBACK",
                        "sql": "UPDATE THANHTOAN SET NgayThanhToan = '2025-02-01' WHERE MaThanhToan = 'TT001'",
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM THANHTOAN WHERE MaThanhToan = 'TT001' AND NgayThanhToan = '2025-02-18'",
                        "expected": 1,
                    },
                ],
            },
            {
                "id": "3.1",
                "label": "Câu 3.1",
                "points": 1.0,
                "type": "select",
                "prompt": (
                    "Liệt kê các khách hàng (MaKH, HoTen — loại bỏ trùng lặp) đã đặt phòng loại 'Deluxe' hoặc 'Suite' "
                    "trong 6 tháng đầu năm 2025 (tháng 1 đến tháng 6/2025) và đã thanh toán bằng phương thức 'Chuyển khoản' "
                    "(TTThanhToan = N'Đã thanh toán')."
                ),
                "hint": (
                    "JOIN 4 bảng KHACHHANG -> DATPHONG -> PHONG -> THANHTOAN, lọc p.LoaiPhong IN ('Deluxe', 'Suite'), "
                    "MONTH(dp.NgayDat) BETWEEN 1 AND 6, YEAR(dp.NgayDat) = 2025, tt.PTThanhToan = N'Chuyển khoản' và tt.TTThanhToan = N'Đã thanh toán'."
                ),
                "solution": (
                    "SELECT DISTINCT kh.MaKH, kh.HoTen\n"
                    "FROM KHACHHANG kh\n"
                    "JOIN DATPHONG dp ON kh.MaKH = dp.MaKH\n"
                    "JOIN PHONG p ON dp.MaPH = p.MaPH\n"
                    "JOIN THANHTOAN tt ON dp.MaDatPhong = tt.MaDatPhong\n"
                    "WHERE p.LoaiPhong IN ('Deluxe', 'Suite')\n"
                    "  AND MONTH(dp.NgayDat) BETWEEN 1 AND 6\n"
                    "  AND YEAR(dp.NgayDat) = 2025\n"
                    "  AND tt.PTThanhToan = N'Chuyển khoản'\n"
                    "  AND tt.TTThanhToan = N'Đã thanh toán';"
                ),
            },
            {
                "id": "3.2",
                "label": "Câu 3.2",
                "points": 1.0,
                "type": "select",
                "prompt": (
                    "Với mỗi khách hàng hiện có trong hệ thống (kể cả khách hàng chưa thanh toán đơn nào trong khoảng thời gian này), "
                    "hãy tính tổng số tiền đã thanh toán (TongDaTT) cho các đơn đặt phòng trong 6 tháng đầu năm 2025 "
                    "(TTThanhToan = N'Đã thanh toán'). Thông tin hiển thị: MaKH, HoTen, TongDaTT."
                ),
                "hint": (
                    "Gộp DATPHONG JOIN THANHTOAN (lọc 6 tháng đầu 2025 và 'Đã thanh toán') vào bảng con rồi LEFT JOIN từ KHACHHANG, "
                    "sau đó dùng ISNULL(SUM(t.SoTien), 0) AS TongDaTT để KH005 hiện 0 thay vì NULL hoặc bị mất dòng."
                ),
                "solution": (
                    "SELECT kh.MaKH, kh.HoTen, ISNULL(SUM(t.SoTien), 0) AS TongDaTT\n"
                    "FROM KHACHHANG kh\n"
                    "LEFT JOIN (\n"
                    "    SELECT dp.MaKH, tt.SoTien\n"
                    "    FROM DATPHONG dp\n"
                    "    JOIN THANHTOAN tt ON dp.MaDatPhong = tt.MaDatPhong\n"
                    "    WHERE tt.TTThanhToan = N'Đã thanh toán'\n"
                    "      AND MONTH(dp.NgayDat) BETWEEN 1 AND 6\n"
                    "      AND YEAR(dp.NgayDat) = 2025\n"
                    ") t ON kh.MaKH = t.MaKH\n"
                    "GROUP BY kh.MaKH, kh.HoTen;"
                ),
            },
            {
                "id": "3.3",
                "label": "Câu 3.3",
                "points": 1.0,
                "type": "select",
                "prompt": (
                    "Tìm các khách hàng (MaKH, HoTen) đã từng sử dụng dịch vụ 'Spa' trong các đơn đặt phòng 'Đã xác nhận' năm 2025, "
                    "nhưng chưa từng sử dụng dịch vụ 'Đưa đón sân bay' trong các đơn đặt phòng 'Đã xác nhận' năm 2025."
                ),
                "hint": (
                    "Dùng EXCEPT (hoặc NOT EXISTS / NOT IN) giữa 2 tập khách hàng năm 2025 ('Đã xác nhận'): "
                    "tập đã dùng N'Spa' trừ đi tập đã dùng N'Đưa đón sân bay' (đừng viết dv.TenDV <> N'Đưa đón sân bay' kẻo lọt KH002!)."
                ),
                "solution": (
                    "SELECT kh.MaKH, kh.HoTen\n"
                    "FROM KHACHHANG kh\n"
                    "JOIN DATPHONG dp ON kh.MaKH = dp.MaKH\n"
                    "JOIN CTDICHVU ct ON dp.MaDatPhong = ct.MaDatPhong\n"
                    "JOIN DICHVU dv ON ct.MaDV = dv.MaDV\n"
                    "WHERE YEAR(dp.NgayDat) = 2025\n"
                    "  AND dp.TrangThai = N'Đã xác nhận'\n"
                    "  AND dv.TenDV = N'Spa'\n"
                    "EXCEPT\n"
                    "SELECT kh.MaKH, kh.HoTen\n"
                    "FROM KHACHHANG kh\n"
                    "JOIN DATPHONG dp ON kh.MaKH = dp.MaKH\n"
                    "JOIN CTDICHVU ct ON dp.MaDatPhong = ct.MaDatPhong\n"
                    "JOIN DICHVU dv ON ct.MaDV = dv.MaDV\n"
                    "WHERE YEAR(dp.NgayDat) = 2025\n"
                    "  AND dp.TrangThai = N'Đã xác nhận'\n"
                    "  AND dv.TenDV = N'Đưa đón sân bay';"
                ),
            },
            {
                "id": "3.4",
                "label": "Câu 3.4",
                "points": 1.0,
                "type": "select",
                "difficulty": "hard",
                "prompt": (
                    "Trong số các khách hàng có số lần đặt phòng ('Đã xác nhận') trong năm 2025 nhiều nhất, "
                    "hãy tìm khách hàng có tổng tiền sử dụng dịch vụ (SUM(ThanhTien)) trong các đơn 'Đã xác nhận' năm 2025 cao nhất. "
                    "Thông tin hiển thị: MaKH, HoTen, TongTienDV."
                ),
                "hint": (
                    "Bước 1: lấy nhóm khách hàng đồng hạng 1 số lần đặt 'Đã xác nhận' năm 2025 bằng SELECT TOP 1 WITH TIES MaKH ... ORDER BY COUNT(*) DESC "
                    "(nhớ WITH TIES vì có 4 khách cùng đặt 2 đơn!). Bước 2: lọc kh.MaKH IN (...) rồi dùng TOP 1 WITH TIES ... ORDER BY SUM(ct.ThanhTien) DESC."
                ),
                "solution": (
                    "SELECT TOP 1 WITH TIES kh.MaKH, kh.HoTen, SUM(ct.ThanhTien) AS TongTienDV\n"
                    "FROM KHACHHANG kh\n"
                    "JOIN DATPHONG dp ON kh.MaKH = dp.MaKH\n"
                    "JOIN CTDICHVU ct ON dp.MaDatPhong = ct.MaDatPhong\n"
                    "WHERE YEAR(dp.NgayDat) = 2025\n"
                    "  AND dp.TrangThai = N'Đã xác nhận'\n"
                    "  AND kh.MaKH IN (\n"
                    "      SELECT TOP 1 WITH TIES dp2.MaKH\n"
                    "      FROM DATPHONG dp2\n"
                    "      WHERE YEAR(dp2.NgayDat) = 2025\n"
                    "        AND dp2.TrangThai = N'Đã xác nhận'\n"
                    "      GROUP BY dp2.MaKH\n"
                    "      ORDER BY COUNT(dp2.MaDatPhong) DESC\n"
                    "  )\n"
                    "GROUP BY kh.MaKH, kh.HoTen\n"
                    "ORDER BY SUM(ct.ThanhTien) DESC;"
                ),
            },
            {
                "id": "3.5",
                "label": "Câu 3.5",
                "points": 1.0,
                "type": "select",
                "difficulty": "hard",
                "prompt": (
                    "Tìm các phòng (MaPH, LoaiPhong) đã từng sử dụng (trong các đơn đặt phòng 'Đã xác nhận') "
                    "TẤT CẢ các dịch vụ có đơn giá (DonGia) từ 300,000 VNĐ trở lên."
                ),
                "hint": (
                    "Phép chia chuẩn! Bẫy cực mạnh: nhớ lọc dv.DonGia >= 300000 ở CẢ câu ngoài lẫn câu con đếm COUNT(*). "
                    "Nếu quên dv.DonGia >= 300000 ở câu ngoài, PH001 (dùng 4 dịch vụ gồm DV004 giá 150k) sẽ đếm nhầm 4 = 4 rồi lọt kết quả!"
                ),
                "solution": (
                    "SELECT p.MaPH, p.LoaiPhong\n"
                    "FROM PHONG p\n"
                    "JOIN DATPHONG dp ON p.MaPH = dp.MaPH\n"
                    "JOIN CTDICHVU ct ON dp.MaDatPhong = ct.MaDatPhong\n"
                    "JOIN DICHVU dv ON ct.MaDV = dv.MaDV\n"
                    "WHERE dp.TrangThai = N'Đã xác nhận'\n"
                    "  AND dv.DonGia >= 300000\n"
                    "GROUP BY p.MaPH, p.LoaiPhong\n"
                    "HAVING COUNT(DISTINCT dv.MaDV) = (\n"
                    "    SELECT COUNT(*)\n"
                    "    FROM DICHVU\n"
                    "    WHERE DonGia >= 300000\n"
                    ");"
                ),
            },
        ],
    },
    {
        "id": "qlks_703",
        "code": "ĐỀ 703",
        "title": "Quản lý đặt phòng khách sạn — Đề 703",
        "subtitle": "Bộ đề tương đương #4_TEST_RS (Trigger ThanhTien · Max-per-group · TOP 2 Phép chia)",
        "db_key": "qlks",
        "duration_minutes": 75,
        "questions": [
            dict(_CAU_1_QLKS),
            {
                "id": "2.1",
                "label": "Câu 2.1",
                "points": 0.5,
                "type": "check",
                "prompt": (
                    "Phương thức thanh toán (PTThanhToan) trong bảng THANHTOAN chỉ nhận một trong ba giá trị "
                    "'Chuyển khoản', 'Thẻ tín dụng', 'Tiền mặt', đồng thời số tiền thanh toán (SoTien) phải lớn hơn 0."
                ),
                "hint": "Dùng ALTER TABLE THANHTOAN ADD CONSTRAINT ... CHECK (PTThanhToan IN (N'Chuyển khoản', N'Thẻ tín dụng', N'Tiền mặt') AND SoTien > 0).",
                "target_table": "THANHTOAN",
                "solution": (
                    "ALTER TABLE THANHTOAN\n"
                    "ADD CONSTRAINT CK_TT_PT_SOTIEN\n"
                    "CHECK (PTThanhToan IN (N'Chuyển khoản', N'Thẻ tín dụng', N'Tiền mặt') AND SoTien > 0);"
                ),
                "valid_tests": [
                    {
                        "desc": "Hợp lệ N'Tiền mặt' và SoTien = 100,000",
                        "sql": "INSERT INTO THANHTOAN VALUES ('TT911', 'DP001', 100000, N'Tiền mặt', N'Đã thanh toán', '2025-02-18')",
                    },
                    {
                        "desc": "Biên hợp lệ N'Thẻ tín dụng' và SoTien = 1 (> 0)",
                        "sql": "INSERT INTO THANHTOAN VALUES ('TT912', 'DP002', 1, N'Thẻ tín dụng', N'Đã thanh toán', '2025-04-13')",
                    },
                ],
                "invalid_tests": [
                    {
                        "desc": "Phương thức không hợp lệ N'Ví điện tử' phải bị chặn",
                        "sql": "INSERT INTO THANHTOAN VALUES ('TT913', 'DP001', 500000, N'Ví điện tử', N'Đã thanh toán', '2025-02-18')",
                    },
                    {
                        "desc": "Biên bằng 0 (SoTien = 0) phải bị chặn",
                        "sql": "INSERT INTO THANHTOAN VALUES ('TT914', 'DP001', 0, N'Tiền mặt', N'Đã thanh toán', '2025-02-18')",
                    },
                ],
            },
            {
                "id": "2.2",
                "label": "Câu 2.2",
                "points": 0.5,
                "type": "check",
                "prompt": "Trong bảng CTDICHVU, số lượng sử dụng (SoLuong) phải lớn hơn 0 và thành tiền (ThanhTien) phải lớn hơn hoặc bằng 0.",
                "hint": "Dùng ALTER TABLE CTDICHVU ADD CONSTRAINT ... CHECK (SoLuong > 0 AND ThanhTien >= 0).",
                "target_table": "CTDICHVU",
                "solution": (
                    "ALTER TABLE CTDICHVU\n"
                    "ADD CONSTRAINT CK_CTDV_SL_TT\n"
                    "CHECK (SoLuong > 0 AND ThanhTien >= 0);"
                ),
                "valid_tests": [
                    {
                        "desc": "Biên hợp lệ: SoLuong = 1 (> 0) và ThanhTien = 0 (>= 0)",
                        "sql": "INSERT INTO CTDICHVU VALUES ('DP007', 'DV001', '2025-08-20', 1, 0)",
                    },
                    {
                        "desc": "Hợp lệ thông thường: SoLuong = 3 và ThanhTien = 900,000",
                        "sql": "INSERT INTO CTDICHVU VALUES ('DP007', 'DV003', '2025-08-22', 3, 900000)",
                    },
                ],
                "invalid_tests": [
                    {
                        "desc": "Biên SoLuong = 0 phải bị chặn",
                        "sql": "INSERT INTO CTDICHVU VALUES ('DP007', 'DV002', '2025-08-21', 0, 100000)",
                    },
                    {
                        "desc": "ThanhTien âm (-50,000) phải bị chặn",
                        "sql": "INSERT INTO CTDICHVU VALUES ('DP007', 'DV002', '2025-08-21', 1, -50000)",
                    },
                ],
            },
            {
                "id": "2.3",
                "label": "Câu 2.3",
                "points": 1.0,
                "type": "trigger",
                "difficulty": "hard",
                "prompt": (
                    "Thành tiền (ThanhTien) trong bảng CTDICHVU không được NULL và phải luôn bằng đúng "
                    "SoLuong * DonGia (với DonGia lấy từ bảng DICHVU). Hãy viết trigger trên CTDICHVU cho thao tác "
                    "thêm và sửa (INSERT, UPDATE) để kiểm tra; nếu sai hoặc NULL thì báo lỗi và hủy thao tác."
                ),
                "hint": (
                    "Gắn Trigger ON CTDICHVU FOR INSERT, UPDATE. Nối inserted i JOIN DICHVU dv ON i.MaDV = dv.MaDV "
                    "và kiểm tra i.ThanhTien IS NULL OR i.SoLuong IS NULL OR i.ThanhTien <> i.SoLuong * dv.DonGia -> RAISERROR & ROLLBACK TRANSACTION."
                ),
                "target_table": "CTDICHVU",
                "expected_event": "INSERT",
                "expected_events": ["INSERT", "UPDATE"],
                "mode": "validate_only",
                "solution": (
                    "CREATE TRIGGER TRG_CTDV_CHECK_THANHTIEN\n"
                    "ON CTDICHVU\n"
                    "FOR INSERT, UPDATE\n"
                    "AS\n"
                    "BEGIN\n"
                    "    IF EXISTS (\n"
                    "        SELECT 1\n"
                    "        FROM inserted i\n"
                    "        JOIN DICHVU dv ON i.MaDV = dv.MaDV\n"
                    "        WHERE i.ThanhTien IS NULL\n"
                    "           OR i.SoLuong IS NULL\n"
                    "           OR i.ThanhTien <> i.SoLuong * dv.DonGia\n"
                    "    )\n"
                    "    BEGIN\n"
                    "        RAISERROR(N'Lỗi: ThanhTien phải bằng SoLuong * DonGia và không được NULL.', 16, 1)\n"
                    "        ROLLBACK TRANSACTION\n"
                    "    END\n"
                    "END;"
                ),
                "validation_cases": [
                    {
                        "desc": "INSERT đúng ThanhTien (DV001: 2 * 500,000 = 1,000,000) phải hợp lệ",
                        "sql": "INSERT INTO CTDICHVU VALUES ('DP007', 'DV001', '2025-08-20', 2, 1000000)",
                        "should_succeed": True,
                    },
                    {
                        "desc": "INSERT sai ThanhTien (DV002: 1 * 600,000 nhưng ghi 500,000) phải bị chặn & ROLLBACK",
                        "sql": "INSERT INTO CTDICHVU VALUES ('DP007', 'DV002', '2025-08-21', 1, 500000)",
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM CTDICHVU WHERE MaDatPhong = 'DP007' AND MaDV = 'DV002' AND NgaySuDung = '2025-08-21'",
                        "expected": 0,
                    },
                    {
                        "desc": "Bẫy NULL: INSERT có ThanhTien = NULL phải bị chặn & ROLLBACK",
                        "sql": "INSERT INTO CTDICHVU VALUES ('DP007', 'DV002', '2025-08-22', 1, NULL)",
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM CTDICHVU WHERE MaDatPhong = 'DP007' AND MaDV = 'DV002' AND NgaySuDung = '2025-08-22'",
                        "expected": 0,
                    },
                    {
                        "desc": "INSERT nhiều dòng (1 đúng + 1 sai trên DP008) phải ROLLBACK cả lô",
                        "sql": (
                            "INSERT INTO CTDICHVU VALUES "
                            "('DP008', 'DV004', '2025-09-05', 2, 300000), "
                            "('DP008', 'DV001', '2025-09-06', 1, 123456)"
                        ),
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM CTDICHVU WHERE MaDatPhong = 'DP008' AND MaDV IN ('DV004', 'DV001')",
                        "expected": 0,
                    },
                    {
                        "desc": "UPDATE tăng SoLuong lên 3 nhưng quên cập nhật ThanhTien (vẫn 600,000) phải bị chặn & ROLLBACK",
                        "sql": "UPDATE CTDICHVU SET SoLuong = 3 WHERE MaDatPhong = 'DP007' AND MaDV = 'DV003' AND NgaySuDung = '2025-08-21'",
                        "should_succeed": False,
                        "verify_sql": "SELECT SoLuong FROM CTDICHVU WHERE MaDatPhong = 'DP007' AND MaDV = 'DV003' AND NgaySuDung = '2025-08-21'",
                        "expected": 2,
                    },
                ],
            },
            {
                "id": "3.1",
                "label": "Câu 3.1",
                "points": 1.0,
                "type": "select",
                "prompt": (
                    "Liệt kê các đơn đặt phòng (MaDatPhong, MaPH, HoTen, NgayCheckIn) có trạng thái 'Đã xác nhận', "
                    "đặt trong năm 2025 và đã thanh toán (TTThanhToan = N'Đã thanh toán') với số tiền thanh toán (SoTien) "
                    "từ 10,000,000 VNĐ trở lên."
                ),
                "hint": "JOIN DATPHONG -> KHACHHANG -> THANHTOAN, lọc YEAR(dp.NgayDat) = 2025, dp.TrangThai = N'Đã xác nhận', tt.TTThanhToan = N'Đã thanh toán' và tt.SoTien >= 10000000.",
                "solution": (
                    "SELECT dp.MaDatPhong, dp.MaPH, kh.HoTen, dp.NgayCheckIn\n"
                    "FROM DATPHONG dp\n"
                    "JOIN KHACHHANG kh ON dp.MaKH = kh.MaKH\n"
                    "JOIN THANHTOAN tt ON dp.MaDatPhong = tt.MaDatPhong\n"
                    "WHERE YEAR(dp.NgayDat) = 2025\n"
                    "  AND dp.TrangThai = N'Đã xác nhận'\n"
                    "  AND tt.TTThanhToan = N'Đã thanh toán'\n"
                    "  AND tt.SoTien >= 10000000;"
                ),
            },
            {
                "id": "3.2",
                "label": "Câu 3.2",
                "points": 1.0,
                "type": "select",
                "prompt": (
                    "Với mỗi dịch vụ hiện có trong khách sạn (kể cả dịch vụ có 0 phòng dùng thỏa điều kiện), "
                    "hãy đếm số lượng phòng KHÁC NHAU (SoPhongDung) đã sử dụng dịch vụ đó trong các đơn đặt phòng 'Đã xác nhận', "
                    "đã thanh toán (TTThanhToan = N'Đã thanh toán'), đặt trong 6 tháng đầu năm 2025. "
                    "Thông tin hiển thị: MaDV, TenDV, SoPhongDung."
                ),
                "hint": (
                    "Gộp CTDICHVU -> DATPHONG -> THANHTOAN (lọc 'Đã xác nhận', 'Đã thanh toán', 6 tháng đầu 2025) vào bảng con "
                    "rồi LEFT JOIN từ DICHVU và dùng COUNT(DISTINCT t.MaPH) (giữ được DV005 = 0 và không đếm trùng PH001!)."
                ),
                "solution": (
                    "SELECT dv.MaDV, dv.TenDV, COUNT(DISTINCT t.MaPH) AS SoPhongDung\n"
                    "FROM DICHVU dv\n"
                    "LEFT JOIN (\n"
                    "    SELECT ct.MaDV, dp.MaPH\n"
                    "    FROM CTDICHVU ct\n"
                    "    JOIN DATPHONG dp ON ct.MaDatPhong = dp.MaDatPhong\n"
                    "    JOIN THANHTOAN tt ON dp.MaDatPhong = tt.MaDatPhong\n"
                    "    WHERE dp.TrangThai = N'Đã xác nhận'\n"
                    "      AND tt.TTThanhToan = N'Đã thanh toán'\n"
                    "      AND MONTH(dp.NgayDat) BETWEEN 1 AND 6\n"
                    "      AND YEAR(dp.NgayDat) = 2025\n"
                    ") t ON dv.MaDV = t.MaDV\n"
                    "GROUP BY dv.MaDV, dv.TenDV;"
                ),
            },
            {
                "id": "3.3",
                "label": "Câu 3.3",
                "points": 1.0,
                "type": "select",
                "prompt": (
                    "Tìm các khách hàng (MaKH, HoTen) đã có đơn đặt phòng 'Đã xác nhận' trong cả 6 tháng đầu năm 2025 "
                    "(tháng 1 đến 6/2025) và 6 tháng cuối năm 2025 (tháng 7 đến 12/2025)."
                ),
                "hint": "Dùng INTERSECT giữa 2 câu SELECT (một bên MONTH(dp.NgayDat) BETWEEN 1 AND 6, một bên BETWEEN 7 AND 12), cùng lọc YEAR(dp.NgayDat) = 2025 và TrangThai = N'Đã xác nhận'.",
                "solution": (
                    "SELECT kh.MaKH, kh.HoTen\n"
                    "FROM KHACHHANG kh\n"
                    "JOIN DATPHONG dp ON kh.MaKH = dp.MaKH\n"
                    "WHERE YEAR(dp.NgayDat) = 2025\n"
                    "  AND MONTH(dp.NgayDat) BETWEEN 1 AND 6\n"
                    "  AND dp.TrangThai = N'Đã xác nhận'\n"
                    "INTERSECT\n"
                    "SELECT kh.MaKH, kh.HoTen\n"
                    "FROM KHACHHANG kh\n"
                    "JOIN DATPHONG dp ON kh.MaKH = dp.MaKH\n"
                    "WHERE YEAR(dp.NgayDat) = 2025\n"
                    "  AND MONTH(dp.NgayDat) BETWEEN 7 AND 12\n"
                    "  AND dp.TrangThai = N'Đã xác nhận';"
                ),
            },
            {
                "id": "3.4",
                "label": "Câu 3.4",
                "points": 1.0,
                "type": "select",
                "difficulty": "hard",
                "prompt": (
                    "Với mỗi loại phòng (LoaiPhong) đã có đơn đặt phòng 'Đã xác nhận' sử dụng dịch vụ trong năm 2025, "
                    "hãy tìm đơn đặt phòng (MaDatPhong) có tổng tiền dịch vụ (SUM(ThanhTien)) cao nhất của loại phòng đó "
                    "(liệt kê tất cả nếu đồng tổng tiền). Thông tin hiển thị: LoaiPhong, MaDatPhong, TongTienDV."
                ),
                "hint": (
                    "Dạng Max-per-group! Dùng CTE (hoặc subquery tương quan) tính SUM(ct.ThanhTien) theo từng (p.LoaiPhong, dp.MaDatPhong) "
                    "của đơn 'Đã xác nhận' năm 2025, rồi so sánh TongTienDV >= ALL (cùng LoaiPhong). Đừng dùng TOP 1 WITH TIES ở ngoài!"
                ),
                "solution": (
                    "WITH TienDV_Don AS (\n"
                    "    SELECT p.LoaiPhong, dp.MaDatPhong, SUM(ct.ThanhTien) AS TongTienDV\n"
                    "    FROM PHONG p\n"
                    "    JOIN DATPHONG dp ON p.MaPH = dp.MaPH\n"
                    "    JOIN CTDICHVU ct ON dp.MaDatPhong = ct.MaDatPhong\n"
                    "    WHERE YEAR(dp.NgayDat) = 2025\n"
                    "      AND dp.TrangThai = N'Đã xác nhận'\n"
                    "    GROUP BY p.LoaiPhong, dp.MaDatPhong\n"
                    ")\n"
                    "SELECT LoaiPhong, MaDatPhong, TongTienDV\n"
                    "FROM TienDV_Don t1\n"
                    "WHERE TongTienDV >= ALL (\n"
                    "    SELECT t2.TongTienDV\n"
                    "    FROM TienDV_Don t2\n"
                    "    WHERE t2.LoaiPhong = t1.LoaiPhong\n"
                    ");"
                ),
            },
            {
                "id": "3.5",
                "label": "Câu 3.5",
                "points": 1.0,
                "type": "select",
                "difficulty": "hard",
                "prompt": (
                    "Tìm các phòng (MaPH, LoaiPhong) đã sử dụng (trong các đơn đặt phòng 'Đã xác nhận') "
                    "TẤT CẢ 2 dịch vụ có đơn giá (DonGia) cao nhất (TOP 2) trong bảng DICHVU."
                ),
                "hint": (
                    "Phép chia kết hợp TOP 2! Lọc ct.MaDV IN (SELECT TOP 2 MaDV FROM DICHVU ORDER BY DonGia DESC) ở WHERE, "
                    "GROUP BY p.MaPH, p.LoaiPhong rồi HAVING COUNT(DISTINCT ct.MaDV) = 2."
                ),
                "solution": (
                    "SELECT p.MaPH, p.LoaiPhong\n"
                    "FROM PHONG p\n"
                    "JOIN DATPHONG dp ON p.MaPH = dp.MaPH\n"
                    "JOIN CTDICHVU ct ON dp.MaDatPhong = ct.MaDatPhong\n"
                    "WHERE dp.TrangThai = N'Đã xác nhận'\n"
                    "  AND ct.MaDV IN (\n"
                    "      SELECT TOP 2 dv2.MaDV\n"
                    "      FROM DICHVU dv2\n"
                    "      ORDER BY dv2.DonGia DESC\n"
                    "  )\n"
                    "GROUP BY p.MaPH, p.LoaiPhong\n"
                    "HAVING COUNT(DISTINCT ct.MaDV) = 2;"
                ),
            },
        ],
    },
]
