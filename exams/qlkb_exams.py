"""Exams 301 and 302 for UIT_PRACTICE_QLKB."""

from datasets.qlkb import DDL_SQL

_CAU_1_QLKB = {
    "id": "1",
    "label": "Câu 1",
    "points": 3.0,
    "type": "ddl",
    "prompt": "Tạo cơ sở dữ liệu tên “QLKB” bao gồm các quan hệ như bảng thuộc tính (xem tab Lược đồ). Khai báo đầy đủ khóa chính (PRIMARY KEY) và khóa ngoại (FOREIGN KEY) giữa các bảng.",
    "hint": "Tạo bảng cha trước, bảng con sau (BENHNHAN, BACSI, THUOC -> KHAMBENH -> DONTHUOC -> CHITIETDT), hoặc tạo cả 6 bảng rồi dùng ALTER TABLE ... ADD CONSTRAINT ... FOREIGN KEY. Bảng CHITIETDT có khóa chính phức hợp: PRIMARY KEY (MaDT, MaThuoc). Bạn có thể viết kèm CREATE DATABASE QLKB và USE QLKB bình thường.",
    "solution": DDL_SQL.strip(),
}

EXAMS_QLKB = [
    {
        "id": "qlkb_301",
        "code": "ĐỀ 301",
        "title": "Quản lý khám bệnh — Đề 301",
        "subtitle": "Đề thi thực hành CSDL UIT (HK1 2024–2025)",
        "db_key": "qlkb",
        "duration_minutes": 75,
        "questions": [
            dict(_CAU_1_QLKB),
            {
                "id": "2.1",
                "label": "Câu 2.1",
                "points": 0.5,
                "type": "check",
                "prompt": "Tỷ lệ chi phí do bảo hiểm y tế chi trả của mỗi bệnh nhân có giá trị từ 0 đến 0.7.",
                "hint": "Dùng ALTER TABLE BENHNHAN ADD CONSTRAINT ... CHECK (BHYTChiTra BETWEEN 0 AND 0.7).",
                "target_table": "BENHNHAN",
                "solution": "ALTER TABLE BENHNHAN\nADD CONSTRAINT CK_BENHNHAN_BHYT CHECK (BHYTChiTra BETWEEN 0 AND 0.7);",
                "valid_tests": [
                    {
                        "desc": "Biên dưới hợp lệ (BHYTChiTra = 0)",
                        "sql": "UPDATE BENHNHAN SET BHYTChiTra = 0 WHERE MaBN = 'BN001'",
                    },
                    {
                        "desc": "Biên trên hợp lệ (BHYTChiTra = 0.7)",
                        "sql": "UPDATE BENHNHAN SET BHYTChiTra = 0.7 WHERE MaBN = 'BN002'",
                    },
                ],
                "invalid_tests": [
                    {
                        "desc": "Giá trị âm (-0.1) phải bị chặn",
                        "sql": "UPDATE BENHNHAN SET BHYTChiTra = -0.1 WHERE MaBN = 'BN001'",
                    },
                    {
                        "desc": "Lớn hơn 0.7 (0.75) phải bị chặn",
                        "sql": "UPDATE BENHNHAN SET BHYTChiTra = 0.75 WHERE MaBN = 'BN002'",
                    },
                ],
            },
            {
                "id": "2.2",
                "label": "Câu 2.2",
                "points": 0.5,
                "type": "check",
                "prompt": "Tình trạng thanh toán của đơn thuốc chỉ nhận một trong hai giá trị ‘Chưa thanh toán’ hoặc ‘Đã thanh toán’.",
                "hint": "Dùng ALTER TABLE DONTHUOC ADD CONSTRAINT ... CHECK (TinhTrangDT IN (N'Chưa thanh toán', N'Đã thanh toán')).",
                "target_table": "DONTHUOC",
                "solution": "ALTER TABLE DONTHUOC\nADD CONSTRAINT CK_DONTHUOC_TINHTRANG CHECK (TinhTrangDT IN (N'Chưa thanh toán', N'Đã thanh toán'));",
                "valid_tests": [
                    {
                        "desc": "Giá trị hợp lệ N'Chưa thanh toán'",
                        "sql": "UPDATE DONTHUOC SET TinhTrangDT = N'Chưa thanh toán' WHERE MaDT = 'DT001'",
                    },
                    {
                        "desc": "Giá trị hợp lệ N'Đã thanh toán'",
                        "sql": "UPDATE DONTHUOC SET TinhTrangDT = N'Đã thanh toán' WHERE MaDT = 'DT008'",
                    },
                ],
                "invalid_tests": [
                    {
                        "desc": "Giá trị sai N'Đã hủy' phải bị chặn",
                        "sql": "UPDATE DONTHUOC SET TinhTrangDT = N'Đã hủy' WHERE MaDT = 'DT001'",
                    },
                    {
                        "desc": "Giá trị sai N'Đang chờ' phải bị chặn",
                        "sql": "UPDATE DONTHUOC SET TinhTrangDT = N'Đang chờ' WHERE MaDT = 'DT002'",
                    },
                ],
            },
            {
                "id": "2.3",
                "label": "Câu 2.3",
                "points": 1.0,
                "type": "trigger",
                "prompt": "Trị giá của đơn thuốc (TriGiaDT) được tính bằng tổng thành tiền (ThanhTien) của các chi tiết thuộc đơn thuốc đó. Hãy viết trigger để tạo ràng buộc trên cho thao tác thêm mới một chi tiết đơn thuốc.",
                "hint": "Gắn Trigger ON CHITIETDT FOR INSERT rồi UPDATE DONTHUOC SET TriGiaDT = (SELECT ISNULL(SUM(ThanhTien), 0) FROM CHITIETDT WHERE MaDT = DONTHUOC.MaDT) WHERE MaDT IN (SELECT MaDT FROM inserted).",
                "target_table": "CHITIETDT",
                "expected_event": "INSERT",
                "mode": "aggregate_sync",
                "solution": (
                    "CREATE TRIGGER TRG_CHITIETDT_INSERT\n"
                    "ON CHITIETDT\n"
                    "FOR INSERT\n"
                    "AS\n"
                    "BEGIN\n"
                    "    UPDATE dt\n"
                    "    SET dt.TriGiaDT = (\n"
                    "        SELECT ISNULL(SUM(ct.ThanhTien), 0)\n"
                    "        FROM CHITIETDT ct\n"
                    "        WHERE ct.MaDT = dt.MaDT\n"
                    "    )\n"
                    "    FROM DONTHUOC dt\n"
                    "    WHERE dt.MaDT IN (SELECT MaDT FROM inserted);\n"
                    "END;"
                ),
                "aggregate_tests": [
                    {
                        "desc": "Thêm 1 dòng chi tiết đơn thuốc mới (DT002 thêm T0001)",
                        "sql": "INSERT INTO CHITIETDT (MaDT, MaThuoc, SoLuong, ThanhTien) VALUES ('DT002', 'T0001', 2, 20000)",
                        "expectations": [
                            {
                                "verify_sql": "SELECT TriGiaDT FROM DONTHUOC WHERE MaDT = 'DT002'",
                                "expected": 260000,
                                "label": "TriGiaDT của DT002 phải tăng từ 240,000 lên 260,000",
                            }
                        ],
                    },
                    {
                        "desc": "Thêm nhiều dòng chi tiết cùng 1 lệnh (DT008 và DT009)",
                        "sql": "INSERT INTO CHITIETDT (MaDT, MaThuoc, SoLuong, ThanhTien) VALUES ('DT008', 'T0002', 2, 50000), ('DT009', 'T0001', 3, 30000)",
                        "expectations": [
                            {
                                "verify_sql": "SELECT TriGiaDT FROM DONTHUOC WHERE MaDT = 'DT008'",
                                "expected": 410000,
                                "label": "TriGiaDT của DT008 phải cập nhật thành 410,000",
                            },
                            {
                                "verify_sql": "SELECT TriGiaDT FROM DONTHUOC WHERE MaDT = 'DT009'",
                                "expected": 110000,
                                "label": "TriGiaDT của DT009 phải cập nhật thành 110,000",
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
                "prompt": "Liệt kê thông tin các bác sĩ (mã, họ tên) thuộc chuyên khoa ‘Tai mũi họng’ cùng với thông tin các bệnh nhân (mã, họ tên) mà bác sĩ đó khám bệnh trong năm 2024.",
                "hint": "JOIN BACSI -> KHAMBENH -> BENHNHAN, lọc bs.ChuyenKhoa = N'Tai mũi họng' AND YEAR(kb.NgayKham) = 2024.",
                "solution": (
                    "SELECT DISTINCT bs.MaBS, bs.HoTenBS, bn.MaBN, bn.HoTenBN\n"
                    "FROM BACSI bs\n"
                    "JOIN KHAMBENH kb ON bs.MaBS = kb.MaBS\n"
                    "JOIN BENHNHAN bn ON kb.MaBN = bn.MaBN\n"
                    "WHERE bs.ChuyenKhoa = N'Tai mũi họng'\n"
                    "  AND YEAR(kb.NgayKham) = 2024;"
                ),
            },
            {
                "id": "3.2",
                "label": "Câu 3.2",
                "points": 1.0,
                "type": "select",
                "prompt": "Liệt kê các bệnh nhân (mã, họ tên) đã được khám bệnh trong năm 2024 nhưng không có đơn thuốc nào đã thanh toán có tổng tiền thanh toán từ 100,000 VNĐ trở lên.",
                "hint": "Tìm bệnh nhân có KHAMBENH năm 2024, rồi dùng NOT EXISTS (hoặc NOT IN) loại bệnh nhân có DONTHUOC với TinhTrangDT = N'Đã thanh toán' AND TongTienTT >= 100000.",
                "solution": (
                    "SELECT DISTINCT bn.MaBN, bn.HoTenBN\n"
                    "FROM BENHNHAN bn\n"
                    "JOIN KHAMBENH kb ON bn.MaBN = kb.MaBN\n"
                    "WHERE YEAR(kb.NgayKham) = 2024\n"
                    "  AND NOT EXISTS (\n"
                    "      SELECT 1\n"
                    "      FROM KHAMBENH kb2\n"
                    "      JOIN DONTHUOC dt ON kb2.MaKB = dt.MaKB\n"
                    "      WHERE kb2.MaBN = bn.MaBN\n"
                    "        AND dt.TinhTrangDT = N'Đã thanh toán'\n"
                    "        AND dt.TongTienTT >= 100000\n"
                    "  );"
                ),
            },
            {
                "id": "3.3",
                "label": "Câu 3.3",
                "points": 1.0,
                "type": "select",
                "prompt": "Tìm thông tin các đơn thuốc (mã đơn thuốc, mã khám bệnh) cấp trong năm 2024 đã được thanh toán và trong chi tiết đơn thuốc có tất cả các thuốc thuộc loại ‘Thuốc dị ứng’.",
                "hint": "Phép chia! Lọc NgayCapThuoc năm 2024, Đã thanh toán, LoaiThuoc = N'Thuốc dị ứng', rồi GROUP BY dt.MaDT, dt.MaKB HAVING COUNT(DISTINCT ct.MaThuoc) = (SELECT COUNT(*) FROM THUOC WHERE LoaiThuoc = N'Thuốc dị ứng').",
                "solution": (
                    "SELECT dt.MaDT, dt.MaKB\n"
                    "FROM DONTHUOC dt\n"
                    "JOIN CHITIETDT ct ON dt.MaDT = ct.MaDT\n"
                    "JOIN THUOC t ON ct.MaThuoc = t.MaThuoc\n"
                    "WHERE YEAR(dt.NgayCapThuoc) = 2024\n"
                    "  AND dt.TinhTrangDT = N'Đã thanh toán'\n"
                    "  AND t.LoaiThuoc = N'Thuốc dị ứng'\n"
                    "GROUP BY dt.MaDT, dt.MaKB\n"
                    "HAVING COUNT(DISTINCT ct.MaThuoc) = (\n"
                    "    SELECT COUNT(*)\n"
                    "    FROM THUOC\n"
                    "    WHERE LoaiThuoc = N'Thuốc dị ứng'\n"
                    ");"
                ),
            },
            {
                "id": "3.4",
                "label": "Câu 3.4",
                "points": 1.0,
                "type": "select",
                "prompt": "Với mỗi bệnh nhân không có thẻ bảo hiểm y tế, hãy cho biết số lượng đơn thuốc cấp trong năm 2024 đã được thanh toán. Thông tin hiển thị: Mã bệnh nhân, họ tên bệnh nhân, số lượng.",
                "hint": "Bệnh nhân không có thẻ BHYT (SoBHYT IS NULL). Dùng LEFT JOIN với bảng con đã lọc đơn thuốc năm 2024 đã thanh toán rồi COUNT(t.MaDT) để giữ bệnh nhân có 0 đơn!",
                "solution": (
                    "SELECT bn.MaBN, bn.HoTenBN, COUNT(dt_ok.MaDT) AS SoLuong\n"
                    "FROM BENHNHAN bn\n"
                    "LEFT JOIN (\n"
                    "    SELECT kb.MaBN, dt.MaDT\n"
                    "    FROM KHAMBENH kb\n"
                    "    JOIN DONTHUOC dt ON kb.MaKB = dt.MaKB\n"
                    "    WHERE YEAR(dt.NgayCapThuoc) = 2024\n"
                    "      AND dt.TinhTrangDT = N'Đã thanh toán'\n"
                    ") dt_ok ON bn.MaBN = dt_ok.MaBN\n"
                    "WHERE bn.SoBHYT IS NULL\n"
                    "GROUP BY bn.MaBN, bn.HoTenBN;"
                ),
            },
            {
                "id": "3.5",
                "label": "Câu 3.5",
                "points": 1.0,
                "type": "select",
                "prompt": "Trong các bệnh nhân có số lần khám bệnh ít nhất, tìm bệnh nhân (mã, họ tên) có tổng số tiền đã thanh toán cho các đơn thuốc cấp trong năm 2024 ít hơn 100,000 VNĐ.",
                "hint": "Dùng SELECT TOP 1 WITH TIES MaBN FROM KHAMBENH GROUP BY MaBN ORDER BY COUNT(MaKB) ASC trong IN (...), câu ngoài HAVING SUM(dt.TongTienTT) < 100000.",
                "solution": (
                    "SELECT bn.MaBN, bn.HoTenBN\n"
                    "FROM BENHNHAN bn\n"
                    "JOIN KHAMBENH kb ON bn.MaBN = kb.MaBN\n"
                    "JOIN DONTHUOC dt ON kb.MaKB = dt.MaKB\n"
                    "WHERE YEAR(dt.NgayCapThuoc) = 2024\n"
                    "  AND dt.TinhTrangDT = N'Đã thanh toán'\n"
                    "  AND bn.MaBN IN (\n"
                    "      SELECT TOP 1 WITH TIES MaBN\n"
                    "      FROM KHAMBENH\n"
                    "      GROUP BY MaBN\n"
                    "      ORDER BY COUNT(MaKB) ASC\n"
                    "  )\n"
                    "GROUP BY bn.MaBN, bn.HoTenBN\n"
                    "HAVING SUM(dt.TongTienTT) < 100000;"
                ),
            },
        ],
    },
    {
        "id": "qlkb_302",
        "code": "ĐỀ 302",
        "title": "Quản lý khám bệnh — Đề 302",
        "subtitle": "Đề thi thực hành CSDL UIT (HK1 2024–2025)",
        "db_key": "qlkb",
        "duration_minutes": 75,
        "questions": [
            dict(_CAU_1_QLKB),
            {
                "id": "2.1",
                "label": "Câu 2.1",
                "points": 0.5,
                "type": "check",
                "prompt": "Thời gian tái khám của khám bệnh có giá trị từ 0 đến 365 ngày.",
                "hint": "Dùng ALTER TABLE KHAMBENH ADD CONSTRAINT ... CHECK (TaiKham BETWEEN 0 AND 365).",
                "target_table": "KHAMBENH",
                "solution": "ALTER TABLE KHAMBENH\nADD CONSTRAINT CK_KHAMBENH_TAIKHAM CHECK (TaiKham BETWEEN 0 AND 365);",
                "valid_tests": [
                    {
                        "desc": "Biên dưới hợp lệ (TaiKham = 0)",
                        "sql": "UPDATE KHAMBENH SET TaiKham = 0 WHERE MaKB = 'KB001'",
                    },
                    {
                        "desc": "Biên trên hợp lệ (TaiKham = 365)",
                        "sql": "UPDATE KHAMBENH SET TaiKham = 365 WHERE MaKB = 'KB002'",
                    },
                ],
                "invalid_tests": [
                    {
                        "desc": "Giá trị âm (-1) phải bị chặn",
                        "sql": "UPDATE KHAMBENH SET TaiKham = -1 WHERE MaKB = 'KB001'",
                    },
                    {
                        "desc": "Lớn hơn 365 (366) phải bị chặn",
                        "sql": "UPDATE KHAMBENH SET TaiKham = 366 WHERE MaKB = 'KB002'",
                    },
                ],
            },
            {
                "id": "2.2",
                "label": "Câu 2.2",
                "points": 0.5,
                "type": "check",
                "prompt": "Đơn vị tính của thuốc chỉ nhận một trong các giá trị ‘viên’, ‘hộp’, ‘lọ’, ‘vỉ’.",
                "hint": "Dùng ALTER TABLE THUOC ADD CONSTRAINT ... CHECK (DVT IN (N'viên', N'hộp', N'lọ', N'vỉ')).",
                "target_table": "THUOC",
                "solution": "ALTER TABLE THUOC\nADD CONSTRAINT CK_THUOC_DVT CHECK (DVT IN (N'viên', N'hộp', N'lọ', N'vỉ'));",
                "valid_tests": [
                    {
                        "desc": "Giá trị hợp lệ N'vỉ'",
                        "sql": "INSERT INTO THUOC VALUES ('T9001', N'Thuốc Test 1', N'Kháng sinh', N'vỉ', 15000)",
                    },
                    {
                        "desc": "Giá trị hợp lệ N'lọ'",
                        "sql": "INSERT INTO THUOC VALUES ('T9002', N'Thuốc Test 2', N'Kháng sinh', N'lọ', 25000)",
                    },
                ],
                "invalid_tests": [
                    {
                        "desc": "Giá trị sai N'chai' phải bị chặn",
                        "sql": "INSERT INTO THUOC VALUES ('T9003', N'Thuốc Test 3', N'Kháng sinh', N'chai', 15000)",
                    },
                    {
                        "desc": "Giá trị sai N'ống' phải bị chặn",
                        "sql": "INSERT INTO THUOC VALUES ('T9004', N'Thuốc Test 4', N'Kháng sinh', N'ống', 25000)",
                    },
                ],
            },
            {
                "id": "2.3",
                "label": "Câu 2.3",
                "points": 1.0,
                "type": "trigger",
                "prompt": "Trị giá của đơn thuốc (TriGiaDT) được tính bằng tổng thành tiền (ThanhTien) của các chi tiết thuộc đơn thuốc đó. Hãy viết trigger để tạo ràng buộc trên cho thao tác xóa một chi tiết đơn thuốc.",
                "hint": "Gắn Trigger ON CHITIETDT FOR DELETE, cập nhật DONTHUOC dùng ISNULL(SUM(ct.ThanhTien), 0) và WHERE dt.MaDT IN (SELECT MaDT FROM deleted). Nhớ ISNULL để khi xóa hết chi tiết thì TriGiaDT = 0!",
                "target_table": "CHITIETDT",
                "expected_event": "DELETE",
                "mode": "aggregate_sync",
                "solution": (
                    "CREATE TRIGGER TRG_CHITIETDT_DELETE\n"
                    "ON CHITIETDT\n"
                    "FOR DELETE\n"
                    "AS\n"
                    "BEGIN\n"
                    "    UPDATE dt\n"
                    "    SET dt.TriGiaDT = (\n"
                    "        SELECT ISNULL(SUM(ct.ThanhTien), 0)\n"
                    "        FROM CHITIETDT ct\n"
                    "        WHERE ct.MaDT = dt.MaDT\n"
                    "    )\n"
                    "    FROM DONTHUOC dt\n"
                    "    WHERE dt.MaDT IN (SELECT MaDT FROM deleted);\n"
                    "END;"
                ),
                "aggregate_tests": [
                    {
                        "desc": "Xóa 1 dòng chi tiết đơn thuốc (xóa T0005 khỏi DT001)",
                        "sql": "DELETE FROM CHITIETDT WHERE MaDT = 'DT001' AND MaThuoc = 'T0005'",
                        "expectations": [
                            {
                                "verify_sql": "SELECT TriGiaDT FROM DONTHUOC WHERE MaDT = 'DT001'",
                                "expected": 120000,
                                "label": "TriGiaDT của DT001 phải giảm từ 150,000 xuống 120,000",
                            }
                        ],
                    },
                    {
                        "desc": "Xóa nhiều dòng chi tiết cùng 1 lệnh (DT003 và DT004)",
                        "sql": "DELETE FROM CHITIETDT WHERE (MaDT = 'DT003' AND MaThuoc = 'T0004') OR (MaDT = 'DT004' AND MaThuoc = 'T0001')",
                        "expectations": [
                            {
                                "verify_sql": "SELECT TriGiaDT FROM DONTHUOC WHERE MaDT = 'DT003'",
                                "expected": 70000,
                                "label": "TriGiaDT của DT003 phải giảm từ 120,000 xuống 70,000",
                            },
                            {
                                "verify_sql": "SELECT TriGiaDT FROM DONTHUOC WHERE MaDT = 'DT004'",
                                "expected": 80000,
                                "label": "TriGiaDT của DT004 phải giảm từ 100,000 xuống 80,000",
                            },
                        ],
                    },
                    {
                        "desc": "Xóa hết toàn bộ chi tiết của đơn DT002 (phải về 0, không bị NULL)",
                        "sql": "DELETE FROM CHITIETDT WHERE MaDT = 'DT002'",
                        "expectations": [
                            {
                                "verify_sql": "SELECT TriGiaDT FROM DONTHUOC WHERE MaDT = 'DT002'",
                                "expected": 0,
                                "label": "Khi xóa hết chi tiết của DT002, TriGiaDT phải bằng 0",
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
                "prompt": "Liệt kê thông tin các bệnh nhân (mã, họ tên) có địa chỉ ở ‘Tp.HCM’ cùng thông tin đơn thuốc (mã đơn thuốc, tổng tiền thanh toán) cấp trong năm 2024 của bệnh nhân đó.",
                "hint": "JOIN BENHNHAN -> KHAMBENH -> DONTHUOC, lọc bn.DiaChi = N'Tp.HCM' AND YEAR(dt.NgayCapThuoc) = 2024.",
                "solution": (
                    "SELECT bn.MaBN, bn.HoTenBN, dt.MaDT, dt.TongTienTT\n"
                    "FROM BENHNHAN bn\n"
                    "JOIN KHAMBENH kb ON bn.MaBN = kb.MaBN\n"
                    "JOIN DONTHUOC dt ON kb.MaKB = dt.MaKB\n"
                    "WHERE bn.DiaChi = N'Tp.HCM'\n"
                    "  AND YEAR(dt.NgayCapThuoc) = 2024;"
                ),
            },
            {
                "id": "3.2",
                "label": "Câu 3.2",
                "points": 1.0,
                "type": "select",
                "prompt": "Liệt kê các bệnh nhân (mã, họ tên) có tỷ lệ chi phí do bảo hiểm y tế chi trả từ 0.1 trở lên và được khám bởi bác sĩ thuộc cả hai chuyên khoa ‘Nội khoa’ và ‘Tai mũi họng’ trong năm 2024.",
                "hint": "Dùng INTERSECT giữa tập bệnh nhân khám 'Nội khoa' năm 2024 và tập bệnh nhân khám 'Tai mũi họng' năm 2024 (kèm bn.BHYTChiTra >= 0.1).",
                "solution": (
                    "SELECT bn.MaBN, bn.HoTenBN\n"
                    "FROM BENHNHAN bn\n"
                    "JOIN KHAMBENH kb ON bn.MaBN = kb.MaBN\n"
                    "JOIN BACSI bs ON kb.MaBS = bs.MaBS\n"
                    "WHERE bn.BHYTChiTra >= 0.1\n"
                    "  AND YEAR(kb.NgayKham) = 2024\n"
                    "  AND bs.ChuyenKhoa = N'Nội khoa'\n"
                    "INTERSECT\n"
                    "SELECT bn.MaBN, bn.HoTenBN\n"
                    "FROM BENHNHAN bn\n"
                    "JOIN KHAMBENH kb ON bn.MaBN = kb.MaBN\n"
                    "JOIN BACSI bs ON kb.MaBS = bs.MaBS\n"
                    "WHERE bn.BHYTChiTra >= 0.1\n"
                    "  AND YEAR(kb.NgayKham) = 2024\n"
                    "  AND bs.ChuyenKhoa = N'Tai mũi họng';"
                ),
            },
            {
                "id": "3.3",
                "label": "Câu 3.3",
                "points": 1.0,
                "type": "select",
                "prompt": "Tìm thông tin các thuốc (mã, tên thuốc) thuộc loại ‘Thuốc giảm đau’ có trong chi tiết của tất cả các đơn thuốc cấp vào ngày 01/12/2024 và đã được thanh toán.",
                "hint": "Phép chia! Lọc t.LoaiThuoc = N'Thuốc giảm đau', dt.NgayCapThuoc = '2024-12-01', dt.TinhTrangDT = N'Đã thanh toán', rồi so COUNT(DISTINCT dt.MaDT) với tổng số đơn thuốc ngày 2024-12-01 đã thanh toán.",
                "solution": (
                    "SELECT t.MaThuoc, t.TenThuoc\n"
                    "FROM THUOC t\n"
                    "JOIN CHITIETDT ct ON t.MaThuoc = ct.MaThuoc\n"
                    "JOIN DONTHUOC dt ON ct.MaDT = dt.MaDT\n"
                    "WHERE t.LoaiThuoc = N'Thuốc giảm đau'\n"
                    "  AND dt.NgayCapThuoc = '2024-12-01'\n"
                    "  AND dt.TinhTrangDT = N'Đã thanh toán'\n"
                    "GROUP BY t.MaThuoc, t.TenThuoc\n"
                    "HAVING COUNT(DISTINCT dt.MaDT) = (\n"
                    "    SELECT COUNT(*)\n"
                    "    FROM DONTHUOC\n"
                    "    WHERE NgayCapThuoc = '2024-12-01'\n"
                    "      AND TinhTrangDT = N'Đã thanh toán'\n"
                    ");"
                ),
            },
            {
                "id": "3.4",
                "label": "Câu 3.4",
                "points": 1.0,
                "type": "select",
                "prompt": "Với mỗi bác sĩ, hãy cho biết số lượt bệnh nhân có thẻ bảo hiểm y tế mà bác sĩ đó đã khám trong năm 2024. Thông tin hiển thị: Mã bác sĩ, họ tên bác sĩ, số lượt.",
                "hint": "Dùng LEFT JOIN từ BACSI sang bảng con (hoặc LEFT JOIN 2 tầng đều đặt điều kiện năm 2024 & SoBHYT IS NOT NULL ở ON) và COUNT(cột bên phải) để không mất bác sĩ có 0 lượt!",
                "solution": (
                    "SELECT bs.MaBS, bs.HoTenBS, COUNT(t.MaKB) AS SoLuot\n"
                    "FROM BACSI bs\n"
                    "LEFT JOIN (\n"
                    "    SELECT kb.MaKB, kb.MaBS\n"
                    "    FROM KHAMBENH kb\n"
                    "    JOIN BENHNHAN bn ON kb.MaBN = bn.MaBN\n"
                    "    WHERE YEAR(kb.NgayKham) = 2024\n"
                    "      AND bn.SoBHYT IS NOT NULL\n"
                    ") t ON bs.MaBS = t.MaBS\n"
                    "GROUP BY bs.MaBS, bs.HoTenBS;"
                ),
            },
            {
                "id": "3.5",
                "label": "Câu 3.5",
                "points": 1.0,
                "type": "select",
                "prompt": "Trong các bệnh nhân có số lần khám bệnh nhiều nhất, tìm bệnh nhân (mã, họ tên) có tổng số tiền đã thanh toán cho các đơn thuốc cấp trong năm 2024 nhiều hơn 250,000 VNĐ.",
                "hint": "Dùng SELECT TOP 1 WITH TIES MaBN FROM KHAMBENH GROUP BY MaBN ORDER BY COUNT(MaKB) DESC trong IN (...), câu ngoài HAVING SUM(dt.TongTienTT) > 250000.",
                "solution": (
                    "SELECT bn.MaBN, bn.HoTenBN\n"
                    "FROM BENHNHAN bn\n"
                    "JOIN KHAMBENH kb ON bn.MaBN = kb.MaBN\n"
                    "JOIN DONTHUOC dt ON kb.MaKB = dt.MaKB\n"
                    "WHERE YEAR(dt.NgayCapThuoc) = 2024\n"
                    "  AND dt.TinhTrangDT = N'Đã thanh toán'\n"
                    "  AND bn.MaBN IN (\n"
                    "      SELECT TOP 1 WITH TIES MaBN\n"
                    "      FROM KHAMBENH\n"
                    "      GROUP BY MaBN\n"
                    "      ORDER BY COUNT(MaKB) DESC\n"
                    "  )\n"
                    "GROUP BY bn.MaBN, bn.HoTenBN\n"
                    "HAVING SUM(dt.TongTienTT) > 250000;"
                ),
            },
        ],
    },
]
