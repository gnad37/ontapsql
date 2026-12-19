"""Exams 201 and 202 for UIT_PRACTICE_QLSC."""

from datasets.qlsc import DDL_SQL

_CAU_1_QLSC = {
    "id": "1",
    "label": "Câu 1",
    "points": 3.0,
    "type": "ddl",
    "prompt": "Tạo cơ sở dữ liệu tên “QLSC” bao gồm các quan hệ như bảng thuộc tính (xem tab Lược đồ). Khai báo đầy đủ khóa chính (PRIMARY KEY) và khóa ngoại (FOREIGN KEY) giữa các bảng.",
    "hint": "Tạo bảng cha trước, bảng con sau (KHACHHANG, KYTHUATVIEN, PHUTUNG -> PHIEUSUACHUA -> HOADONSC -> CHITIETHDSC), hoặc tạo cả 6 bảng rồi dùng ALTER TABLE ... ADD CONSTRAINT ... FOREIGN KEY. Bảng CHITIETHDSC có khóa chính phức hợp: PRIMARY KEY (MaHDSC, MaPT). Bạn có thể viết kèm CREATE DATABASE QLSC và USE QLSC bình thường.",
    "solution": DDL_SQL.strip(),
}

EXAMS_QLSC = [
    {
        "id": "qlsc_201",
        "code": "ĐỀ 201",
        "title": "Quản lý sửa chữa ô tô — Đề 201",
        "subtitle": "Bộ đề luyện tương đương chuẩn form UIT",
        "db_key": "qlsc",
        "duration_minutes": 75,
        "questions": [
            dict(_CAU_1_QLSC),
            {
                "id": "2.1",
                "label": "Câu 2.1",
                "points": 0.5,
                "type": "check",
                "prompt": "Tỉ lệ giảm giá của mỗi khách hàng có giá trị từ 0 đến 0.5.",
                "hint": "Dùng ALTER TABLE KHACHHANG ADD CONSTRAINT ... CHECK (TiLeGiamGia BETWEEN 0 AND 0.5).",
                "target_table": "KHACHHANG",
                "solution": "ALTER TABLE KHACHHANG\nADD CONSTRAINT CK_KHACHHANG_GIAMGIA CHECK (TiLeGiamGia BETWEEN 0 AND 0.5);",
                "valid_tests": [
                    {
                        "desc": "Biên dưới hợp lệ (TiLeGiamGia = 0)",
                        "sql": "UPDATE KHACHHANG SET TiLeGiamGia = 0 WHERE MaKH = 'KH001'",
                    },
                    {
                        "desc": "Biên trên hợp lệ (TiLeGiamGia = 0.5)",
                        "sql": "UPDATE KHACHHANG SET TiLeGiamGia = 0.5 WHERE MaKH = 'KH002'",
                    },
                ],
                "invalid_tests": [
                    {
                        "desc": "Giá trị âm (-0.05) phải bị chặn",
                        "sql": "UPDATE KHACHHANG SET TiLeGiamGia = -0.05 WHERE MaKH = 'KH001'",
                    },
                    {
                        "desc": "Lớn hơn 0.5 (0.6) phải bị chặn",
                        "sql": "UPDATE KHACHHANG SET TiLeGiamGia = 0.6 WHERE MaKH = 'KH002'",
                    },
                ],
            },
            {
                "id": "2.2",
                "label": "Câu 2.2",
                "points": 0.5,
                "type": "check",
                "prompt": "Tình trạng hóa đơn sửa chữa chỉ nhận một trong hai giá trị ‘Chưa thanh toán’ hoặc ‘Đã thanh toán’.",
                "hint": "Dùng ALTER TABLE HOADONSC ADD CONSTRAINT ... CHECK (TinhTrangHD IN (N'Chưa thanh toán', N'Đã thanh toán')).",
                "target_table": "HOADONSC",
                "solution": "ALTER TABLE HOADONSC\nADD CONSTRAINT CK_HOADONSC_TINHTRANG CHECK (TinhTrangHD IN (N'Chưa thanh toán', N'Đã thanh toán'));",
                "valid_tests": [
                    {
                        "desc": "Giá trị hợp lệ N'Chưa thanh toán'",
                        "sql": "UPDATE HOADONSC SET TinhTrangHD = N'Chưa thanh toán' WHERE MaHDSC = 'HD001'",
                    },
                    {
                        "desc": "Giá trị hợp lệ N'Đã thanh toán'",
                        "sql": "UPDATE HOADONSC SET TinhTrangHD = N'Đã thanh toán' WHERE MaHDSC = 'HD008'",
                    },
                ],
                "invalid_tests": [
                    {
                        "desc": "Giá trị sai N'Đã hủy' phải bị chặn",
                        "sql": "UPDATE HOADONSC SET TinhTrangHD = N'Đã hủy' WHERE MaHDSC = 'HD001'",
                    },
                    {
                        "desc": "Giá trị sai N'Đang xử lý' phải bị chặn",
                        "sql": "UPDATE HOADONSC SET TinhTrangHD = N'Đang xử lý' WHERE MaHDSC = 'HD002'",
                    },
                ],
            },
            {
                "id": "2.3",
                "label": "Câu 2.3",
                "points": 1.0,
                "type": "trigger",
                "prompt": "Trị giá của hóa đơn sửa chữa (TriGiaHD) được tính bằng tổng thành tiền (ThanhTien) của các chi tiết thuộc hóa đơn đó. Hãy viết trigger để tạo ràng buộc trên cho thao tác thêm mới một chi tiết hóa đơn sửa chữa.",
                "hint": "Gắn Trigger ON CHITIETHDSC FOR INSERT rồi UPDATE HOADONSC SET TriGiaHD = (SELECT ISNULL(SUM(ThanhTien), 0) FROM CHITIETHDSC WHERE MaHDSC = HOADONSC.MaHDSC) WHERE MaHDSC IN (SELECT MaHDSC FROM inserted).",
                "target_table": "CHITIETHDSC",
                "expected_event": "INSERT",
                "mode": "aggregate_sync",
                "solution": (
                    "CREATE TRIGGER TRG_CHITIETHDSC_INSERT\n"
                    "ON CHITIETHDSC\n"
                    "FOR INSERT\n"
                    "AS\n"
                    "BEGIN\n"
                    "    UPDATE hd\n"
                    "    SET hd.TriGiaHD = (\n"
                    "        SELECT ISNULL(SUM(ct.ThanhTien), 0)\n"
                    "        FROM CHITIETHDSC ct\n"
                    "        WHERE ct.MaHDSC = hd.MaHDSC\n"
                    "    )\n"
                    "    FROM HOADONSC hd\n"
                    "    WHERE hd.MaHDSC IN (SELECT MaHDSC FROM inserted);\n"
                    "END;"
                ),
                "aggregate_tests": [
                    {
                        "desc": "Thêm 1 dòng chi tiết hóa đơn mới (HD008 thêm PT001)",
                        "sql": "INSERT INTO CHITIETHDSC (MaHDSC, MaPT, SoLuong, ThanhTien) VALUES ('HD008', 'PT001', 2, 500000)",
                        "expectations": [
                            {
                                "verify_sql": "SELECT TriGiaHD FROM HOADONSC WHERE MaHDSC = 'HD008'",
                                "expected": 3700000,
                                "label": "TriGiaHD của HD008 phải tăng từ 3,200,000 lên 3,700,000",
                            }
                        ],
                    },
                    {
                        "desc": "Thêm nhiều dòng chi tiết cùng 1 lệnh (HD009 và HD010)",
                        "sql": "INSERT INTO CHITIETHDSC (MaHDSC, MaPT, SoLuong, ThanhTien) VALUES ('HD009', 'PT005', 2, 700000), ('HD010', 'PT006', 2, 900000)",
                        "expectations": [
                            {
                                "verify_sql": "SELECT TriGiaHD FROM HOADONSC WHERE MaHDSC = 'HD009'",
                                "expected": 1800000,
                                "label": "TriGiaHD của HD009 phải cập nhật thành 1,800,000",
                            },
                            {
                                "verify_sql": "SELECT TriGiaHD FROM HOADONSC WHERE MaHDSC = 'HD010'",
                                "expected": 3300000,
                                "label": "TriGiaHD của HD010 phải cập nhật thành 3,300,000",
                            },
                        ],
                    },
                ],
            },
            {
                "id": "3.1",
                "label": "Câu 3.1",
                "points": 1.0,
                "type": "select",
                "prompt": "Liệt kê thông tin các kỹ thuật viên (MaKTV, HoTenKTV) có chuyên môn ‘Động cơ’ cùng với thông tin các khách hàng (MaKH, HoTenKH) mà kỹ thuật viên đó đã tiếp nhận sửa chữa trong năm 2024.",
                "hint": "JOIN KYTHUATVIEN -> PHIEUSUACHUA -> KHACHHANG, lọc ktv.ChuyenMon = N'Động cơ' AND YEAR(psc.NgayTiepNhan) = 2024. Nhớ DISTINCT vì KTV01 sửa cho KH001 và KH002 nhiều lần trong 2024!",
                "solution": (
                    "SELECT DISTINCT ktv.MaKTV, ktv.HoTenKTV, kh.MaKH, kh.HoTenKH\n"
                    "FROM KYTHUATVIEN ktv\n"
                    "JOIN PHIEUSUACHUA psc ON ktv.MaKTV = psc.MaKTV\n"
                    "JOIN KHACHHANG kh ON psc.MaKH = kh.MaKH\n"
                    "WHERE ktv.ChuyenMon = N'Động cơ'\n"
                    "  AND YEAR(psc.NgayTiepNhan) = 2024;"
                ),
            },
            {
                "id": "3.2",
                "label": "Câu 3.2",
                "points": 1.0,
                "type": "select",
                "prompt": "Liệt kê các khách hàng (MaKH, HoTenKH) đã có phiếu sửa chữa trong năm 2024 nhưng không có hóa đơn nào đã thanh toán có tổng tiền thanh toán từ 2,000,000 VNĐ trở lên.",
                "hint": "Lấy khách hàng có PHIEUSUACHUA năm 2024, rồi dùng NOT EXISTS loại khách hàng có HOADONSC với TinhTrangHD = N'Đã thanh toán' AND TongTienTT >= 2000000.",
                "solution": (
                    "SELECT DISTINCT kh.MaKH, kh.HoTenKH\n"
                    "FROM KHACHHANG kh\n"
                    "JOIN PHIEUSUACHUA psc ON kh.MaKH = psc.MaKH\n"
                    "WHERE YEAR(psc.NgayTiepNhan) = 2024\n"
                    "  AND NOT EXISTS (\n"
                    "      SELECT 1\n"
                    "      FROM PHIEUSUACHUA psc2\n"
                    "      JOIN HOADONSC hd ON psc2.MaPSC = hd.MaPSC\n"
                    "      WHERE psc2.MaKH = kh.MaKH\n"
                    "        AND hd.TinhTrangHD = N'Đã thanh toán'\n"
                    "        AND hd.TongTienTT >= 2000000\n"
                    "  );"
                ),
            },
            {
                "id": "3.3",
                "label": "Câu 3.3",
                "points": 1.0,
                "type": "select",
                "prompt": "Tìm thông tin các hóa đơn sửa chữa (MaHDSC, MaPSC) lập trong năm 2024 đã được thanh toán và trong chi tiết hóa đơn có tất cả các phụ tùng thuộc loại ‘Dầu nhớt’.",
                "hint": "Phép chia! Lọc năm 2024, đã thanh toán, LoaiPT = N'Dầu nhớt', rồi GROUP BY hd.MaHDSC, hd.MaPSC HAVING COUNT(DISTINCT ct.MaPT) = (SELECT COUNT(*) FROM PHUTUNG WHERE LoaiPT = N'Dầu nhớt').",
                "solution": (
                    "SELECT hd.MaHDSC, hd.MaPSC\n"
                    "FROM HOADONSC hd\n"
                    "JOIN CHITIETHDSC ct ON hd.MaHDSC = ct.MaHDSC\n"
                    "JOIN PHUTUNG pt ON ct.MaPT = pt.MaPT\n"
                    "WHERE YEAR(hd.NgayLapHD) = 2024\n"
                    "  AND hd.TinhTrangHD = N'Đã thanh toán'\n"
                    "  AND pt.LoaiPT = N'Dầu nhớt'\n"
                    "GROUP BY hd.MaHDSC, hd.MaPSC\n"
                    "HAVING COUNT(DISTINCT ct.MaPT) = (\n"
                    "    SELECT COUNT(*)\n"
                    "    FROM PHUTUNG\n"
                    "    WHERE LoaiPT = N'Dầu nhớt'\n"
                    ");"
                ),
            },
            {
                "id": "3.4",
                "label": "Câu 3.4",
                "points": 1.0,
                "type": "select",
                "prompt": "Với mỗi khách hàng không có thẻ VIP, hãy cho biết số lượng hóa đơn lập trong năm 2024 đã được thanh toán. Thông tin hiển thị: MaKH, HoTenKH, SoLuong.",
                "hint": "Khách không có thẻ VIP: kh.SoTheVIP IS NULL. Dùng LEFT JOIN với bảng con đã lọc hóa đơn năm 2024 đã thanh toán và COUNT(t.MaHDSC) để không mất khách có 0 hóa đơn!",
                "solution": (
                    "SELECT kh.MaKH, kh.HoTenKH, COUNT(hd_ok.MaHDSC) AS SoLuong\n"
                    "FROM KHACHHANG kh\n"
                    "LEFT JOIN (\n"
                    "    SELECT psc.MaKH, hd.MaHDSC\n"
                    "    FROM PHIEUSUACHUA psc\n"
                    "    JOIN HOADONSC hd ON psc.MaPSC = hd.MaPSC\n"
                    "    WHERE YEAR(hd.NgayLapHD) = 2024\n"
                    "      AND hd.TinhTrangHD = N'Đã thanh toán'\n"
                    ") hd_ok ON kh.MaKH = hd_ok.MaKH\n"
                    "WHERE kh.SoTheVIP IS NULL\n"
                    "GROUP BY kh.MaKH, kh.HoTenKH;"
                ),
            },
            {
                "id": "3.5",
                "label": "Câu 3.5",
                "points": 1.0,
                "type": "select",
                "prompt": "Trong các khách hàng có số lần sửa chữa ít nhất, tìm khách hàng (MaKH, HoTenKH) có tổng số tiền đã thanh toán cho các hóa đơn lập trong năm 2024 ít hơn 1,500,000 VNĐ.",
                "hint": "Dùng SELECT TOP 1 WITH TIES MaKH FROM PHIEUSUACHUA GROUP BY MaKH ORDER BY COUNT(MaPSC) ASC trong IN (...), câu ngoài HAVING SUM(hd.TongTienTT) < 1500000.",
                "solution": (
                    "SELECT kh.MaKH, kh.HoTenKH\n"
                    "FROM KHACHHANG kh\n"
                    "JOIN PHIEUSUACHUA psc ON kh.MaKH = psc.MaKH\n"
                    "JOIN HOADONSC hd ON psc.MaPSC = hd.MaPSC\n"
                    "WHERE YEAR(hd.NgayLapHD) = 2024\n"
                    "  AND hd.TinhTrangHD = N'Đã thanh toán'\n"
                    "  AND kh.MaKH IN (\n"
                    "      SELECT TOP 1 WITH TIES MaKH\n"
                    "      FROM PHIEUSUACHUA\n"
                    "      GROUP BY MaKH\n"
                    "      ORDER BY COUNT(MaPSC) ASC\n"
                    "  )\n"
                    "GROUP BY kh.MaKH, kh.HoTenKH\n"
                    "HAVING SUM(hd.TongTienTT) < 1500000;"
                ),
            },
        ],
    },
    {
        "id": "qlsc_202",
        "code": "ĐỀ 202",
        "title": "Quản lý sửa chữa ô tô — Đề 202",
        "subtitle": "Bộ đề luyện tương đương chuẩn form UIT",
        "db_key": "qlsc",
        "duration_minutes": 75,
        "questions": [
            dict(_CAU_1_QLSC),
            {
                "id": "2.1",
                "label": "Câu 2.1",
                "points": 0.5,
                "type": "check",
                "prompt": "Thời gian bảo hành của phiếu sửa chữa có giá trị từ 0 đến 36 tháng.",
                "hint": "Dùng ALTER TABLE PHIEUSUACHUA ADD CONSTRAINT ... CHECK (ThoiGianBaoHanh BETWEEN 0 AND 36).",
                "target_table": "PHIEUSUACHUA",
                "solution": "ALTER TABLE PHIEUSUACHUA\nADD CONSTRAINT CK_PSC_BAOHANH CHECK (ThoiGianBaoHanh BETWEEN 0 AND 36);",
                "valid_tests": [
                    {
                        "desc": "Biên dưới hợp lệ (ThoiGianBaoHanh = 0)",
                        "sql": "UPDATE PHIEUSUACHUA SET ThoiGianBaoHanh = 0 WHERE MaPSC = 'PSC01'",
                    },
                    {
                        "desc": "Biên trên hợp lệ (ThoiGianBaoHanh = 36)",
                        "sql": "UPDATE PHIEUSUACHUA SET ThoiGianBaoHanh = 36 WHERE MaPSC = 'PSC02'",
                    },
                ],
                "invalid_tests": [
                    {
                        "desc": "Giá trị âm (-1) phải bị chặn",
                        "sql": "UPDATE PHIEUSUACHUA SET ThoiGianBaoHanh = -1 WHERE MaPSC = 'PSC01'",
                    },
                    {
                        "desc": "Lớn hơn 36 (37) phải bị chặn",
                        "sql": "UPDATE PHIEUSUACHUA SET ThoiGianBaoHanh = 37 WHERE MaPSC = 'PSC02'",
                    },
                ],
            },
            {
                "id": "2.2",
                "label": "Câu 2.2",
                "points": 0.5,
                "type": "check",
                "prompt": "Đơn vị tính của phụ tùng chỉ nhận một trong các giá trị ‘Cái’, ‘Bộ’, ‘Chai’, ‘Hộp’.",
                "hint": "Dùng ALTER TABLE PHUTUNG ADD CONSTRAINT ... CHECK (DVT IN (N'Cái', N'Bộ', N'Chai', N'Hộp')).",
                "target_table": "PHUTUNG",
                "solution": "ALTER TABLE PHUTUNG\nADD CONSTRAINT CK_PHUTUNG_DVT CHECK (DVT IN (N'Cái', N'Bộ', N'Chai', N'Hộp'));",
                "valid_tests": [
                    {
                        "desc": "Giá trị hợp lệ N'Cái'",
                        "sql": "INSERT INTO PHUTUNG VALUES ('PT901', N'Lọc dầu Test', N'Lọc gió', N'Cái', 150000)",
                    },
                    {
                        "desc": "Giá trị hợp lệ N'Bộ'",
                        "sql": "INSERT INTO PHUTUNG VALUES ('PT902', N'Bugi Test', N'Động cơ', N'Bộ', 500000)",
                    },
                ],
                "invalid_tests": [
                    {
                        "desc": "Giá trị sai N'Thùng' phải bị chặn",
                        "sql": "INSERT INTO PHUTUNG VALUES ('PT903', N'Test 3', N'Dầu nhớt', N'Thùng', 1000000)",
                    },
                    {
                        "desc": "Giá trị sai N'Lít' phải bị chặn",
                        "sql": "INSERT INTO PHUTUNG VALUES ('PT904', N'Test 4', N'Dầu nhớt', N'Lít', 200000)",
                    },
                ],
            },
            {
                "id": "2.3",
                "label": "Câu 2.3",
                "points": 1.0,
                "type": "trigger",
                "prompt": "Trị giá của hóa đơn sửa chữa (TriGiaHD) được tính bằng tổng thành tiền (ThanhTien) của các chi tiết thuộc hóa đơn đó. Hãy viết trigger để tạo ràng buộc trên cho thao tác xóa một chi tiết hóa đơn sửa chữa.",
                "hint": "Gắn Trigger ON CHITIETHDSC FOR DELETE rồi UPDATE HOADONSC dùng ISNULL(SUM(ct.ThanhTien), 0) và WHERE MaHDSC IN (SELECT MaHDSC FROM deleted).",
                "target_table": "CHITIETHDSC",
                "expected_event": "DELETE",
                "mode": "aggregate_sync",
                "solution": (
                    "CREATE TRIGGER TRG_CHITIETHDSC_DELETE\n"
                    "ON CHITIETHDSC\n"
                    "FOR DELETE\n"
                    "AS\n"
                    "BEGIN\n"
                    "    UPDATE hd\n"
                    "    SET hd.TriGiaHD = (\n"
                    "        SELECT ISNULL(SUM(ct.ThanhTien), 0)\n"
                    "        FROM CHITIETHDSC ct\n"
                    "        WHERE ct.MaHDSC = hd.MaHDSC\n"
                    "    )\n"
                    "    FROM HOADONSC hd\n"
                    "    WHERE hd.MaHDSC IN (SELECT MaHDSC FROM deleted);\n"
                    "END;"
                ),
                "aggregate_tests": [
                    {
                        "desc": "Xóa 1 dòng chi tiết (xóa PT003 khỏi HD001)",
                        "sql": "DELETE FROM CHITIETHDSC WHERE MaHDSC = 'HD001' AND MaPT = 'PT003'",
                        "expectations": [
                            {
                                "verify_sql": "SELECT TriGiaHD FROM HOADONSC WHERE MaHDSC = 'HD001'",
                                "expected": 1700000,
                                "label": "TriGiaHD của HD001 phải giảm từ 2,500,000 xuống 1,700,000",
                            }
                        ],
                    },
                    {
                        "desc": "Xóa nhiều dòng chi tiết cùng 1 lệnh (HD003 và HD006)",
                        "sql": "DELETE FROM CHITIETHDSC WHERE (MaHDSC = 'HD003' AND MaPT = 'PT003') OR (MaHDSC = 'HD006' AND MaPT = 'PT003')",
                        "expectations": [
                            {
                                "verify_sql": "SELECT TriGiaHD FROM HOADONSC WHERE MaHDSC = 'HD003'",
                                "expected": 1900000,
                                "label": "TriGiaHD của HD003 phải giảm từ 2,700,000 xuống 1,900,000",
                            },
                            {
                                "verify_sql": "SELECT TriGiaHD FROM HOADONSC WHERE MaHDSC = 'HD006'",
                                "expected": 6000000,
                                "label": "TriGiaHD của HD006 phải giảm từ 7,600,000 xuống 6,000,000",
                            },
                        ],
                    },
                    {
                        "desc": "Xóa hết toàn bộ chi tiết của hóa đơn HD010 (phải về 0, không bị NULL)",
                        "sql": "DELETE FROM CHITIETHDSC WHERE MaHDSC = 'HD010'",
                        "expectations": [
                            {
                                "verify_sql": "SELECT TriGiaHD FROM HOADONSC WHERE MaHDSC = 'HD010'",
                                "expected": 0,
                                "label": "Khi xóa hết chi tiết của HD010, TriGiaHD phải bằng 0",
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
                "prompt": "Liệt kê thông tin các khách hàng (MaKH, HoTenKH) có địa chỉ ở ‘Tp.HCM’ cùng thông tin hóa đơn (MaHDSC, TongTienTT) lập trong năm 2024 của khách hàng đó.",
                "hint": "JOIN KHACHHANG -> PHIEUSUACHUA -> HOADONSC, lọc kh.DiaChi = N'Tp.HCM' AND YEAR(hd.NgayLapHD) = 2024.",
                "solution": (
                    "SELECT kh.MaKH, kh.HoTenKH, hd.MaHDSC, hd.TongTienTT\n"
                    "FROM KHACHHANG kh\n"
                    "JOIN PHIEUSUACHUA psc ON kh.MaKH = psc.MaKH\n"
                    "JOIN HOADONSC hd ON psc.MaPSC = hd.MaPSC\n"
                    "WHERE kh.DiaChi = N'Tp.HCM'\n"
                    "  AND YEAR(hd.NgayLapHD) = 2024;"
                ),
            },
            {
                "id": "3.2",
                "label": "Câu 3.2",
                "points": 1.0,
                "type": "select",
                "prompt": "Liệt kê các khách hàng (MaKH, HoTenKH) có tỉ lệ giảm giá từ 0.1 trở lên và được sửa chữa bởi kỹ thuật viên thuộc cả hai chuyên môn ‘Động cơ’ và ‘Điện - Điện tử’ trong năm 2024.",
                "hint": "Dùng INTERSECT giữa tập khách hàng sửa ở chuyên môn N'Động cơ' năm 2024 và tập khách hàng sửa ở chuyên môn N'Điện - Điện tử' năm 2024 (kèm kh.TiLeGiamGia >= 0.1).",
                "solution": (
                    "SELECT kh.MaKH, kh.HoTenKH\n"
                    "FROM KHACHHANG kh\n"
                    "JOIN PHIEUSUACHUA psc ON kh.MaKH = psc.MaKH\n"
                    "JOIN KYTHUATVIEN ktv ON psc.MaKTV = ktv.MaKTV\n"
                    "WHERE kh.TiLeGiamGia >= 0.1\n"
                    "  AND YEAR(psc.NgayTiepNhan) = 2024\n"
                    "  AND ktv.ChuyenMon = N'Động cơ'\n"
                    "INTERSECT\n"
                    "SELECT kh.MaKH, kh.HoTenKH\n"
                    "FROM KHACHHANG kh\n"
                    "JOIN PHIEUSUACHUA psc ON kh.MaKH = psc.MaKH\n"
                    "JOIN KYTHUATVIEN ktv ON psc.MaKTV = ktv.MaKTV\n"
                    "WHERE kh.TiLeGiamGia >= 0.1\n"
                    "  AND YEAR(psc.NgayTiepNhan) = 2024\n"
                    "  AND ktv.ChuyenMon = N'Điện - Điện tử';"
                ),
            },
            {
                "id": "3.3",
                "label": "Câu 3.3",
                "points": 1.0,
                "type": "select",
                "prompt": "Tìm thông tin các phụ tùng (MaPT, TenPT) thuộc loại ‘Phanh’ có trong chi tiết của tất cả các hóa đơn lập vào ngày 15/12/2024 và đã được thanh toán.",
                "hint": "Phép chia! Lọc pt.LoaiPT = N'Phanh', hd.NgayLapHD = '2024-12-15', hd.TinhTrangHD = N'Đã thanh toán', so COUNT(DISTINCT hd.MaHDSC) với tổng hóa đơn ngày '2024-12-15' đã thanh toán.",
                "solution": (
                    "SELECT pt.MaPT, pt.TenPT\n"
                    "FROM PHUTUNG pt\n"
                    "JOIN CHITIETHDSC ct ON pt.MaPT = ct.MaPT\n"
                    "JOIN HOADONSC hd ON ct.MaHDSC = hd.MaHDSC\n"
                    "WHERE pt.LoaiPT = N'Phanh'\n"
                    "  AND hd.NgayLapHD = '2024-12-15'\n"
                    "  AND hd.TinhTrangHD = N'Đã thanh toán'\n"
                    "GROUP BY pt.MaPT, pt.TenPT\n"
                    "HAVING COUNT(DISTINCT hd.MaHDSC) = (\n"
                    "    SELECT COUNT(*)\n"
                    "    FROM HOADONSC\n"
                    "    WHERE NgayLapHD = '2024-12-15'\n"
                    "      AND TinhTrangHD = N'Đã thanh toán'\n"
                    ");"
                ),
            },
            {
                "id": "3.4",
                "label": "Câu 3.4",
                "points": 1.0,
                "type": "select",
                "prompt": "Với mỗi kỹ thuật viên, hãy cho biết số lượt khách hàng có thẻ VIP mà kỹ thuật viên đó đã tiếp nhận sửa chữa trong năm 2024. Thông tin hiển thị: MaKTV, HoTenKTV, SoLuot.",
                "hint": "Nhớ bẫy LEFT JOIN + WHERE! Lọc phiếu năm 2024 và SoTheVIP IS NOT NULL ở bảng con (hoặc trong ON của LEFT JOIN), đếm COUNT(t.MaPSC) chứ không dùng COUNT(*)!",
                "solution": (
                    "SELECT ktv.MaKTV, ktv.HoTenKTV, COUNT(t.MaPSC) AS SoLuot\n"
                    "FROM KYTHUATVIEN ktv\n"
                    "LEFT JOIN (\n"
                    "    SELECT psc.MaPSC, psc.MaKTV\n"
                    "    FROM PHIEUSUACHUA psc\n"
                    "    JOIN KHACHHANG kh ON psc.MaKH = kh.MaKH\n"
                    "    WHERE YEAR(psc.NgayTiepNhan) = 2024\n"
                    "      AND kh.SoTheVIP IS NOT NULL\n"
                    ") t ON ktv.MaKTV = t.MaKTV\n"
                    "GROUP BY ktv.MaKTV, ktv.HoTenKTV;"
                ),
            },
            {
                "id": "3.5",
                "label": "Câu 3.5",
                "points": 1.0,
                "type": "select",
                "prompt": "Trong các khách hàng có số lần sửa chữa nhiều nhất, tìm khách hàng (MaKH, HoTenKH) có tổng số tiền đã thanh toán cho các hóa đơn lập trong năm 2024 nhiều hơn 5,000,000 VNĐ.",
                "hint": "Tách làm 2 mảnh: trong IN (...) dùng TOP 1 WITH TIES ... ORDER BY COUNT(MaPSC) DESC; ngoài cùng GROUP BY MaKH, HoTenKH HAVING SUM(hd.TongTienTT) > 5000000.",
                "solution": (
                    "SELECT kh.MaKH, kh.HoTenKH\n"
                    "FROM KHACHHANG kh\n"
                    "JOIN PHIEUSUACHUA psc ON kh.MaKH = psc.MaKH\n"
                    "JOIN HOADONSC hd ON psc.MaPSC = hd.MaPSC\n"
                    "WHERE YEAR(hd.NgayLapHD) = 2024\n"
                    "  AND hd.TinhTrangHD = N'Đã thanh toán'\n"
                    "  AND kh.MaKH IN (\n"
                    "      SELECT TOP 1 WITH TIES MaKH\n"
                    "      FROM PHIEUSUACHUA\n"
                    "      GROUP BY MaKH\n"
                    "      ORDER BY COUNT(MaPSC) DESC\n"
                    "  )\n"
                    "GROUP BY kh.MaKH, kh.HoTenKH\n"
                    "HAVING SUM(hd.TongTienTT) > 5000000;"
                ),
            },
        ],
    },
]
