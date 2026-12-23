"""Exam 701 for QLKS (#4_TEST_RS hotel booking practice exam)."""

from datasets.qlks import DDL_SQL

EXAMS_QLKS = [
    {
        "id": "qlks_701",
        "code": "ĐỀ 701",
        "title": "Quản lý đặt phòng khách sạn — Đề 701",
        "subtitle": "Đề test mẫu #4_TEST_RS (CHECK · Trigger · LEFT JOIN · TOP 3 Phép chia)",
        "db_key": "qlks",
        "duration_minutes": 75,
        "questions": [
            {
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
            },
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
    }
]
