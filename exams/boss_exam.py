"""Boss Exam (ĐỀ 601 🔥): 10 câu gài Trigger & GROUP BY trên CSDL QLDT."""

EXAMS_BOSS = [
    {
        "id": "qldt_601",
        "code": "ĐỀ 601 🔥",
        "title": "Quản lý đào tạo — ĐỀ 601 (Boss: 10 Câu Gài)",
        "subtitle": "Tổng hợp bẫy kinh điển: Trigger đa dòng/NULL & GROUP BY/DISTINCT/Phép chia",
        "db_key": "qldt",
        "duration_minutes": 90,
        "questions": [
            {
                "id": "1",
                "label": "Câu 1",
                "points": 1.0,
                "type": "trigger",
                "difficulty": "hard",
                "prompt": (
                    "Khi thêm (INSERT) hoặc cập nhật (UPDATE) kết quả thi trên bảng KETQUAHP, "
                    "điểm thi (DiemThi) và kết quả (KetQua) không được phép NULL, đồng thời phải nhất quán: "
                    "nếu DiemThi >= 5 thì KetQua phải là N'Đạt', nếu DiemThi < 5 thì KetQua phải là N'Không đạt'. "
                    "Hãy viết trigger trên KETQUAHP để kiểm tra ràng buộc này."
                ),
                "hint": (
                    "Bẫy NULL & nhiều dòng! Trong SQL Server, phép so sánh NULL >= 5 hoặc NULL <> N'Đạt' "
                    "đều ra UNKNOWN khiến WHERE bỏ lọt dòng NULL. Cần kiểm tra tường minh: "
                    "i.DiemThi IS NULL OR i.KetQua IS NULL OR (i.DiemThi >= 5 AND i.KetQua <> N'Đạt') "
                    "OR (i.DiemThi < 5 AND i.KetQua <> N'Không đạt')."
                ),
                "target_table": "KETQUAHP",
                "expected_event": "INSERT",
                "expected_events": ["INSERT", "UPDATE"],
                "mode": "validate_only",
                "solution": (
                    "CREATE TRIGGER TRG_KQHP_KETQUA\n"
                    "ON KETQUAHP\n"
                    "FOR INSERT, UPDATE\n"
                    "AS\n"
                    "BEGIN\n"
                    "    IF EXISTS (\n"
                    "        SELECT 1\n"
                    "        FROM inserted i\n"
                    "        WHERE i.DiemThi IS NULL\n"
                    "           OR i.KetQua IS NULL\n"
                    "           OR (i.DiemThi >= 5 AND i.KetQua <> N'Đạt')\n"
                    "           OR (i.DiemThi < 5 AND i.KetQua <> N'Không đạt')\n"
                    "    )\n"
                    "    BEGIN\n"
                    "        RAISERROR(N'Lỗi: DiemThi và KetQua không được NULL và phải nhất quán (Đạt >= 5, Không đạt < 5).', 16, 1)\n"
                    "        ROLLBACK TRANSACTION\n"
                    "    END\n"
                    "END;"
                ),
                "validation_cases": [
                    {
                        "desc": "INSERT nhiều dòng đúng biên (5.0 Đạt và 4.9 Không đạt) phải hợp lệ",
                        "sql": (
                            "INSERT INTO KETQUAHP VALUES "
                            "('LHP06', 'SV001', '2025-04-22', 5.0, N'Đạt'), "
                            "('LHP06', 'SV002', '2025-04-22', 4.9, N'Không đạt')"
                        ),
                        "should_succeed": True,
                    },
                    {
                        "desc": "INSERT nhiều dòng có 1 dòng đúng + 1 dòng sai (4.5 nhưng N'Đạt') phải ROLLBACK cả lô",
                        "sql": (
                            "INSERT INTO KETQUAHP VALUES "
                            "('LHP06', 'SV003', '2025-04-22', 8.0, N'Đạt'), "
                            "('LHP06', 'SV004', '2025-04-22', 4.5, N'Đạt')"
                        ),
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM KETQUAHP WHERE MaLHP = 'LHP06' AND MaSV IN ('SV003', 'SV004')",
                        "expected": 0,
                    },
                    {
                        "desc": "Bẫy NULL: INSERT có KetQua = NULL phải bị chặn & ROLLBACK",
                        "sql": "INSERT INTO KETQUAHP VALUES ('LHP06', 'SV003', '2025-04-22', 7.5, NULL)",
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM KETQUAHP WHERE MaLHP = 'LHP06' AND MaSV = 'SV003'",
                        "expected": 0,
                    },
                    {
                        "desc": "Bẫy NULL: INSERT có DiemThi = NULL phải bị chặn & ROLLBACK",
                        "sql": "INSERT INTO KETQUAHP VALUES ('LHP06', 'SV003', '2025-04-22', NULL, N'Đạt')",
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM KETQUAHP WHERE MaLHP = 'LHP06' AND MaSV = 'SV003'",
                        "expected": 0,
                    },
                    {
                        "desc": "UPDATE chỉ sửa DiemThi xuống 3.0 nhưng quên sửa KetQua phải bị chặn & ROLLBACK",
                        "sql": "UPDATE KETQUAHP SET DiemThi = 3.0 WHERE MaLHP = 'LHP01' AND MaSV = 'SV001'",
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM KETQUAHP WHERE MaLHP = 'LHP01' AND MaSV = 'SV001' AND DiemThi = 9.0 AND KetQua = N'Đạt'",
                        "expected": 1,
                    },
                    {
                        "desc": "UPDATE sửa đồng bộ cả DiemThi và KetQua (4.0 Không đạt -> 6.5 Đạt) phải hợp lệ",
                        "sql": "UPDATE KETQUAHP SET DiemThi = 6.5, KetQua = N'Đạt' WHERE MaLHP = 'LHP02' AND MaSV = 'SV002'",
                        "should_succeed": True,
                    },
                    {
                        "desc": "Bẫy NULL khi UPDATE: sửa KetQua thành NULL phải bị chặn & ROLLBACK",
                        "sql": "UPDATE KETQUAHP SET KetQua = NULL WHERE MaLHP = 'LHP01' AND MaSV = 'SV002'",
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM KETQUAHP WHERE MaLHP = 'LHP01' AND MaSV = 'SV002' AND KetQua = N'Đạt'",
                        "expected": 1,
                    },
                ],
            },
            {
                "id": "2",
                "label": "Câu 2",
                "points": 1.0,
                "type": "trigger",
                "difficulty": "hard",
                "prompt": (
                    "Tổng tín chỉ tích lũy (TongTinChi) của mỗi sinh viên trong SINHVIEN phải luôn bằng tổng số tín chỉ "
                    "của các học phần khác nhau (MaHP) mà sinh viên đó đã thi đạt (DiemThi >= 5) "
                    "(mỗi học phần chỉ tính tín chỉ 1 lần dù sinh viên học/thi đạt ở nhiều lớp học phần khác nhau). "
                    "Hãy viết trigger trên KETQUAHP để tự động đồng bộ TongTinChi cho cả 3 thao tác thêm, sửa, xóa."
                ),
                "hint": (
                    "Bẫy kép! (1) Phải lọc DISTINCT MaHP khi tính tổng tín chỉ (tránh đếm trùng nếu học cải thiện cùng MaHP ở lớp khác). "
                    "(2) Phải bọc ISNULL(..., 0) để khi xóa hết kết quả thì TongTinChi về 0 thay vì NULL. "
                    "(3) Phải cập nhật cho tập MaSV từ inserted UNION deleted."
                ),
                "target_table": "KETQUAHP",
                "expected_event": "INSERT",
                "expected_events": ["INSERT", "UPDATE", "DELETE"],
                "mode": "aggregate_sync",
                "solution": (
                    "CREATE TRIGGER TRG_KQHP_TONGTC\n"
                    "ON KETQUAHP\n"
                    "FOR INSERT, UPDATE, DELETE\n"
                    "AS\n"
                    "BEGIN\n"
                    "    UPDATE sv\n"
                    "    SET sv.TongTinChi = ISNULL((\n"
                    "        SELECT SUM(hp.SoTC)\n"
                    "        FROM HOCPHAN hp\n"
                    "        WHERE hp.MaHP IN (\n"
                    "            SELECT lhp.MaHP\n"
                    "            FROM KETQUAHP kq\n"
                    "            JOIN LOPHOCPHAN lhp ON kq.MaLHP = lhp.MaLHP\n"
                    "            WHERE kq.MaSV = sv.MaSV AND kq.DiemThi >= 5\n"
                    "        )\n"
                    "    ), 0)\n"
                    "    FROM SINHVIEN sv\n"
                    "    WHERE sv.MaSV IN (\n"
                    "        SELECT MaSV FROM inserted\n"
                    "        UNION\n"
                    "        SELECT MaSV FROM deleted\n"
                    "    );\n"
                    "END;"
                ),
                "aggregate_tests": [
                    {
                        "desc": "INSERT nhiều dòng gồm cả Không đạt (<5) và Đạt (>=5) cho SV006 và SV002",
                        "sql": (
                            "INSERT INTO KETQUAHP VALUES "
                            "('LHP06', 'SV006', '2025-04-21', 4.5, N'Không đạt'), "
                            "('LHP05', 'SV006', '2025-04-21', 8.0, N'Đạt'), "
                            "('LHP06', 'SV002', '2025-04-21', 7.0, N'Đạt')"
                        ),
                        "expectations": [
                            {
                                "verify_sql": "SELECT TongTinChi FROM SINHVIEN WHERE MaSV = 'SV006'",
                                "expected": 4,
                                "label": "TongTinChi của SV006 chỉ tính HP005 (4TC), bỏ qua LHP06 điểm 4.5",
                            },
                            {
                                "verify_sql": "SELECT TongTinChi FROM SINHVIEN WHERE MaSV = 'SV002'",
                                "expected": 11,
                                "label": "TongTinChi của SV002 tăng từ 8 lên 11 (thêm HP006 3TC)",
                            },
                        ],
                    },
                    {
                        "desc": "Bẫy học cải thiện: INSERT SV001 thi đạt lại HP001 ở lớp LHP99 -> TongTinChi không được cộng trùng",
                        "sql": (
                            "INSERT INTO LOPHOCPHAN VALUES ('LHP99', 'HP001', 'GV002', 2, 2024, '2025-01-10', '2025-04-20', 0); "
                            "INSERT INTO KETQUAHP VALUES ('LHP99', 'SV001', '2025-04-22', 9.5, N'Đạt');"
                        ),
                        "expectations": [
                            {
                                "verify_sql": "SELECT TongTinChi FROM SINHVIEN WHERE MaSV = 'SV001'",
                                "expected": 12,
                                "label": "SV001 đã đạt HP001 ở LHP01 nên TongTinChi vẫn phải giữ 12 (không cộng thành 16)",
                            }
                        ],
                    },
                    {
                        "desc": "UPDATE chuyển sở hữu kết quả LHP04 từ SV004 sang SV006 (phải cập nhật cả SV cũ lẫn SV mới)",
                        "sql": "UPDATE KETQUAHP SET MaSV = 'SV006' WHERE MaLHP = 'LHP04' AND MaSV = 'SV004'",
                        "expectations": [
                            {
                                "verify_sql": "SELECT TongTinChi FROM SINHVIEN WHERE MaSV = 'SV004'",
                                "expected": 4,
                                "label": "TongTinChi của SV004 giảm từ 7 xuống 4",
                            },
                            {
                                "verify_sql": "SELECT TongTinChi FROM SINHVIEN WHERE MaSV = 'SV006'",
                                "expected": 7,
                                "label": "TongTinChi của SV006 tăng từ 4 lên 7",
                            },
                        ],
                    },
                    {
                        "desc": "Bẫy ISNULL: DELETE toàn bộ kết quả của SV006 -> TongTinChi phải về 0 (không được NULL)",
                        "sql": "DELETE FROM KETQUAHP WHERE MaSV = 'SV006'",
                        "expectations": [
                            {
                                "verify_sql": "SELECT TongTinChi FROM SINHVIEN WHERE MaSV = 'SV006'",
                                "expected": 0,
                                "label": "TongTinChi của SV006 sau khi xóa hết phải bằng 0 (ISNULL)",
                            }
                        ],
                    },
                ],
            },
            {
                "id": "3",
                "label": "Câu 3",
                "points": 1.0,
                "type": "trigger",
                "difficulty": "hard",
                "prompt": (
                    "Không được phép sửa khoa (MaKhoa) của một giảng viên trên bảng GIANGVIEN nếu giảng viên đó "
                    "đang được phân công giảng dạy ít nhất một lớp học phần có học phần không thuộc khoa mới đó. "
                    "Hãy viết trigger trên GIANGVIEN cho thao tác sửa (UPDATE)."
                ),
                "hint": (
                    "Gắn Trigger ON GIANGVIEN FOR UPDATE. Dùng INNER JOIN inserted i -> LOPHOCPHAN lhp -> HOCPHAN hp "
                    "và kiểm tra WHERE i.MaKhoa <> hp.MaKhoa. Giảng viên chưa dạy lớp nào (như GV002) hoặc sửa cột khác (HoTenGV) "
                    "sẽ không dính điều kiện vi phạm và phải được phép sửa!"
                ),
                "target_table": "GIANGVIEN",
                "expected_event": "UPDATE",
                "expected_events": ["UPDATE"],
                "mode": "validate_only",
                "solution": (
                    "CREATE TRIGGER TRG_GV_SUAKHOA\n"
                    "ON GIANGVIEN\n"
                    "FOR UPDATE\n"
                    "AS\n"
                    "BEGIN\n"
                    "    IF EXISTS (\n"
                    "        SELECT 1\n"
                    "        FROM inserted i\n"
                    "        JOIN LOPHOCPHAN lhp ON i.MaGV = lhp.MaGV\n"
                    "        JOIN HOCPHAN hp ON lhp.MaHP = hp.MaHP\n"
                    "        WHERE i.MaKhoa <> hp.MaKhoa\n"
                    "    )\n"
                    "    BEGIN\n"
                    "        RAISERROR(N'Lỗi: Giảng viên đang dạy học phần thuộc khoa cũ nên không thể chuyển khoa.', 16, 1)\n"
                    "        ROLLBACK TRANSACTION\n"
                    "    END\n"
                    "END;"
                ),
                "validation_cases": [
                    {
                        "desc": "Sửa cột khác (HoTenGV) của giảng viên đang dạy lớp (GV001) phải hợp lệ",
                        "sql": "UPDATE GIANGVIEN SET HoTenGV = N'Nguyễn Văn An (PGS)' WHERE MaGV = 'GV001'",
                        "should_succeed": True,
                    },
                    {
                        "desc": "Chuyển khoa giảng viên chưa dạy lớp nào (GV002: KHMT -> HTTT) phải hợp lệ",
                        "sql": "UPDATE GIANGVIEN SET MaKhoa = 'HTTT' WHERE MaGV = 'GV002'",
                        "should_succeed": True,
                    },
                    {
                        "desc": "Chuyển khoa giảng viên đang dạy HP khoa cũ (GV001 dạy HP001 KHMT -> HTTT) phải bị chặn",
                        "sql": "UPDATE GIANGVIEN SET MaKhoa = 'HTTT' WHERE MaGV = 'GV001'",
                        "should_succeed": False,
                        "verify_sql": "SELECT MaKhoa FROM GIANGVIEN WHERE MaGV = 'GV001'",
                        "expected": "KHMT",
                    },
                    {
                        "desc": "UPDATE nhiều dòng (GV002 hợp lệ + GV003 đang dạy HP003 HTTT -> CNPM) phải ROLLBACK cả lô",
                        "sql": "UPDATE GIANGVIEN SET MaKhoa = 'CNPM' WHERE MaGV IN ('GV002', 'GV003')",
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM GIANGVIEN WHERE (MaGV = 'GV002' AND MaKhoa = 'HTTT') AND EXISTS (SELECT 1 FROM GIANGVIEN WHERE MaGV = 'GV003' AND MaKhoa = 'HTTT')",
                        "expected": 1,
                    },
                ],
            },
            {
                "id": "4",
                "label": "Câu 4",
                "points": 1.0,
                "type": "trigger",
                "difficulty": "hard",
                "prompt": (
                    "Mỗi sinh viên chỉ được đăng ký/dự thi tối đa 12 tín chỉ trong cùng một học kỳ của một năm học "
                    "(cùng HocKy và NamHoc) trên bảng KETQUAHP. Hãy viết trigger trên KETQUAHP cho thao tác thêm và sửa."
                ),
                "hint": (
                    "Bẫy kép! (1) Phải GROUP BY cả (MaSV, HocKy, NamHoc) — không được gộp hết mọi học kỳ của SV! "
                    "(2) Khi inserted có nhiều lớp trong cùng (MaSV, HocKy, NamHoc), không được JOIN thẳng inserted vào KETQUAHP "
                    "mà quên DISTINCT cặp (MaSV, HocKy, NamHoc) (nếu không tổng bị nhân đôi!)."
                ),
                "target_table": "KETQUAHP",
                "expected_event": "INSERT",
                "expected_events": ["INSERT", "UPDATE"],
                "mode": "validate_only",
                "solution": (
                    "CREATE TRIGGER TRG_KQHP_MAX12TC\n"
                    "ON KETQUAHP\n"
                    "FOR INSERT, UPDATE\n"
                    "AS\n"
                    "BEGIN\n"
                    "    IF EXISTS (\n"
                    "        SELECT 1\n"
                    "        FROM (\n"
                    "            SELECT DISTINCT i.MaSV, lhp_i.HocKy, lhp_i.NamHoc\n"
                    "            FROM inserted i\n"
                    "            JOIN LOPHOCPHAN lhp_i ON i.MaLHP = lhp_i.MaLHP\n"
                    "        ) t\n"
                    "        JOIN KETQUAHP kq ON kq.MaSV = t.MaSV\n"
                    "        JOIN LOPHOCPHAN lhp ON kq.MaLHP = lhp.MaLHP\n"
                    "            AND lhp.HocKy = t.HocKy\n"
                    "            AND lhp.NamHoc = t.NamHoc\n"
                    "        JOIN HOCPHAN hp ON lhp.MaHP = hp.MaHP\n"
                    "        GROUP BY t.MaSV, t.HocKy, t.NamHoc\n"
                    "        HAVING SUM(hp.SoTC) > 12\n"
                    "    )\n"
                    "    BEGIN\n"
                    "        RAISERROR(N'Lỗi: Sinh viên vượt quá 12 tín chỉ trong cùng một học kỳ.', 16, 1)\n"
                    "        ROLLBACK TRANSACTION\n"
                    "    END\n"
                    "END;"
                ),
                "validation_cases": [
                    {
                        "desc": "SV001 đã có 12TC ở HK1-2024, thêm 2 lớp ở HK2-2024 (LHP05 4TC + LHP06 3TC = 7TC <= 12) phải hợp lệ",
                        "sql": (
                            "INSERT INTO KETQUAHP VALUES "
                            "('LHP05', 'SV001', '2025-04-21', 8.0, N'Đạt'), "
                            "('LHP06', 'SV001', '2025-04-22', 7.5, N'Đạt')"
                        ),
                        "should_succeed": True,
                    },
                    {
                        "desc": "Thêm LHP04 (HK1-2024, 3TC) cho SV001 (HK1 đã 12TC -> 15TC > 12) phải bị chặn",
                        "sql": "INSERT INTO KETQUAHP VALUES ('LHP04', 'SV001', '2024-12-06', 7.0, N'Đạt')",
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM KETQUAHP WHERE MaLHP = 'LHP04' AND MaSV = 'SV001'",
                        "expected": 0,
                    },
                    {
                        "desc": "INSERT nhiều sinh viên (SV005 7TC hợp lệ + SV002 15TC vượt trần) phải ROLLBACK cả lô",
                        "sql": (
                            "INSERT INTO KETQUAHP VALUES "
                            "('LHP04', 'SV005', '2024-12-06', 7.5, N'Đạt'), "
                            "('LHP04', 'SV002', '2024-12-06', 7.5, N'Đạt')"
                        ),
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM KETQUAHP WHERE MaLHP = 'LHP04' AND MaSV IN ('SV005', 'SV002')",
                        "expected": 0,
                    },
                    {
                        "desc": "Thêm LHP01 (HK1-2024, 4TC) cho SV004 (7 + 4 = 11TC <= 12) phải hợp lệ",
                        "sql": "INSERT INTO KETQUAHP VALUES ('LHP01', 'SV004', '2024-12-05', 8.0, N'Đạt')",
                        "should_succeed": True,
                    },
                    {
                        "desc": "UPDATE chuyển LHP04 của SV003 sang SV001 (HK1-2024 -> 15TC > 12) phải bị chặn",
                        "sql": "UPDATE KETQUAHP SET MaSV = 'SV001' WHERE MaLHP = 'LHP04' AND MaSV = 'SV003'",
                        "should_succeed": False,
                        "verify_sql": "SELECT COUNT(*) FROM KETQUAHP WHERE MaLHP = 'LHP04' AND MaSV = 'SV003'",
                        "expected": 1,
                    },
                    {
                        "desc": "UPDATE chuyển LHP04 (3TC) của SV003 sang LHP02 (4TC) -> HK1-2024 đúng biên 12TC phải hợp lệ",
                        "sql": "UPDATE KETQUAHP SET MaLHP = 'LHP02' WHERE MaLHP = 'LHP04' AND MaSV = 'SV003'",
                        "should_succeed": True,
                    },
                ],
            },
            {
                "id": "5",
                "label": "Câu 5",
                "points": 1.0,
                "type": "select",
                "difficulty": "hard",
                "prompt": (
                    "Liệt kê các cặp giảng viên và sinh viên sao cho giảng viên thuộc khoa 'Hệ thống thông tin' "
                    "đã từng giảng dạy cho sinh viên thuộc khoa 'Khoa học máy tính' trong năm học 2024 (NamHoc = 2024) "
                    "(dù kết quả đạt hay không đạt). Loại bỏ các dòng trùng lặp. Thông tin hiển thị: MaGV, HoTenGV, MaSV, HoTenSV."
                ),
                "hint": (
                    "Bẫy JOIN 2 lần cùng bảng KHOABM! Phải tách 2 bí danh khác nhau: "
                    "KHOABM k_gv ON gv.MaKhoa = k_gv.MaKhoa và KHOABM k_sv ON sv.MaKhoa = k_sv.MaKhoa, đồng thời dùng DISTINCT."
                ),
                "solution": (
                    "SELECT DISTINCT gv.MaGV, gv.HoTenGV, sv.MaSV, sv.HoTenSV\n"
                    "FROM KETQUAHP kq\n"
                    "JOIN LOPHOCPHAN lhp ON kq.MaLHP = lhp.MaLHP\n"
                    "JOIN GIANGVIEN gv ON lhp.MaGV = gv.MaGV\n"
                    "JOIN KHOABM k_gv ON gv.MaKhoa = k_gv.MaKhoa\n"
                    "JOIN SINHVIEN sv ON kq.MaSV = sv.MaSV\n"
                    "JOIN KHOABM k_sv ON sv.MaKhoa = k_sv.MaKhoa\n"
                    "WHERE lhp.NamHoc = 2024\n"
                    "  AND k_gv.TenKhoa = N'Hệ thống thông tin'\n"
                    "  AND k_sv.TenKhoa = N'Khoa học máy tính';"
                ),
            },
            {
                "id": "6",
                "label": "Câu 6",
                "points": 1.0,
                "type": "select",
                "difficulty": "hard",
                "prompt": (
                    "Với mỗi giảng viên hiện có trong hệ thống (kể cả giảng viên chưa dạy lớp nào trong năm học 2024), "
                    "hãy đếm số lượng sinh viên KHÁC NHAU đã từng học các lớp học phần do giảng viên đó phụ trách trong năm học 2024 "
                    "(NamHoc = 2024). Thông tin hiển thị: MaGV, HoTenGV, SoSVKhacNhau."
                ),
                "hint": (
                    "Bẫy LEFT JOIN + DISTINCT! Nếu lọc WHERE lhp.NamHoc = 2024 ở ngoài sẽ mất GV002 (chưa dạy lớp nào). "
                    "Cần lọc NamHoc = 2024 trong subquery (hoặc mệnh đề ON) rồi dùng COUNT(DISTINCT t.MaSV) để tránh đếm SV học 2 lớp của cùng GV."
                ),
                "solution": (
                    "SELECT gv.MaGV, gv.HoTenGV, COUNT(DISTINCT t.MaSV) AS SoSVKhacNhau\n"
                    "FROM GIANGVIEN gv\n"
                    "LEFT JOIN (\n"
                    "    SELECT lhp.MaGV, kq.MaSV\n"
                    "    FROM LOPHOCPHAN lhp\n"
                    "    JOIN KETQUAHP kq ON lhp.MaLHP = kq.MaLHP\n"
                    "    WHERE lhp.NamHoc = 2024\n"
                    ") t ON gv.MaGV = t.MaGV\n"
                    "GROUP BY gv.MaGV, gv.HoTenGV;"
                ),
            },
            {
                "id": "7",
                "label": "Câu 7",
                "points": 1.0,
                "type": "select",
                "difficulty": "hard",
                "prompt": (
                    "Tìm các sinh viên đã dự thi học phần thuộc ít nhất 2 khoa khác nhau (dựa theo HOCPHAN.MaKhoa) "
                    "và có điểm thi trung bình (DiemThi) từ 7.0 trở lên. Thông tin hiển thị: MaSV, HoTenSV, SoKhoaDaHoc."
                ),
                "hint": (
                    "Dùng HOCPHAN.MaKhoa (không phải SINHVIEN.MaKhoa!), nhớ COUNT(DISTINCT hp.MaKhoa) ở cả SELECT và HAVING "
                    "để tránh đếm trùng khi sinh viên học nhiều học phần của cùng một khoa."
                ),
                "solution": (
                    "SELECT sv.MaSV, sv.HoTenSV, COUNT(DISTINCT hp.MaKhoa) AS SoKhoaDaHoc\n"
                    "FROM SINHVIEN sv\n"
                    "JOIN KETQUAHP kq ON sv.MaSV = kq.MaSV\n"
                    "JOIN LOPHOCPHAN lhp ON kq.MaLHP = lhp.MaLHP\n"
                    "JOIN HOCPHAN hp ON lhp.MaHP = hp.MaHP\n"
                    "GROUP BY sv.MaSV, sv.HoTenSV\n"
                    "HAVING COUNT(DISTINCT hp.MaKhoa) >= 2\n"
                    "   AND AVG(kq.DiemThi) >= 7.0;"
                ),
            },
            {
                "id": "8",
                "label": "Câu 8",
                "points": 1.0,
                "type": "select",
                "difficulty": "hard",
                "prompt": (
                    "Tìm các học phần (MaHP, TenHP) mà TẤT CẢ sinh viên thuộc khoa 'Hệ thống thông tin' "
                    "đều đã từng thi đạt (DiemThi >= 5)."
                ),
                "hint": (
                    "Phép chia ngược! Nếu quên lọc k.TenKhoa = N'Hệ thống thông tin' cho sv.MaKhoa ở câu ngoài, "
                    "HP002 (có 2 SV khoa khác là SV001 và SV005 thi đạt) sẽ đếm nhầm bằng 2 rồi lọt kết quả!"
                ),
                "solution": (
                    "SELECT hp.MaHP, hp.TenHP\n"
                    "FROM HOCPHAN hp\n"
                    "JOIN LOPHOCPHAN lhp ON hp.MaHP = lhp.MaHP\n"
                    "JOIN KETQUAHP kq ON lhp.MaLHP = kq.MaLHP\n"
                    "JOIN SINHVIEN sv ON kq.MaSV = sv.MaSV\n"
                    "JOIN KHOABM k ON sv.MaKhoa = k.MaKhoa\n"
                    "WHERE kq.DiemThi >= 5\n"
                    "  AND k.TenKhoa = N'Hệ thống thông tin'\n"
                    "GROUP BY hp.MaHP, hp.TenHP\n"
                    "HAVING COUNT(DISTINCT sv.MaSV) = (\n"
                    "    SELECT COUNT(*)\n"
                    "    FROM SINHVIEN sv2\n"
                    "    JOIN KHOABM k2 ON sv2.MaKhoa = k2.MaKhoa\n"
                    "    WHERE k2.TenKhoa = N'Hệ thống thông tin'\n"
                    ");"
                ),
            },
            {
                "id": "9",
                "label": "Câu 9",
                "points": 1.0,
                "type": "select",
                "difficulty": "hard",
                "prompt": (
                    "Tìm khoa/bộ môn (MaKhoa, TenKhoa) có tổng số lượt thi đạt (DiemThi >= 5) của các học phần "
                    "do khoa đó phụ trách trong năm học 2024 (NamHoc = 2024) là ÍT NHẤT (tính cả khoa có 0 lượt thi đạt)."
                ),
                "hint": (
                    "Bẫy ba tầng: (1) Nếu dùng INNER JOIN sẽ mất KTMT (0 lượt) và trả nhầm CNPM (1 lượt). "
                    "(2) Lọc NamHoc = 2024 và DiemThi >= 5 trong subquery trước khi LEFT JOIN. "
                    "(3) Phải ORDER BY COUNT(t.MaSV) ASC thay vì COUNT(*) ASC (vì COUNT(*) biến KTMT thành 1 giống CNPM!)."
                ),
                "solution": (
                    "SELECT TOP 1 WITH TIES k.MaKhoa, k.TenKhoa\n"
                    "FROM KHOABM k\n"
                    "LEFT JOIN (\n"
                    "    SELECT hp.MaKhoa, kq.MaSV\n"
                    "    FROM HOCPHAN hp\n"
                    "    JOIN LOPHOCPHAN lhp ON hp.MaHP = lhp.MaHP\n"
                    "    JOIN KETQUAHP kq ON lhp.MaLHP = kq.MaLHP\n"
                    "    WHERE lhp.NamHoc = 2024\n"
                    "      AND kq.DiemThi >= 5\n"
                    ") t ON k.MaKhoa = t.MaKhoa\n"
                    "GROUP BY k.MaKhoa, k.TenKhoa\n"
                    "ORDER BY COUNT(t.MaSV) ASC;"
                ),
            },
            {
                "id": "10",
                "label": "Câu 10",
                "points": 1.0,
                "type": "select",
                "difficulty": "hard",
                "prompt": (
                    "Với mỗi khoa đã có lớp học phần có sinh viên dự thi, hãy tìm lớp học phần có điểm thi trung bình "
                    "(DiemThi) cao nhất của khoa đó (dựa theo khoa phụ trách học phần HOCPHAN.MaKhoa; liệt kê tất cả nếu đồng điểm). "
                    "Thông tin hiển thị: MaKhoa, MaLHP, TenHP, DiemTB."
                ),
                "hint": (
                    "Dạng Max-per-group kết hợp GROUP BY nhiều tầng: dùng CTE (hoặc subquery) tính AVG(kq.DiemThi) "
                    "theo từng (hp.MaKhoa, lhp.MaLHP, hp.TenHP), sau đó đối chiếu DiemTB >= ALL (cùng MaKhoa) hoặc RANK() OVER (PARTITION BY MaKhoa ORDER BY DiemTB DESC)."
                ),
                "solution": (
                    "WITH DiemTB_LHP AS (\n"
                    "    SELECT hp.MaKhoa, lhp.MaLHP, hp.TenHP, AVG(kq.DiemThi) AS DiemTB\n"
                    "    FROM HOCPHAN hp\n"
                    "    JOIN LOPHOCPHAN lhp ON hp.MaHP = lhp.MaHP\n"
                    "    JOIN KETQUAHP kq ON lhp.MaLHP = kq.MaLHP\n"
                    "    GROUP BY hp.MaKhoa, lhp.MaLHP, hp.TenHP\n"
                    ")\n"
                    "SELECT MaKhoa, MaLHP, TenHP, DiemTB\n"
                    "FROM DiemTB_LHP d1\n"
                    "WHERE DiemTB >= ALL (\n"
                    "    SELECT d2.DiemTB\n"
                    "    FROM DiemTB_LHP d2\n"
                    "    WHERE d2.MaKhoa = d1.MaKhoa\n"
                    ");"
                ),
            },
        ],
    }
]
