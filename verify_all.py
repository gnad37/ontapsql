"""End-to-end verification suite for UIT SQL Judge."""

from __future__ import annotations

import os
import sys
from fastapi.testclient import TestClient

from app import app, init_all_practice_databases
from datasets import DATASETS
from db import get_connection, is_cloud_configured, is_cloud_mode, resolve_database_name
from exams import ALL_EXAMS, get_question
from grader import _format_sql_error, grade_question, run_preview_query

PERSONAL_DBS = [
    "QuanLyKhachHang",
    "QuanLyBanHang",
    "qlybanhang",
    "QLGV",
    "QLCTPT",
    "QLSC",
]


def snapshot_personal_dbs() -> dict[str, tuple]:
    conn = get_connection("master", autocommit=True)
    snap: dict[str, tuple] = {}
    try:
        cur = conn.cursor()
        for name in PERSONAL_DBS:
            cur.execute(
                "SELECT database_id, create_date FROM sys.databases WHERE name = ?",
                name,
            )
            row = cur.fetchone()
            if row:
                cur.execute(
                    f"SELECT COUNT(*) FROM [{name}].INFORMATION_SCHEMA.TABLES WHERE TABLE_TYPE = 'BASE TABLE'"
                )
                tbl_cnt = cur.fetchone()[0]
                snap[name] = (row[0], str(row[1]), tbl_cnt)
        cur.close()
    finally:
        conn.close()
    return snap


def assert_no_leaked_ddl_sandboxes() -> None:
    """Ensure zero ddl_* schemas or ddl_u_* users remain in any practice DB."""
    for ds in DATASETS.values():
        conn = get_connection(ds.DB_NAME, autocommit=True)
        try:
            cur = conn.cursor()
            cur.execute("SELECT name FROM sys.schemas WHERE name LIKE 'ddl_%'")
            schemas = [r[0] for r in cur.fetchall()]
            cur.execute("SELECT name FROM sys.database_principals WHERE name LIKE 'ddl_u_%'")
            users = [r[0] for r in cur.fetchall()]
            cur.close()
        finally:
            conn.close()
        assert not schemas, f"Leaked ddl_* schemas in {ds.DB_NAME}: {schemas}"
        assert not users, f"Leaked ddl_u_* users in {ds.DB_NAME}: {users}"


def assert_all_90_pass() -> None:
    print("=== 1. Testing ALL 90 Reference Solutions (10 exams x 9 questions) ===")
    assert len(ALL_EXAMS) == 10, f"Expected 10 exams, got {len(ALL_EXAMS)}"
    total_q = 0
    for exam in ALL_EXAMS:
        exam_score = 0.0
        for q in exam["questions"]:
            total_q += 1
            res = grade_question(exam["id"], q["id"], q["solution"])
            if not res["passed"]:
                raise AssertionError(
                    f"FAILED reference solution {exam['id']} {q['id']}: {res}"
                )
            if q["type"] == "select":
                row_count = len(res.get("expected_rows", []))
                if row_count < 1:
                    raise AssertionError(
                        f"EMPTY result set for {exam['id']} {q['id']}!"
                    )
                print(
                    f"  [PASS] {exam['id']} {q['id']} ({q['type']}, {res['score']} pts) -> {row_count} rows"
                )
            else:
                print(
                    f"  [PASS] {exam['id']} {q['id']} ({q['type']}, {res['score']} pts) -> {len(res['test_cases'])} checks"
                )
            exam_score += res["score"]
        assert abs(exam_score - 10.0) < 1e-6, f"{exam['id']} score = {exam_score}"
        print(f"  => {exam['id']} TOTAL SCORE: {exam_score:.1f} / 10.0\n")
    assert total_q == 90, f"Expected 90 questions, got {total_q}"
    assert_no_leaked_ddl_sandboxes()


