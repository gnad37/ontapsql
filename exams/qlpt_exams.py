"""Exams 101 and 102 for UIT_PRACTICE_QLPT."""

from datasets.qlpt import DDL_SQL

_CAU_1_QLPT = {
    "id": "1",
    "label": "Câu 1",
    "points": 3.0,
    "type": "ddl",
    "prompt": "Tạo cơ sở dữ liệu tên “QLPT” bao gồm các quan hệ như bảng thuộc tính (xem tab Lược đồ). Khai báo đầy đủ khóa chính (PRIMARY KEY) và khóa ngoại (FOREIGN KEY) giữa các bảng.",
    "hint": "Tạo bảng cha trước, bảng con sau (PHONGTRO, CUDAN, DICHVU -> HOPDONG -> PHIEUTINHTIEN -> CHITIETTTDV), hoặc tạo cả 6 bảng rồi dùng ALTER TABLE ... ADD CONSTRAINT ... FOREIGN KEY. Bảng CHITIETTTDV có khóa chính phức hợp: PRIMARY KEY (MaPTT, MADV). Bạn có thể viết kèm CREATE DATABASE QLPT và USE QLPT bình thường.",
    "solution": DDL_SQL.strip(),
}

EXAMS_QLPT = [
    {
        "id": "qlpt_101",
        "code": "ĐỀ 101",
        "title": "Quản lý cho thuê phòng trọ — Đề 101",
        "subtitle": "Đề thi thực hành CSDL UIT (HK1 2024–2025)",
        "db_key": "qlpt",
        "duration_minutes": 75,
        "questions": [
            dict(_CAU_1_QLPT),
            {
                "id": "2.1",
                "label": "Câu 2.1",
                "points": 0.5,
                "type": "check",
                "prompt": "Diện tích của một căn phòng trọ có giá trị từ 10 đến 50 m².",
                "hint": "Dùng ALTER TABLE PHONGTRO ADD CONSTRAINT ... CHECK (DienTich >= 10 AND DienTich <= 50) (hoặc BETWEEN 10 AND 50).",
                "target_table": "PHONGTRO",
                "solution": "ALTER TABLE PHONGTRO\nADD CONSTRAINT CK_PHONGTRO_DIENTICH CHECK (DienTich BETWEEN 10 AND 50);",
                "valid_tests": [
                    {
                        "desc": "Biên dưới hợp lệ (DienTich = 10)",
                        "sql": "INSERT INTO PHONGTRO VALUES ('PT901', N'Test 10m2', 10, 2000000, N'Trống')",
                    },
                    {
                        "desc": "Biên trên hợp lệ (DienTich = 50)",
                        "sql": "INSERT INTO PHONGTRO VALUES ('PT902', N'Test 50m2', 50, 5000000, N'Trống')",
                    },
                ],
                "invalid_tests": [
                    {
                        "desc": "Nhỏ hơn 10 m² (DienTich = 9.5) phải bị chặn",
                        "sql": "INSERT INTO PHONGTRO VALUES ('PT903', N'Test 9.5m2', 9.5, 2000000, N'Trống')",
                    },
                    {
                        "desc": "Lớn hơn 50 m² (DienTich = 51) phải bị chặn",
                        "sql": "INSERT INTO PHONGTRO VALUES ('PT904', N'Test 51m2', 51, 8000000, N'Trống')",
                    },
                ],
            },
            {
                "id": "2.2",
                "label": "Câu 2.2",
                "points": 0.5,
                "type": "check",
                "prompt": "Tình trạng thanh toán của phiếu tính tiền chỉ nhận một trong hai giá trị ‘Chưa thanh toán’ hoặc ‘Đã thanh toán’.",
                "hint": "Dùng ALTER TABLE PHIEUTINHTIEN ADD CONSTRAINT ... CHECK (TinhTrangTT IN (N'Chưa thanh toán', N'Đã thanh toán')). Nhớ tiền tố N'...' trước chuỗi tiếng Việt!",
                "target_table": "PHIEUTINHTIEN",
                "solution": "ALTER TABLE PHIEUTINHTIEN\nADD CONSTRAINT CK_PTT_TINHTRANG CHECK (TinhTrangTT IN (N'Chưa thanh toán', N'Đã thanh toán'));",
                "valid_tests": [
                    {
                        "desc": "Giá trị hợp lệ N'Chưa thanh toán'",
                        "sql": "UPDATE PHIEUTINHTIEN SET TinhTrangTT = N'Chưa thanh toán' WHERE MaPTT = 'PTT01'",
                    },
                    {
                        "desc": "Giá trị hợp lệ N'Đã thanh toán'",
                        "sql": "UPDATE PHIEUTINHTIEN SET TinhTrangTT = N'Đã thanh toán' WHERE MaPTT = 'PTT03'",
                    },
                ],
                "invalid_tests": [
                    {
                        "desc": "Giá trị sai N'Đang xử lý' phải bị chặn",
                        "sql": "UPDATE PHIEUTINHTIEN SET TinhTrangTT = N'Đang xử lý' WHERE MaPTT = 'PTT01'",
                    },
                    {
                        "desc": "Giá trị sai N'Đã hủy' phải bị chặn",
                        "sql": "UPDATE PHIEUTINHTIEN SET TinhTrangTT = N'Đã hủy' WHERE MaPTT = 'PTT02'",
                    },
                ],
            },
            {
                "id": "2.3",
                "label": "Câu 2.3",
                "points": 1.0,
                "type": "trigger",
                "prompt": "Số tiền của mỗi dịch vụ đã sử dụng (ThanhTien) trong chi tiết tính tiền được tính bằng chỉ số đã sử dụng (ChiSoDV) nhân với đơn giá (DonGia) của dịch vụ đó. Hãy viết trigger để tạo ràng buộc trên cho thao tác thêm mới một chi tiết sử dụng dịch vụ.",
                "hint": "Gắn Trigger ON CHITIETTTDV FOR INSERT. Có thể tự tính lại ThanhTien = i.ChiSoDV * dv.DonGia (bằng UPDATE JOIN inserted) HOẶC kiểm tra IF EXISTS (... ThanhTien <> i.ChiSoDV * dv.DonGia) rồi ROLLBACK.",
                "target_table": "CHITIETTTDV",
                "expected_event": "INSERT",
                "mode": "calc_or_validate",
                "solution": (
                    "CREATE TRIGGER TRG_CHITIETTTDV_INSERT\n"
                    "ON CHITIETTTDV\n"
                    "FOR INSERT\n"
                    "AS\n"
                    "BEGIN\n"
                    "    UPDATE ct\n"
                    "    SET ct.ThanhTien = i.ChiSoDV * dv.DonGia\n"
                    "    FROM CHITIETTTDV ct\n"
                    "    JOIN inserted i ON ct.MaPTT = i.MaPTT AND ct.MADV = i.MADV\n"
                    "    JOIN DICHVU dv ON dv.MaDV = i.MADV;\n"
                    "END;"
                ),
                "probe_sql": "INSERT INTO CHITIETTTDV (MaPTT, MADV, ChiSoDV, ThanhTien) VALUES ('PTT03', 'DV001', 10, 999)",
                "probe_check_sql": "SELECT ThanhTien FROM CHITIETTTDV WHERE MaPTT = 'PTT03' AND MADV = 'DV001'",
                "probe_expected": 40000,
                "validation_tests": {
                    "valid_single": "INSERT INTO CHITIETTTDV (MaPTT, MADV, ChiSoDV, ThanhTien) VALUES ('PTT03', 'DV001', 10, 40000)",
                    "invalid_single": "INSERT INTO CHITIETTTDV (MaPTT, MADV, ChiSoDV, ThanhTien) VALUES ('PTT03', 'DV002', 5, 999)",
                    "valid_multi": "INSERT INTO CHITIETTTDV (MaPTT, MADV, ChiSoDV, ThanhTien) VALUES ('PTT03', 'DV003', 1, 150000), ('PTT03', 'DV004', 2, 240000)",
                    "invalid_multi": "INSERT INTO CHITIETTTDV (MaPTT, MADV, ChiSoDV, ThanhTien) VALUES ('PTT06', 'DV001', 5, 20000), ('PTT06', 'DV004', 1, 555)",
                    "invalid_multi_2": "INSERT INTO CHITIETTTDV (MaPTT, MADV, ChiSoDV, ThanhTien) VALUES ('PTT07', 'DV002', 2, 555), ('PTT07', 'DV004', 1, 120000)",
                },
                "auto_tests": {
                    "multi_sql": "INSERT INTO CHITIETTTDV (MaPTT, MADV, ChiSoDV, ThanhTien) VALUES ('PTT03', 'DV002', 5, 0), ('PTT03', 'DV004', 2, NULL)",
                    "multi_verify_sql": "SELECT MADV, ThanhTien FROM CHITIETTTDV WHERE MaPTT = 'PTT03' AND MADV IN ('DV002', 'DV004') ORDER BY MADV",
                    "multi_expected": [("DV002", 100000), ("DV004", 240000)],
                },
            },
            {
                "id": "3.1",
                "label": "Câu 3.1",
                "points": 1.0,
                "type": "select",
                "prompt": "Liệt kê thông tin các phòng trọ (mã, tên phòng) có giá thuê trên 5,000,000 VNĐ cùng với thông tin cư dân (mã, họ tên) đã ký hợp đồng thuê các phòng đó trong năm 2024.",
                "hint": "JOIN 3 bảng PHONGTRO -> HOPDONG -> CUDAN, lọc pt.GiaPT > 5000000 AND YEAR(hd.NgayKy) = 2024.",
                "solution": (
                    "SELECT pt.MaPT, pt.TenPT, cd.MaCD, cd.HoTen\n"
                    "FROM PHONGTRO pt\n"
                    "JOIN HOPDONG hd ON pt.MaPT = hd.MaPT\n"
                    "JOIN CUDAN cd ON hd.MaCD = cd.MaCD\n"
                    "WHERE pt.GiaPT > 5000000\n"
                    "  AND YEAR(hd.NgayKy) = 2024;"
                ),
            },
            {
                "id": "3.2",
                "label": "Câu 3.2",
                "points": 1.0,
                "type": "select",
                "prompt": "Liệt kê các dịch vụ (mã, tên dịch vụ) đã được thanh toán trong các phiếu tính tiền của cả hai tháng 11 và tháng 12 năm 2024 cho hợp đồng có mã ‘HD002’.",
                "hint": "Dùng INTERSECT (hoặc IN / EXISTS) giữa 2 tập dịch vụ: tháng 11/2024 và tháng 12/2024, nhớ lọc TinhTrangTT = N'Đã thanh toán' và MaHD = 'HD002'.",
                "solution": (
                    "SELECT dv.MaDV, dv.TenDV\n"
                    "FROM DICHVU dv\n"
                    "JOIN CHITIETTTDV ct ON dv.MaDV = ct.MADV\n"
                    "JOIN PHIEUTINHTIEN ptt ON ct.MaPTT = ptt.MaPTT\n"
                    "WHERE ptt.MaHD = 'HD002'\n"
                    "  AND ptt.TinhTrangTT = N'Đã thanh toán'\n"
                    "  AND YEAR(ptt.NgayTinhTien) = 2024\n"
                    "  AND MONTH(ptt.NgayTinhTien) = 11\n"
                    "INTERSECT\n"
                    "SELECT dv.MaDV, dv.TenDV\n"
                    "FROM DICHVU dv\n"
                    "JOIN CHITIETTTDV ct ON dv.MaDV = ct.MADV\n"
                    "JOIN PHIEUTINHTIEN ptt ON ct.MaPTT = ptt.MaPTT\n"
                    "WHERE ptt.MaHD = 'HD002'\n"
                    "  AND ptt.TinhTrangTT = N'Đã thanh toán'\n"
                    "  AND YEAR(ptt.NgayTinhTien) = 2024\n"
                    "  AND MONTH(ptt.NgayTinhTien) = 12;"
                ),
            },
            {
                "id": "3.3",
                "label": "Câu 3.3",
                "points": 1.0,
                "type": "select",
                "prompt": "Tìm thông tin các phiếu tính tiền (mã phiếu tính tiền, mã hợp đồng) trong năm 2024 và đã sử dụng tất cả các dịch vụ có đơn giá từ 150,000 VNĐ trở xuống.",
                "hint": "Phép chia! Có thể đếm GROUP BY ptt.MaPTT, ptt.MaHD với điều kiện dv.DonGia <= 150000 rồi HAVING COUNT(DISTINCT ct.MADV) = (SELECT COUNT(*) FROM DICHVU WHERE DonGia <= 150000), hoặc dùng NOT EXISTS 2 lớp.",
                "solution": (
                    "SELECT ptt.MaPTT, ptt.MaHD\n"
                    "FROM PHIEUTINHTIEN ptt\n"
                    "JOIN CHITIETTTDV ct ON ptt.MaPTT = ct.MaPTT\n"
                    "JOIN DICHVU dv ON ct.MADV = dv.MaDV\n"
                    "WHERE YEAR(ptt.NgayTinhTien) = 2024\n"
                    "  AND dv.DonGia <= 150000\n"
                    "GROUP BY ptt.MaPTT, ptt.MaHD\n"
                    "HAVING COUNT(DISTINCT ct.MADV) = (\n"
                    "    SELECT COUNT(*)\n"
                    "    FROM DICHVU\n"
                    "    WHERE DonGia <= 150000\n"
                    ");"
                ),
            },
            {
                "id": "3.4",
                "label": "Câu 3.4",
                "points": 1.0,
                "type": "select",
                "prompt": "Với mỗi hợp đồng, hãy cho biết số lượng phiếu tính tiền đã được thanh toán bằng phương thức ‘Chuyển khoản’ trong năm 2024. Thông tin hiển thị: Mã hợp đồng, mã cư dân, số lượng.",
                "hint": "Gặp 'Với mỗi hợp đồng' -> dùng LEFT JOIN với PHIEUTINHTIEN (nhớ đặt điều kiện Năm 2024, Đã thanh toán, Chuyển khoản ở ON hoặc trong bảng con, KHÔNG đặt ở WHERE) và COUNT(ptt.MaPTT)!",
                "solution": (
                    "SELECT hd.MaHD, hd.MaCD, COUNT(ptt.MaPTT) AS SoLuong\n"
                    "FROM HOPDONG hd\n"
                    "LEFT JOIN PHIEUTINHTIEN ptt\n"
                    "    ON hd.MaHD = ptt.MaHD\n"
                    "   AND YEAR(ptt.NgayTinhTien) = 2024\n"
                    "   AND ptt.TinhTrangTT = N'Đã thanh toán'\n"
                    "   AND ptt.PhuongThucTT = N'Chuyển khoản'\n"
                    "GROUP BY hd.MaHD, hd.MaCD;"
                ),
            },
            {
                "id": "3.5",
                "label": "Câu 3.5",
                "points": 1.0,
                "type": "select",
                "prompt": "Trong các cư dân có số lần ký hợp đồng nhiều nhất, tìm cư dân (mã, họ tên) có tổng số tiền đã thanh toán trong năm 2024 nhiều hơn 15,000,000 VNĐ.",
                "hint": "Dùng SELECT TOP 1 WITH TIES MaCD FROM HOPDONG GROUP BY MaCD ORDER BY COUNT(MaHD) DESC ở câu con IN (...), câu ngoài JOIN để tính HAVING SUM(ptt.TongTienTT) > 15000000.",
                "solution": (
                    "SELECT cd.MaCD, cd.HoTen\n"
                    "FROM CUDAN cd\n"
                    "JOIN HOPDONG hd ON cd.MaCD = hd.MaCD\n"
                    "JOIN PHIEUTINHTIEN ptt ON hd.MaHD = ptt.MaHD\n"
                    "WHERE YEAR(ptt.NgayTinhTien) = 2024\n"
                    "  AND ptt.TinhTrangTT = N'Đã thanh toán'\n"
                    "  AND cd.MaCD IN (\n"
                    "      SELECT TOP 1 WITH TIES MaCD\n"
                    "      FROM HOPDONG\n"
                    "      GROUP BY MaCD\n"
                    "      ORDER BY COUNT(MaHD) DESC\n"
                    "  )\n"
                    "GROUP BY cd.MaCD, cd.HoTen\n"
                    "HAVING SUM(ptt.TongTienTT) > 15000000;"
                ),
            },
        ],
    },
    {
        "id": "qlpt_102",
        "code": "ĐỀ 102",
        "title": "Quản lý cho thuê phòng trọ — Đề 102",
        "subtitle": "Đề thi thực hành CSDL UIT (HK1 2024–2025)",
        "db_key": "qlpt",
        "duration_minutes": 75,
        "questions": [
            dict(_CAU_1_QLPT),
            {
                "id": "2.1",
                "label": "Câu 2.1",
                "points": 0.5,
                "type": "check",
                "prompt": "Giá thuê phòng trọ có giá trị trong khoảng từ 500,000 VNĐ đến 20,000,000 VNĐ.",
                "hint": "Dùng ALTER TABLE PHONGTRO ADD CONSTRAINT ... CHECK (GiaPT BETWEEN 500000 AND 20000000).",
                "target_table": "PHONGTRO",
                "solution": "ALTER TABLE PHONGTRO\nADD CONSTRAINT CK_PHONGTRO_GIAPT CHECK (GiaPT BETWEEN 500000 AND 20000000);",
                "valid_tests": [
                    {
                        "desc": "Biên dưới hợp lệ (GiaPT = 500,000)",
                        "sql": "INSERT INTO PHONGTRO VALUES ('PT901', N'Test Min', 20, 500000, N'Trống')",
                    },
                    {
                        "desc": "Biên trên hợp lệ (GiaPT = 20,000,000)",
                        "sql": "INSERT INTO PHONGTRO VALUES ('PT902', N'Test Max', 40, 20000000, N'Trống')",
                    },
                ],
                "invalid_tests": [
                    {
                        "desc": "Thấp hơn 500,000 VNĐ (499,000) phải bị chặn",
                        "sql": "INSERT INTO PHONGTRO VALUES ('PT903', N'Test Low', 20, 499000, N'Trống')",
                    },
                    {
                        "desc": "Cao hơn 20,000,000 VNĐ (21,000,000) phải bị chặn",
                        "sql": "INSERT INTO PHONGTRO VALUES ('PT904', N'Test High', 40, 21000000, N'Trống')",
                    },
                ],
            },
            {
                "id": "2.2",
                "label": "Câu 2.2",
                "points": 0.5,
                "type": "check",
                "prompt": "Trạng thái cư dân chỉ nhận một trong hai giá trị ‘Đang ở’ hoặc ‘Đã rời đi’.",
                "hint": "Dùng ALTER TABLE CUDAN ADD CONSTRAINT ... CHECK (TrangThaiCD IN (N'Đang ở', N'Đã rời đi')).",
                "target_table": "CUDAN",
                "solution": "ALTER TABLE CUDAN\nADD CONSTRAINT CK_CUDAN_TRANGTHAI CHECK (TrangThaiCD IN (N'Đang ở', N'Đã rời đi'));",
                "valid_tests": [
                    {
                        "desc": "Giá trị hợp lệ N'Đang ở'",
                        "sql": "UPDATE CUDAN SET TrangThaiCD = N'Đang ở' WHERE MaCD = 'CD004'",
                    },
                    {
                        "desc": "Giá trị hợp lệ N'Đã rời đi'",
                        "sql": "UPDATE CUDAN SET TrangThaiCD = N'Đã rời đi' WHERE MaCD = 'CD001'",
                    },
                ],
                "invalid_tests": [
                    {
                        "desc": "Giá trị sai N'Tạm vắng' phải bị chặn",
                        "sql": "UPDATE CUDAN SET TrangThaiCD = N'Tạm vắng' WHERE MaCD = 'CD001'",
                    },
                    {
                        "desc": "Giá trị sai N'Đặt cọc' phải bị chặn",
                        "sql": "UPDATE CUDAN SET TrangThaiCD = N'Đặt cọc' WHERE MaCD = 'CD002'",
                    },
                ],
            },
            {
                "id": "2.3",
                "label": "Câu 2.3",
                "points": 1.0,
                "type": "trigger",
                "prompt": "Số tiền của mỗi dịch vụ đã sử dụng (ThanhTien) trong chi tiết tính tiền được tính bằng chỉ số đã sử dụng (ChiSoDV) nhân với đơn giá (DonGia) của dịch vụ đó. Hãy viết trigger để tạo ràng buộc trên cho thao tác sửa một chi tiết sử dụng dịch vụ.",
                "hint": "Gắn Trigger ON CHITIETTTDV FOR UPDATE. Tự tính lại ThanhTien = i.ChiSoDV * dv.DonGia (bằng UPDATE JOIN inserted) HOẶC kiểm tra IF EXISTS (... ThanhTien <> i.ChiSoDV * dv.DonGia) rồi ROLLBACK.",
                "target_table": "CHITIETTTDV",
                "expected_event": "UPDATE",
                "mode": "calc_or_validate",
                "solution": (
                    "CREATE TRIGGER TRG_CHITIETTTDV_UPDATE\n"
                    "ON CHITIETTTDV\n"
                    "FOR UPDATE\n"
                    "AS\n"
                    "BEGIN\n"
                    "    UPDATE ct\n"
                    "    SET ct.ThanhTien = i.ChiSoDV * dv.DonGia\n"
                    "    FROM CHITIETTTDV ct\n"
                    "    JOIN inserted i ON ct.MaPTT = i.MaPTT AND ct.MADV = i.MADV\n"
                    "    JOIN DICHVU dv ON dv.MaDV = i.MADV;\n"
                    "END;"
                ),
                "probe_sql": "UPDATE CHITIETTTDV SET ChiSoDV = 10, ThanhTien = 999 WHERE MaPTT = 'PTT12' AND MADV = 'DV001'",
                "probe_check_sql": "SELECT ThanhTien FROM CHITIETTTDV WHERE MaPTT = 'PTT12' AND MADV = 'DV001'",
                "probe_expected": 40000,
                "validation_tests": {
                    "valid_single": "UPDATE CHITIETTTDV SET ChiSoDV = 10, ThanhTien = 40000 WHERE MaPTT = 'PTT12' AND MADV = 'DV001'",
                    "invalid_single": "UPDATE CHITIETTTDV SET ChiSoDV = 10, ThanhTien = 999 WHERE MaPTT = 'PTT12' AND MADV = 'DV001'",
                    "valid_multi": "UPDATE CHITIETTTDV SET ChiSoDV = 2, ThanhTien = CASE MADV WHEN 'DV001' THEN 8000 WHEN 'DV002' THEN 40000 END WHERE MaPTT = 'PTT11'",
                    "invalid_multi": "UPDATE CHITIETTTDV SET ChiSoDV = 2, ThanhTien = CASE MADV WHEN 'DV001' THEN 8000 WHEN 'DV002' THEN 555 END WHERE MaPTT = 'PTT11'",
                    "invalid_multi_2": "UPDATE CHITIETTTDV SET ChiSoDV = 1, ThanhTien = CASE MADV WHEN 'DV001' THEN 555 WHEN 'DV004' THEN 120000 END WHERE MaPTT = 'PTT09'",
                },
                "auto_tests": {
                    "multi_sql": "UPDATE CHITIETTTDV SET ChiSoDV = 3 WHERE MaPTT = 'PTT11'",
                    "multi_verify_sql": "SELECT MADV, ThanhTien FROM CHITIETTTDV WHERE MaPTT = 'PTT11' ORDER BY MADV",
                    "multi_expected": [("DV001", 12000), ("DV002", 60000)],
                },
            },
            {
                "id": "3.1",
                "label": "Câu 3.1",
                "points": 1.0,
                "type": "select",
                "prompt": "Liệt kê thông tin các cư dân (mã, họ tên) cùng thông tin phòng trọ (mã, tên phòng) mà cư dân đó đã ký hợp đồng với trạng thái hợp đồng ‘Đã hết hạn’ trong năm 2024.",
                "hint": "JOIN CUDAN -> HOPDONG -> PHONGTRO, lọc hd.TrangThaiHD = N'Đã hết hạn' AND YEAR(hd.NgayKy) = 2024.",
                "solution": (
                    "SELECT cd.MaCD, cd.HoTen, pt.MaPT, pt.TenPT\n"
                    "FROM CUDAN cd\n"
                    "JOIN HOPDONG hd ON cd.MaCD = hd.MaCD\n"
                    "JOIN PHONGTRO pt ON hd.MaPT = pt.MaPT\n"
                    "WHERE hd.TrangThaiHD = N'Đã hết hạn'\n"
                    "  AND YEAR(hd.NgayKy) = 2024;"
                ),
            },
            {
                "id": "3.2",
                "label": "Câu 3.2",
                "points": 1.0,
                "type": "select",
                "prompt": "Tìm các hợp đồng (mã hợp đồng, mã phòng trọ) đã thanh toán các phiếu tính tiền trong năm 2024 nhưng không sử dụng dịch vụ nào có chỉ số từ 5 trở lên trong những chi tiết của phiếu tính tiền đó.",
                "hint": "Lấy hợp đồng có phiếu đã thanh toán năm 2024, sau đó dùng NOT EXISTS (hoặc NOT IN / EXCEPT) loại các hợp đồng có chi tiết phiếu năm 2024 đã thanh toán với ChiSoDV >= 5.",
                "solution": (
                    "SELECT DISTINCT hd.MaHD, hd.MaPT\n"
                    "FROM HOPDONG hd\n"
                    "JOIN PHIEUTINHTIEN ptt ON hd.MaHD = ptt.MaHD\n"
                    "WHERE YEAR(ptt.NgayTinhTien) = 2024\n"
                    "  AND ptt.TinhTrangTT = N'Đã thanh toán'\n"
                    "  AND NOT EXISTS (\n"
                    "      SELECT 1\n"
                    "      FROM PHIEUTINHTIEN ptt2\n"
                    "      JOIN CHITIETTTDV ct ON ptt2.MaPTT = ct.MaPTT\n"
                    "      WHERE ptt2.MaHD = hd.MaHD\n"
                    "        AND YEAR(ptt2.NgayTinhTien) = 2024\n"
                    "        AND ptt2.TinhTrangTT = N'Đã thanh toán'\n"
                    "        AND ct.ChiSoDV >= 5\n"
                    "  );"
                ),
            },
            {
                "id": "3.3",
                "label": "Câu 3.3",
                "points": 1.0,
                "type": "select",
                "prompt": "Tìm thông tin các dịch vụ (mã, tên dịch vụ) có đơn giá trên 10,000 VNĐ và có trong chi tiết của tất cả các phiếu tính tiền ngày 15/12/2024.",
                "hint": "Phép chia! Đếm số phiếu ngày '2024-12-15' mà dịch vụ đó xuất hiện = (SELECT COUNT(*) FROM PHIEUTINHTIEN WHERE NgayTinhTien = '2024-12-15'), nhớ lọc dv.DonGia > 10000.",
                "solution": (
                    "SELECT dv.MaDV, dv.TenDV\n"
                    "FROM DICHVU dv\n"
                    "JOIN CHITIETTTDV ct ON dv.MaDV = ct.MADV\n"
                    "JOIN PHIEUTINHTIEN ptt ON ct.MaPTT = ptt.MaPTT\n"
                    "WHERE dv.DonGia > 10000\n"
                    "  AND ptt.NgayTinhTien = '2024-12-15'\n"
                    "GROUP BY dv.MaDV, dv.TenDV\n"
                    "HAVING COUNT(DISTINCT ptt.MaPTT) = (\n"
                    "    SELECT COUNT(*)\n"
                    "    FROM PHIEUTINHTIEN\n"
                    "    WHERE NgayTinhTien = '2024-12-15'\n"
                    ");"
                ),
            },
            {
                "id": "3.4",
                "label": "Câu 3.4",
                "points": 1.0,
                "type": "select",
                "prompt": "Với mỗi hợp đồng đã hết hạn, hãy cho biết số lượng phiếu tính tiền trong năm 2024 đã được thanh toán. Thông tin hiển thị: Mã hợp đồng, mã cư dân, số lượng.",
                "hint": "FROM HOPDONG hd LEFT JOIN PHIEUTINHTIEN ptt ON ... (lọc năm 2024 & đã thanh toán ở ON), còn điều kiện bảng trái hd.TrangThaiHD = N'Đã hết hạn' đặt ở WHERE.",
                "solution": (
                    "SELECT hd.MaHD, hd.MaCD, COUNT(ptt.MaPTT) AS SoLuong\n"
                    "FROM HOPDONG hd\n"
                    "LEFT JOIN PHIEUTINHTIEN ptt\n"
                    "    ON hd.MaHD = ptt.MaHD\n"
                    "   AND YEAR(ptt.NgayTinhTien) = 2024\n"
                    "   AND ptt.TinhTrangTT = N'Đã thanh toán'\n"
                    "WHERE hd.TrangThaiHD = N'Đã hết hạn'\n"
                    "GROUP BY hd.MaHD, hd.MaCD;"
                ),
            },
            {
                "id": "3.5",
                "label": "Câu 3.5",
                "points": 1.0,
                "type": "select",
                "prompt": "Trong các cư dân có số lần ký hợp đồng ít nhất, tìm cư dân (mã, họ tên) có tổng số tiền đã thanh toán trong năm 2024 nhiều hơn 5,000,000 VNĐ.",
                "hint": "Dùng SELECT TOP 1 WITH TIES MaCD FROM HOPDONG GROUP BY MaCD ORDER BY COUNT(MaHD) ASC ở câu con IN (...).",
                "solution": (
                    "SELECT cd.MaCD, cd.HoTen\n"
                    "FROM CUDAN cd\n"
                    "JOIN HOPDONG hd ON cd.MaCD = hd.MaCD\n"
                    "JOIN PHIEUTINHTIEN ptt ON hd.MaHD = ptt.MaHD\n"
                    "WHERE YEAR(ptt.NgayTinhTien) = 2024\n"
                    "  AND ptt.TinhTrangTT = N'Đã thanh toán'\n"
                    "  AND cd.MaCD IN (\n"
                    "      SELECT TOP 1 WITH TIES MaCD\n"
                    "      FROM HOPDONG\n"
                    "      GROUP BY MaCD\n"
                    "      ORDER BY COUNT(MaHD) ASC\n"
                    "  )\n"
                    "GROUP BY cd.MaCD, cd.HoTen\n"
                    "HAVING SUM(ptt.TongTienTT) > 5000000;"
                ),
            },
        ],
    },
]