def assert_validation_style_triggers_pass() -> None:
    print("=== 2. Testing Validation-Style (ROLLBACK) Triggers for 101 2.3 & 102 2.3 ===")
    trg_101_val = """
    CREATE TRIGGER TRG_CT_VAL_101
    ON CHITIETTTDV
    FOR INSERT
    AS
    BEGIN
        IF EXISTS (
            SELECT 1
            FROM inserted i
            JOIN DICHVU dv ON i.MADV = dv.MaDV
            WHERE i.ThanhTien <> i.ChiSoDV * dv.DonGia OR i.ThanhTien IS NULL
        )
        BEGIN
            RAISERROR(N'Lỗi ThanhTien không khớp ChiSoDV * DonGia.', 16, 1)
            ROLLBACK TRANSACTION
        END
    END;
    """
    r1 = grade_question("qlpt_101", "2.3", trg_101_val)
    assert r1["passed"], f"101 2.3 validation style failed: {r1}"
    print(f"  [PASS] qlpt_101 2.3 validation style ({len(r1['test_cases'])} checks)")

    trg_102_val = """
    CREATE TRIGGER TRG_CT_VAL_102
    ON CHITIETTTDV
    FOR UPDATE
    AS
    BEGIN
        IF EXISTS (
            SELECT 1
            FROM inserted i
            JOIN DICHVU dv ON i.MADV = dv.MaDV
            WHERE i.ThanhTien <> i.ChiSoDV * dv.DonGia OR i.ThanhTien IS NULL
        )
        BEGIN
            RAISERROR(N'Lỗi ThanhTien khi cập nhật.', 16, 1)
            ROLLBACK TRANSACTION
        END
    END;
    """
    r2 = grade_question("qlpt_102", "2.3", trg_102_val)
    assert r2["passed"], f"102 2.3 validation style failed: {r2}"
    print(f"  [PASS] qlpt_102 2.3 validation style ({len(r2['test_cases'])} checks)\n")


def assert_negative_regressions() -> None:
    print("=== 3. Testing Negative Regressions & Safety Guards ===")

    # 3.1 Missing DISTINCT -> duplicate rows diagnostic
    no_distinct = """
    SELECT ktv.MaKTV, ktv.HoTenKTV, kh.MaKH, kh.HoTenKH
    FROM KYTHUATVIEN ktv
    JOIN PHIEUSUACHUA psc ON ktv.MaKTV = psc.MaKTV
    JOIN KHACHHANG kh ON psc.MaKH = kh.MaKH
    WHERE ktv.ChuyenMon = N'Động cơ' AND YEAR(psc.NgayTiepNhan) = 2024;
    """
    r = grade_question("qlsc_201", "3.1", no_distinct)
    assert not r["passed"]
    assert any("DISTINCT" in d for d in r.get("diagnostics", [])), r
    print("  [OK] Caught missing DISTINCT in qlsc_201 3.1")

    # 3.2 Câu 3.4 using INNER JOIN / WHERE breaking LEFT JOIN
    bad_34 = """
    SELECT ktv.MaKTV, ktv.HoTenKTV, COUNT(kh.MaKH) AS SoLuot
    FROM KYTHUATVIEN ktv
    LEFT JOIN PHIEUSUACHUA psc ON psc.MaKTV = ktv.MaKTV
    LEFT JOIN KHACHHANG kh ON kh.MaKH = psc.MaKH
    WHERE YEAR(psc.NgayTiepNhan) = 2024 AND kh.SoTheVIP IS NOT NULL
    GROUP BY ktv.MaKTV, ktv.HoTenKTV;
    """
    r = grade_question("qlsc_202", "3.4", bad_34)
    assert not r["passed"]
    assert any("LEFT JOIN" in d for d in r.get("diagnostics", [])), r
    print("  [OK] Caught WHERE breaking LEFT JOIN in qlsc_202 3.4")

    # 3.3 Câu 3.5 TOP 1 without WITH TIES picking wrong tied resident (CD002 instead of CD001)
    bad_35 = """
    SELECT cd.MaCD, cd.HoTen
    FROM CUDAN cd
    JOIN HOPDONG hd ON cd.MaCD = hd.MaCD
    JOIN PHIEUTINHTIEN ptt ON hd.MaHD = ptt.MaHD
    WHERE YEAR(ptt.NgayTinhTien) = 2024
      AND ptt.TinhTrangTT = N'Đã thanh toán'
      AND cd.MaCD IN (
          SELECT TOP 1 MaCD
          FROM HOPDONG
          GROUP BY MaCD
          ORDER BY COUNT(MaHD) DESC, MaCD DESC
      )
    GROUP BY cd.MaCD, cd.HoTen
    HAVING SUM(ptt.TongTienTT) > 15000000;
    """
    r = grade_question("qlpt_101", "3.5", bad_35)
    assert not r["passed"], "Should fail when TOP 1 without WITH TIES misses tied row!"
    print("  [OK] Caught TOP 1 without WITH TIES in qlpt_101 3.5")

    # 3.4 CHECK with wrong boundary (DienTich BETWEEN 10 AND 49 -> fails on valid 50)
    bad_chk = "ALTER TABLE PHONGTRO ADD CONSTRAINT CK_BAD CHECK (DienTich BETWEEN 10 AND 49);"
    r = grade_question("qlpt_101", "2.1", bad_chk)
    assert not r["passed"]
    print("  [OK] Caught wrong CHECK boundary in qlpt_101 2.1")

    # 3.5 Trigger attached to wrong table (HOADONSC instead of CHITIETHDSC)
    wrong_tbl_trg = """
    CREATE TRIGGER TRG_WRONG_TBL
    ON HOADONSC
    FOR INSERT
    AS
    BEGIN
        UPDATE HOADONSC SET TriGiaHD = TriGiaHD;
    END;
    """
    r = grade_question("qlsc_201", "2.3", wrong_tbl_trg)
    assert not r["passed"]
    assert "CHITIETHDSC" in r["message"]
    print("  [OK] Caught Trigger attached to wrong table in qlsc_201 2.3")

    # 3.6 Single-row DECLARE @x bug in aggregate trigger (qlsc_201 2.3)
    single_row_agg = """
    CREATE TRIGGER TRG_SINGLE_BUG
    ON CHITIETHDSC
    FOR INSERT
    AS
    BEGIN
        DECLARE @MaHD char(5);
        SELECT @MaHD = MaHDSC FROM inserted;
        UPDATE HOADONSC
        SET TriGiaHD = (SELECT ISNULL(SUM(ThanhTien), 0) FROM CHITIETHDSC WHERE MaHDSC = @MaHD)
        WHERE MaHDSC = @MaHD;
    END;
    """
    r = grade_question("qlsc_201", "2.3", single_row_agg)
    assert not r["passed"], "Multi-row insert should catch DECLARE @MaHD bug!"
    print("  [OK] Caught single-row DECLARE @x bug on multi-row INSERT")

    # 3.7 Single-row DECLARE @x bug in validation trigger (qlpt_101 2.3)
    single_row_val = """
    CREATE TRIGGER TRG_VAL_SINGLE_BUG
    ON CHITIETTTDV
    FOR INSERT
    AS
    BEGIN
        DECLARE @tt money, @cs float, @dg money;
        SELECT @tt = i.ThanhTien, @cs = i.ChiSoDV, @dg = dv.DonGia
        FROM inserted i JOIN DICHVU dv ON i.MADV = dv.MaDV;
        IF (@tt <> @cs * @dg)
        BEGIN
            RAISERROR(N'Sai', 16, 1)
            ROLLBACK TRANSACTION
        END
    END;
    """
    r = grade_question("qlpt_101", "2.3", single_row_val)
    assert not r["passed"], "Multi-row validation should catch DECLARE @x bug!"
    print("  [OK] Caught single-row DECLARE @x bug on multi-row validation")

    # 3.8 RAISERROR without ROLLBACK TRANSACTION (qlpt_101 2.3)
    no_rollback_val = """
    CREATE TRIGGER TRG_NO_RB
    ON CHITIETTTDV
    FOR INSERT
    AS
    BEGIN
        IF EXISTS (
            SELECT 1 FROM inserted i JOIN DICHVU dv ON i.MADV = dv.MaDV
            WHERE i.ThanhTien <> i.ChiSoDV * dv.DonGia
        )
            RAISERROR(N'Sai ma quen rollback', 16, 1)
    END;
    """
    r = grade_question("qlpt_101", "2.3", no_rollback_val)
    assert not r["passed"]
    assert any(tc.get("detail") and "ROLLBACK" in tc["detail"] for tc in r["test_cases"]), r
    print("  [OK] Caught RAISERROR without ROLLBACK TRANSACTION")

    # 3.9 DELETE trigger missing ISNULL(SUM(...), 0)
    no_isnull_del = """
    CREATE TRIGGER TRG_NO_ISNULL
    ON CHITIETDT
    FOR DELETE
    AS
    BEGIN
        UPDATE DONTHUOC
        SET TriGiaDT = (SELECT SUM(ThanhTien) FROM CHITIETDT WHERE CHITIETDT.MaDT = DONTHUOC.MaDT)
        WHERE MaDT IN (SELECT MaDT FROM deleted);
    END;
    """
    r = grade_question("qlkb_302", "2.3", no_isnull_del)
    assert not r["passed"], "Deleting all details without ISNULL should produce NULL != 0!"
    print("  [OK] Caught missing ISNULL(..., 0) on DELETE trigger")

    # 3.10 Stripping USE QLSC safely
    use_sql = "USE QLSC\nGO\n" + get_question("qlsc_201", "3.1")["solution"]
    r = grade_question("qlsc_201", "3.1", use_sql)
    assert r["passed"] and r["warnings"], r
    print("  [OK] Safely stripped 'USE QLSC' and graded against UIT_PRACTICE_QLSC")

    # 3.11 Dangerous command blocked
    r = grade_question("qlsc_201", "3.1", "DROP DATABASE QLSC;")
    assert not r["passed"] and "không được phép" in r["message"]
    print("  [OK] Blocked dangerous command DROP DATABASE")

    # 3.12 Unprefixed Vietnamese string warning
    p = run_preview_query("qlpt", "SELECT * FROM PHIEUTINHTIEN WHERE TinhTrangTT = 'Đã thanh toán'")
    assert p["ok"] and any("tiền tố N" in w for w in p["warnings"]), p
    print("  [OK] Warned on unprefixed Vietnamese string literal")

    # 3.13 Câu 1 DDL negative & security regressions
    qlpt_ddl = DATASETS["qlpt"].DDL_SQL
    qlkb_ddl = DATASETS["qlkb"].DDL_SQL

    # Missing table (CHITIETTTDV)
    missing_tbl_ddl = qlpt_ddl.split("CREATE TABLE CHITIETTTDV")[0]
    r = grade_question("qlpt_101", "1", missing_tbl_ddl)
    assert not r["passed"] and any(
        "CHITIETTTDV" in (tc.get("detail") or "") for tc in r["test_cases"]
    ), r
    print("  [OK] Câu 1 caught missing table CHITIETTTDV")

    # Missing column (CCCD in CUDAN)
    missing_col_ddl = qlpt_ddl.replace("    CCCD nvarchar(12) NULL,\n", "")
    r = grade_question("qlpt_101", "1", missing_col_ddl)
    assert not r["passed"] and any(
        "CUDAN.CCCD" in (tc.get("detail") or "") for tc in r["test_cases"]
    ), r
    print("  [OK] Câu 1 caught missing column CUDAN.CCCD")

    # Incompatible column type (DienTich varchar(10), BHYTChiTra int)
    wrong_type_qlpt = qlpt_ddl.replace("DienTich float NULL", "DienTich varchar(10) NULL")
    r = grade_question("qlpt_101", "1", wrong_type_qlpt)
    assert not r["passed"] and any(
        "PHONGTRO.DienTich" in (tc.get("detail") or "") for tc in r["test_cases"]
    ), r
    wrong_type_qlkb = qlkb_ddl.replace("BHYTChiTra float NULL", "BHYTChiTra int NULL")
    r = grade_question("qlkb_301", "1", wrong_type_qlkb)
    assert not r["passed"] and any(
        "BHYTChiTra" in (tc.get("detail") or "") for tc in r["test_cases"]
    ), r
    print("  [OK] Câu 1 caught incompatible data types (varchar/int vs float)")

    # Wrong composite PK on CHITIETTTDV
    bad_pk_ddl = qlpt_ddl.replace(
        "CONSTRAINT PK_CHITIETTTDV PRIMARY KEY (MaPTT, MADV)",
        "CONSTRAINT PK_CHITIETTTDV PRIMARY KEY (MaPTT)",
    )
    r = grade_question("qlpt_101", "1", bad_pk_ddl)
    assert not r["passed"] and any(
        "CHITIETTTDV" in (tc.get("detail") or "") for tc in r["test_cases"]
    ), r
    print("  [OK] Câu 1 caught wrong composite PK on CHITIETTTDV")

    # Missing FK on HOPDONG
    missing_fk_ddl = qlpt_ddl.replace(
        "    CONSTRAINT FK_HOPDONG_PHONGTRO FOREIGN KEY (MaPT) REFERENCES PHONGTRO(MaPT)\n",
        "",
    )
    r = grade_question("qlpt_101", "1", missing_fk_ddl)
    assert not r["passed"] and any(
        "HOPDONG(MaPT) -> PHONGTRO(MaPT)" in (tc.get("detail") or "")
        for tc in r["test_cases"]
    ), r
    print("  [OK] Câu 1 caught missing FK HOPDONG(MaPT) -> PHONGTRO(MaPT)")

    # Column width too small -> fails TC6 behavioral seed test
    tiny_col_ddl = qlpt_ddl.replace("MaPT char(5)", "MaPT char(2)")
    r = grade_question("qlpt_101", "1", tiny_col_ddl)
    assert not r["passed"]
    assert not r["test_cases"][-1]["passed"], r
    print("  [OK] Câu 1 caught column width too small via behavioral seed test")

    # Student-style script with CREATE DATABASE / USE / SET DATEFORMAT dmy / dbo. prefix -> PASS
    student_ddl = (
        "CREATE DATABASE QLPT\nGO\nUSE QLPT\nGO\nSET DATEFORMAT dmy\nGO\n"
        + qlpt_ddl.replace("CREATE TABLE PHONGTRO", "CREATE TABLE dbo.PHONGTRO")
    )
    r = grade_question("qlpt_101", "1", student_ddl)
    assert r["passed"] and r["score"] == 3.0 and len(r["warnings"]) >= 3, r
    print("  [OK] Câu 1 stripped CREATE DATABASE / USE / dbo. and passed with 3.0 pts")

    # Syntax error DDL -> fail cleanly and leak zero sandboxes
    r = grade_question("qlpt_101", "1", "CREATE TABLE BROKEN (((")
    assert not r["passed"] and r.get("sql_error"), r
    print("  [OK] Câu 1 syntax error handled cleanly without leaking sandbox")

    # Security blocks inside DDL
    for evil in (
        "REVERT; SELECT * FROM PHONGTRO;",
        "EXECUTE AS USER = 'dbo'; SELECT * FROM PHONGTRO;",
        "CREATE DATABASE QLPT; DROP DATABASE master;",
    ):
        r = grade_question("qlpt_101", "1", evil)
        assert not r["passed"] and "không được phép" in r["message"], (evil, r)
    print("  [OK] Câu 1 security blocks (REVERT, EXECUTE AS, DROP DATABASE) verified")

    # 3.14 QLTV / QLDT Trigger & Boss Query Negative Regressions
    # Missing UPDATE event on qltv_401 2.2
    missing_upd = """
    CREATE TRIGGER TRG_401_NO_UPD
    ON PHIEUMUON
    FOR INSERT
    AS
    BEGIN
        IF EXISTS (
            SELECT 1 FROM inserted i JOIN DOCGIA dg ON i.MaDG = dg.MaDG
            WHERE i.NgayMuon < dg.NgayLapThe OR dg.TrangThaiThe <> N'Hoạt động'
        )
        BEGIN
            RAISERROR(N'Sai', 16, 1)
            ROLLBACK TRANSACTION
        END
    END;
    """
    r = grade_question("qltv_401", "2.2", missing_upd)
    assert not r["passed"] and "UPDATE" in r["message"], r
    print("  [OK] Caught missing UPDATE event in qltv_401 2.2")

    # RAISERROR without ROLLBACK TRANSACTION on qltv_401 2.2
    no_rb_401 = """
    CREATE TRIGGER TRG_401_NO_RB
    ON PHIEUMUON
    FOR INSERT, UPDATE
    AS
    BEGIN
        IF EXISTS (
            SELECT 1 FROM inserted i JOIN DOCGIA dg ON i.MaDG = dg.MaDG
            WHERE i.NgayMuon < dg.NgayLapThe OR dg.TrangThaiThe <> N'Hoạt động'
        )
            RAISERROR(N'Quên rollback', 16, 1)
    END;
    """
    r = grade_question("qltv_401", "2.2", no_rb_401)
    assert not r["passed"] and any("ROLLBACK" in (tc.get("detail") or "") for tc in r["test_cases"]), r
    print("  [OK] Caught RAISERROR without ROLLBACK in qltv_401 2.2")

    # Single-row DECLARE @MaDG bug on qltv_401 2.3 multi-reader INSERT
    single_dg_trg = """
    CREATE TRIGGER TRG_401_SINGLE_DG
    ON CHITIETPM
    FOR INSERT, UPDATE
    AS
    BEGIN
        DECLARE @MaDG char(5);
        SELECT @MaDG = pm.MaDG FROM inserted i JOIN PHIEUMUON pm ON i.MaPM = pm.MaPM;
        IF (SELECT COUNT(*) FROM CHITIETPM ct JOIN PHIEUMUON pm ON ct.MaPM = pm.MaPM WHERE pm.MaDG = @MaDG AND ct.NgayTra IS NULL) > 3
        BEGIN
            RAISERROR(N'Vuot 3', 16, 1)
            ROLLBACK TRANSACTION
        END
    END;
    """
    r = grade_question("qltv_401", "2.3", single_dg_trg)
    assert not r["passed"], "Single-row DECLARE @MaDG bug should fail multi-reader quota test!"
    print("  [OK] Caught single-row DECLARE @MaDG bug in qltv_401 2.3")

    # Naive UPDATE DAUSACH SET SoLuongTon = SoLuongTon - 1 without GROUP BY in qltv_402 2.3
    naive_stock_trg = """
    CREATE TRIGGER TRG_402_NAIVE_STOCK
    ON CHITIETPM
    FOR INSERT
    AS
    BEGIN
        UPDATE ds
        SET ds.SoLuongTon = ds.SoLuongTon - 1
        FROM DAUSACH ds
        JOIN inserted i ON ds.MaSach = i.MaSach
        WHERE i.NgayTra IS NULL;
        IF EXISTS (SELECT 1 FROM DAUSACH ds JOIN inserted i ON ds.MaSach = i.MaSach WHERE ds.SoLuongTon < 0)
        BEGIN
            RAISERROR(N'Het hang', 16, 1)
            ROLLBACK TRANSACTION
        END
    END;
    """
    r = grade_question("qltv_402", "2.3", naive_stock_trg)
    assert not r["passed"], "Naive JOIN UPDATE without GROUP BY must fail when 2 rows borrow same S0005!"
    print("  [OK] Caught missing GROUP BY SoLuongTon - 1 bug in qltv_402 2.3")

    # Missing UNION SELECT MaLHP FROM deleted in qldt_502 2.2
    no_deleted_502 = """
    CREATE TRIGGER TRG_502_NO_DEL
    ON KETQUAHP
    FOR INSERT, UPDATE, DELETE
    AS
    BEGIN
        UPDATE lhp
        SET lhp.SiSo = (SELECT COUNT(*) FROM KETQUAHP kq WHERE kq.MaLHP = lhp.MaLHP)
        FROM LOPHOCPHAN lhp
        WHERE lhp.MaLHP IN (SELECT MaLHP FROM inserted);
    END;
    """
    r = grade_question("qldt_502", "2.2", no_deleted_502)
    assert not r["passed"], "Missing UNION deleted should fail UPDATE class move & DELETE!"
    print("  [OK] Caught missing UNION SELECT FROM deleted in qldt_502 2.2")

    # Naive global TOP 1 WITH TIES instead of max-per-group in qltv_401 3.5
    naive_max_401 = """
    SELECT TOP 1 WITH TIES ds.TheLoai, ds.MaSach, ds.TenSach, COUNT(*) AS SoLuot
    FROM DAUSACH ds
    JOIN CHITIETPM ct ON ds.MaSach = ct.MaSach
    JOIN PHIEUMUON pm ON ct.MaPM = pm.MaPM
    WHERE YEAR(pm.NgayMuon) = 2024
    GROUP BY ds.TheLoai, ds.MaSach, ds.TenSach
    ORDER BY COUNT(*) DESC;
    """
    r = grade_question("qltv_401", "3.5", naive_max_401)
    assert not r["passed"], "Global TOP 1 must fail max-per-group qltv_401 3.5!"
    print("  [OK] Caught naive global TOP 1 in qltv_401 3.5 max-per-group")

    # Naive INNER JOIN missing 0-loan staff NV004 in qltv_402 3.4
    naive_inner_402 = """
    SELECT TOP 1 WITH TIES nv.MaNV, nv.HoTenNV
    FROM NHANVIENTV nv
    JOIN PHIEUMUON pm ON nv.MaNV = pm.MaNV
    WHERE YEAR(pm.NgayMuon) = 2024
    GROUP BY nv.MaNV, nv.HoTenNV
    ORDER BY COUNT(pm.MaPM) ASC;
    """
    r = grade_question("qltv_402", "3.4", naive_inner_402)
    assert not r["passed"], "INNER JOIN missing 0-loan staff NV004 should fail qltv_402 3.4!"
    print("  [OK] Caught INNER JOIN missing 0-loan staff in qltv_402 3.4")

    assert_no_leaked_ddl_sandboxes()
    print("  [OK] Verified zero leaked ddl_* schemas or ddl_u_* users!\n")


def assert_api_endpoints() -> None:
    print("=== 4. Testing FastAPI Endpoints via TestClient ===")
    with TestClient(app) as client:
        for path in ["/", "/api/health", "/api/exams", "/api/schema/qlpt", "/api/schema/qlkb", "/api/schema/qlsc", "/api/schema/qltv", "/api/schema/qldt"]:
            resp = client.get(path)
            assert resp.status_code == 200, f"GET {path} -> {resp.status_code}"

        health = client.get("/api/health").json()
        assert health["ok"] and len(health["practice_databases"]) == 5, health

        run_resp = client.post(
            "/api/run",
            json={"db_key": "qlpt", "sql": "SELECT MaPT, TenPT FROM PHONGTRO"},
        ).json()
        assert run_resp["ok"] and run_resp["row_count"] == 6, run_resp

        run_ddl_resp = client.post(
            "/api/run",
            json={
                "db_key": "qlpt",
                "question_type": "ddl",
                "sql": DATASETS["qlpt"].DDL_SQL,
            },
        ).json()
        assert run_ddl_resp["ok"] and "6 bảng" in run_ddl_resp["message"], run_ddl_resp
        assert_no_leaked_ddl_sandboxes()

        grade_resp = client.post(
            "/api/grade",
            json={
                "exam_id": "qlpt_101",
                "question_id": "3.1",
                "sql": get_question("qlpt_101", "3.1")["solution"],
            },
        ).json()
        assert grade_resp["passed"] and grade_resp["score"] == 1.0, grade_resp

        reset_resp = client.post("/api/reset/qlsc").json()
        assert reset_resp["ok"], reset_resp
    print("  [PASS] All FastAPI endpoints returned HTTP 200 and valid results!\n")


def assert_vercel_and_cloud_compat() -> None:
    print("=== 5. Testing Vercel Entrypoint, pymssql & Unconfigured Cloud Mode ===")
    import pymssql  # noqa: F401
    from app import app as fastapi_app

    assert fastapi_app is app

    # Verify pymssql byte-tuple error decoding
    fake_err = pymssql.OperationalError(
        50000,
        b"DB-Lib error message 50000, severity 16:\nGeneral SQL Server error: Check messages from the SQL Server\nL\xe1\xbb\x97i ThanhTien kh\xc3\xb4ng h\xe1\xbb\xa3p l\xe1\xbb\x87",
    )
    decoded_msg = _format_sql_error(fake_err)
    assert "Lỗi ThanhTien không hợp lệ" in decoded_msg, decoded_msg
    print("  [OK] app.py entrypoint + pymssql UTF-8 error decoding verified")

    # Verify cloud env resolution helpers
    saved_env = {
        k: os.environ.get(k)
        for k in (
            "VERCEL",
            "SQL_SERVER_HOST",
            "SQL_SERVER_DATABASE",
            "SQL_SERVER_USER",
            "SQL_SERVER_PASSWORD",
        )
    }
    try:
        for k in ("SQL_SERVER_HOST", "SQL_SERVER_DATABASE", "SQL_SERVER_USER", "SQL_SERVER_PASSWORD"):
            os.environ.pop(k, None)
        os.environ["VERCEL"] = "1"
        assert not is_cloud_mode()
        assert not is_cloud_configured()

        with TestClient(app) as client:
            assert client.get("/").status_code == 200
            h = client.get("/api/health").json()
            assert h["ok"] is False and h["needs_setup"] is True, h

            ex = client.get("/api/exams").json()
            assert len(ex["exams"]) == 10
            assert all(abs(e["total_points"] - 10.0) < 1e-6 and len(e["questions"]) == 9 for e in ex["exams"]), ex

            sc = client.get("/api/schema/qlpt").json()
            assert sc["db_not_configured"] is True and len(sc["schema"]) == 6, sc

            gr = client.post(
                "/api/grade",
                json={"exam_id": "qlpt_101", "question_id": "3.1", "sql": "SELECT 1"},
            ).json()
            assert gr["passed"] is False and "Azure SQL" in gr["message"], gr

            rn = client.post(
                "/api/run",
                json={"db_key": "qlpt", "sql": "SELECT 1"},
            ).json()
            assert rn["ok"] is False and "Azure SQL" in rn["error"], rn

        os.environ["SQL_SERVER_HOST"] = "example.database.windows.net"
        os.environ["SQL_SERVER_DATABASE"] = "uit-sql-practice"
        os.environ["SQL_SERVER_USER"] = "sqladmin"
        os.environ["SQL_SERVER_PASSWORD"] = "secret"
        assert is_cloud_mode()
        assert is_cloud_configured()
        assert resolve_database_name("UIT_PRACTICE_QLPT") == "uit-sql-practice"
        print("  [OK] Unconfigured Vercel mode graceful responses & cloud DB resolution verified\n")
    finally:
        for k, v in saved_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def main() -> int:
    before_personal = snapshot_personal_dbs()
    init_all_practice_databases()

    assert_all_90_pass()
    assert_validation_style_triggers_pass()
    assert_negative_regressions()
    assert_api_endpoints()
    assert_vercel_and_cloud_compat()

    after_personal = snapshot_personal_dbs()
    assert before_personal == after_personal, (
        f"Personal DBs changed! Before={before_personal}, After={after_personal}"
    )
    print(f"=== ALL CHECKS PASSED! Personal DBs untouched: {list(after_personal.keys())} ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())
