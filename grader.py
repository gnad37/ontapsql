"""SQL preview execution and auto-grading engine for UIT SQL Judge."""

from __future__ import annotations

import re
import threading
import time
import uuid
from collections import Counter
from typing import Any

from datasets import DATASETS
from db import (
    DB_ERRORS,
    drop_custom_triggers_and_checks,
    execute_batches,
    get_connection,
    get_dataset_schema,
    impersonate_schema_if_needed,
    is_cloud_configured,
    is_cloud_mode,
    is_vercel_env,
    reset_database_data,
    revert_impersonation,
    sanitize_student_sql,
    schema_user_name,
    serialize_value,
    split_sql_batches,
)
from exams import get_exam, get_question

UNPREFIXED_VN_LITERAL_RE = re.compile(r"(?<![Nn])'[^']*[^\x00-\x7F][^']*'")
_DATASET_LOCKS: dict[str, threading.Lock] = {k: threading.Lock() for k in DATASETS}
_CLOUD_SETUP_MSG = (
    "Chưa cấu hình Azure SQL trên Vercel. Hãy thêm 4 biến môi trường "
    "SQL_SERVER_HOST, SQL_SERVER_DATABASE, SQL_SERVER_USER, SQL_SERVER_PASSWORD "
    "trong Vercel Project Settings (xem hướng dẫn DEPLOY_VERCEL.md)."
)
_DDL_TYPE_FAMILIES: dict[str, set[str]] = {
    "char": {"char", "nchar", "varchar", "nvarchar"},
    "nchar": {"char", "nchar", "varchar", "nvarchar"},
    "varchar": {"char", "nchar", "varchar", "nvarchar"},
    "nvarchar": {"char", "nchar", "varchar", "nvarchar"},
    "smalldatetime": {"smalldatetime", "datetime", "datetime2", "date"},
    "datetime": {"smalldatetime", "datetime", "datetime2", "date"},
    "date": {"smalldatetime", "datetime", "datetime2", "date"},
    "int": {"int", "smallint", "tinyint", "bigint"},
    "float": {"float", "real", "decimal", "numeric"},
    "money": {"money", "smallmoney", "decimal", "numeric", "float", "int", "bigint"},
}


def _canonical_cell(val: Any) -> Any:
    """Canonicalize serialized cell for order-independent numeric/string comparison."""
    s = serialize_value(val)
    if isinstance(s, float):
        if s.is_integer():
            return int(s)
        return round(s, 4)
    return s


def _row_to_tuple(row: Any) -> tuple[Any, ...]:
    return tuple(_canonical_cell(v) for v in row)


def _format_sql_error(exc: Exception) -> str:
    """Extract readable SQL Server message from pyodbc or pymssql exceptions."""
    args = getattr(exc, "args", ())
    if isinstance(args, tuple) and len(args) >= 2 and isinstance(args[1], (bytes, bytearray)):
        decoded = args[1].decode("utf-8", errors="replace")
        cleaned = re.sub(
            r"DB-Lib error message \d+, severity \d+:\s*General SQL Server error: Check messages from the SQL Server\s*",
            "",
            decoded,
            flags=re.IGNORECASE,
        ).strip()
        if cleaned:
            return cleaned

    raw = str(exc)
    # pyodbc errors often look like ('42000', '[42000] [Microsoft][ODBC Driver 18 for SQL Server][SQL Server]... (156) (SQLExecDirectW)')
    matches = re.findall(r"\[SQL Server\]([^\(\[]+(?:\([^)]*\))?)", raw)
    if matches:
        cleaned = " | ".join(m.strip().rstrip(")") for m in matches)
        return cleaned
    return raw


def _detect_unprefixed_vietnamese(sql: str) -> str | None:
    stripped = re.sub(r"/\*.*?\*/", " ", sql, flags=re.DOTALL)
    stripped = re.sub(r"--[^\n]*", " ", stripped)
    if UNPREFIXED_VN_LITERAL_RE.search(stripped):
        return (
            "Phát hiện chuỗi tiếng Việt có dấu chưa có tiền tố N'...' "
            "(ví dụ: nên viết N'Đã thanh toán' thay vì 'Đã thanh toán')."
        )
    return None


def _execute_select_in_rollback(
    db_name: str,
    sql: str,
    max_rows: int = 500,
    schema_name: str = "dbo",
) -> tuple[list[str] | None, list[list[Any]], bool, float]:
    """Run SQL inside a rolled-back transaction and return the last result set."""
    conn = get_connection(db_name, autocommit=False)
    start = time.perf_counter()
    columns: list[str] | None = None
    rows: list[list[Any]] = []
    truncated = False
    imp = False

    try:
        cur = conn.cursor()
        try:
            if schema_name.lower() != "dbo":
                cur.execute(f"EXECUTE AS USER = '{schema_user_name(schema_name)}'")
                while cur.nextset():
                    pass
                imp = True
            for batch in split_sql_batches(sql):
                cur.execute(batch)
                while True:
                    if cur.description is not None:
                        columns = [col[0] for col in cur.description]
                        fetched = cur.fetchmany(max_rows + 1)
                        if len(fetched) > max_rows:
                            truncated = True
                            fetched = fetched[:max_rows]
                        rows = [[serialize_value(v) for v in r] for r in fetched]
                    if not cur.nextset():
                        break
        finally:
            cur.close()
    finally:
        try:
            conn.rollback()
        except Exception:
            pass
        revert_impersonation(conn, imp)
        conn.close()

    duration_ms = round((time.perf_counter() - start) * 1000, 1)
    return columns, rows, truncated, duration_ms


def run_preview_query(
    db_key: str,
    sql: str,
    question_type: str | None = None,
) -> dict[str, Any]:
    """Run student SQL safely inside a rolled-back transaction (or DDL sandbox)."""
    dataset = DATASETS.get(db_key)
    if not dataset:
        return {"ok": False, "error": f"Không tìm thấy CSDL '{db_key}'."}

    if (is_vercel_env() or is_cloud_mode()) and not is_cloud_configured():
        return {"ok": False, "error": _CLOUD_SETUP_MSG, "warnings": []}

    schema_name = get_dataset_schema(dataset)
    is_ddl = question_type == "ddl"
    try:
        cleaned_sql, warnings = sanitize_student_sql(
            sql, allow_create_db=is_ddl, strip_dbo_prefix=(schema_name != "dbo")
        )
    except ValueError as exc:
        return {"ok": False, "error": str(exc), "warnings": []}

    if not cleaned_sql:
        return {"ok": False, "error": "Vui lòng nhập câu lệnh SQL trước khi chạy.", "warnings": warnings}

    vn_warn = _detect_unprefixed_vietnamese(cleaned_sql)
    if vn_warn:
        warnings.append(vn_warn)

    if is_ddl:
        try:
            return _preview_ddl(dataset, cleaned_sql, warnings)
        except DB_ERRORS as exc:
            return {"ok": False, "error": _format_sql_error(exc), "warnings": warnings}
        except Exception as exc:
            return {"ok": False, "error": str(exc), "warnings": warnings}

    try:
        columns, rows, truncated, duration_ms = _execute_select_in_rollback(
            dataset.DB_NAME, cleaned_sql, schema_name=schema_name
        )
    except DB_ERRORS as exc:
        return {
            "ok": False,
            "error": _format_sql_error(exc),
            "warnings": warnings,
        }
    except Exception as exc:
        return {
            "ok": False,
            "error": str(exc),
            "warnings": warnings,
        }

    if columns is None:
        return {
            "ok": True,
            "has_result_set": False,
            "columns": [],
            "rows": [],
            "row_count": 0,
            "truncated": False,
            "duration_ms": duration_ms,
            "warnings": warnings,
            "message": "Câu lệnh thực thi hợp lệ (đã tự động hoàn tác ở chế độ Chạy thử — hãy bấm 'Nộp & Chấm điểm' để chấm bài).",
        }

    return {
        "ok": True,
        "has_result_set": True,
        "columns": columns,
        "rows": rows,
        "row_count": len(rows),
        "truncated": truncated,
        "duration_ms": duration_ms,
        "warnings": warnings,
        "message": f"Trả về {len(rows)} dòng ({duration_ms} ms).",
    }


def grade_question(exam_id: str, question_id: str, sql: str) -> dict[str, Any]:
    """Grade student SQL submission against the specified exam question."""
    exam = get_exam(exam_id)
    if not exam:
        return {"passed": False, "score": 0, "max_score": 0, "message": "Không tìm thấy đề thi."}

    question = get_question(exam_id, question_id)
    if not question:
        return {"passed": False, "score": 0, "max_score": 0, "message": "Không tìm thấy câu hỏi."}

    dataset = DATASETS[exam["db_key"]]
    max_score = float(question["points"])
    q_type = question["type"]

    if (is_vercel_env() or is_cloud_mode()) and not is_cloud_configured():
        return {
            "passed": False,
            "score": 0.0,
            "max_score": max_score,
            "message": _CLOUD_SETUP_MSG,
            "warnings": [],
            "test_cases": [],
        }

    schema_name = get_dataset_schema(dataset)
    try:
        cleaned_sql, warnings = sanitize_student_sql(
            sql, allow_create_db=(q_type == "ddl"), strip_dbo_prefix=(schema_name != "dbo")
        )
    except ValueError as exc:
        return {
            "passed": False,
            "score": 0.0,
            "max_score": max_score,
            "message": str(exc),
            "warnings": [],
            "test_cases": [],
        }

    if not cleaned_sql:
        return {
            "passed": False,
            "score": 0.0,
            "max_score": max_score,
            "message": "Bạn chưa nhập bài làm SQL.",
            "warnings": warnings,
            "test_cases": [],
        }

    vn_warn = _detect_unprefixed_vietnamese(cleaned_sql)
    if vn_warn:
        warnings.append(vn_warn)

    try:
        if q_type == "ddl":
            return _grade_ddl(dataset, question, cleaned_sql, warnings)
        if q_type == "select":
            return _grade_select(dataset, question, cleaned_sql, warnings)
        if q_type == "check":
            with _DATASET_LOCKS[exam["db_key"]]:
                return _grade_check(dataset, question, cleaned_sql, warnings)
        if q_type == "trigger":
            with _DATASET_LOCKS[exam["db_key"]]:
                return _grade_trigger(dataset, question, cleaned_sql, warnings)
    except DB_ERRORS as exc:
        return {
            "passed": False,
            "score": 0.0,
            "max_score": max_score,
            "message": "Lỗi kết nối hoặc thực thi trên SQL Server.",
            "sql_error": _format_sql_error(exc),
            "warnings": warnings,
            "test_cases": [],
        }
    except Exception as exc:
        return {
            "passed": False,
            "score": 0.0,
            "max_score": max_score,
            "message": str(exc),
            "warnings": warnings,
            "test_cases": [],
        }

    return {
        "passed": False,
        "score": 0.0,
        "max_score": max_score,
        "message": f"Loại câu hỏi không hỗ trợ: {q_type}",
        "warnings": warnings,
        "test_cases": [],
    }


def _grade_select(
    dataset: Any,
    question: dict[str, Any],
    cleaned_sql: str,
    warnings: list[str],
) -> dict[str, Any]:
    max_score = float(question["points"])
    schema_name = get_dataset_schema(dataset)
    try:
        student_cols, student_rows, _, duration_ms = _execute_select_in_rollback(
            dataset.DB_NAME, cleaned_sql, max_rows=1000, schema_name=schema_name
        )
    except DB_ERRORS as exc:
        return {
            "passed": False,
            "score": 0.0,
            "max_score": max_score,
            "message": "Câu truy vấn gặp lỗi cú pháp hoặc thực thi SQL.",
            "sql_error": _format_sql_error(exc),
            "warnings": warnings,
            "test_cases": [],
        }

    if student_cols is None:
        return {
            "passed": False,
            "score": 0.0,
            "max_score": max_score,
            "duration_ms": duration_ms,
            "message": "Bài làm không trả về bảng kết quả (cần có câu lệnh SELECT).",
            "warnings": warnings,
            "test_cases": [],
        }

    expected_cols, expected_rows, _, _ = _execute_select_in_rollback(
        dataset.DB_NAME, question["solution"], max_rows=1000, schema_name=schema_name
    )
    assert expected_cols is not None

    student_keys = [_row_to_tuple(r) for r in student_rows]
    expected_keys = [_row_to_tuple(r) for r in expected_rows]

    col_count_ok = len(student_cols) == len(expected_cols)
    multiset_ok = col_count_ok and (Counter(student_keys) == Counter(expected_keys))

    diagnostics: list[str] = []
    if not col_count_ok:
        diagnostics.append(
            f"Sai số lượng cột: bạn đang SELECT {len(student_cols)} cột, "
            f"đề yêu cầu {len(expected_cols)} cột ({', '.join(expected_cols)})."
        )
    elif not multiset_ok:
        if set(student_keys) == set(expected_keys) and len(student_keys) > len(expected_keys):
            diagnostics.append(
                "Kết quả bị trùng lặp dòng! Hãy kiểm tra xem có cần thêm DISTINCT không."
            )
        elif question["id"] == "3.4" and len(student_keys) < len(expected_keys):
            diagnostics.append(
                "Thiếu các dòng có số lượng = 0! Với dạng 'Với mỗi...', hãy dùng LEFT JOIN "
                "(đặt điều kiện lọc bảng bên phải vào ON hoặc bảng con, KHÔNG đặt ở WHERE) và dùng COUNT(cột bên phải)."
            )
        elif question["id"] == "3.5" and len(student_keys) != len(expected_keys):
            diagnostics.append(
                "Chưa khớp kết quả nhóm nhiều nhất/ít nhất! Hãy kiểm tra TOP 1 WITH TIES và hướng sắp xếp DESC/ASC."
            )
        elif question["id"] == "3.3":
            diagnostics.append(
                "Chưa đúng tập kết quả Phép Chia! Hãy kiểm tra điều kiện lọc ở cả WHERE ngoài lẫn câu con đếm COUNT(*), và nhớ COUNT(DISTINCT ...)."
            )
        else:
            diagnostics.append(
                f"Số dòng nhận được: {len(student_rows)} dòng; đáp án mong đợi: {len(expected_rows)} dòng."
            )

    test_cases = [
        {
            "name": f"Số lượng cột khớp ({len(expected_cols)} cột)",
            "passed": col_count_ok,
        },
        {
            "name": f"Nội dung & số lượng dòng khớp ({len(expected_rows)} dòng)",
            "passed": multiset_ok,
        },
    ]

    passed = col_count_ok and multiset_ok
    return {
        "passed": passed,
        "score": max_score if passed else 0.0,
        "max_score": max_score,
        "duration_ms": duration_ms,
        "message": (
            f"Chính xác! Trả về đúng {len(expected_rows)} dòng ({duration_ms} ms)."
            if passed
            else "Kết quả truy vấn chưa khớp đáp án."
        ),
        "diagnostics": diagnostics,
        "warnings": warnings,
        "test_cases": test_cases,
        "student_columns": student_cols,
        "student_rows": student_rows,
        "expected_columns": expected_cols,
        "expected_rows": expected_rows,
    }


def _snapshot_checks(
    conn: Any,
    table_names: list[str] | None = None,
    schema_name: str = "dbo",
) -> set[tuple[str, str, str]]:
    schema_lower = schema_name.lower()
    allowed = {t.upper() for t in table_names} if table_names is not None else None
    cur = conn.cursor()
    try:
        cur.execute(
            """
            SELECT OBJECT_SCHEMA_NAME(parent_object_id),
                   OBJECT_NAME(parent_object_id),
                   name
            FROM sys.check_constraints
            WHERE is_ms_shipped = 0
            """
        )
        return {
            (r[0] or "dbo", r[1], r[2])
            for r in cur.fetchall()
            if (r[0] or "dbo").lower() == schema_lower
            and (allowed is None or (r[1] or "").upper() in allowed)
        }
    finally:
        cur.close()


def _grade_check(
    dataset: Any,
    question: dict[str, Any],
    cleaned_sql: str,
    warnings: list[str],
) -> dict[str, Any]:
    max_score = float(question["points"])
    target_table = question["target_table"]
    schema_name = get_dataset_schema(dataset)
    start = time.perf_counter()

    conn = get_connection(dataset.DB_NAME, autocommit=True)
    try:
        drop_custom_triggers_and_checks(conn, dataset.TABLES_DELETE_ORDER, schema_name=schema_name)
        before_checks = _snapshot_checks(conn, dataset.TABLES_DELETE_ORDER, schema_name=schema_name)

        imp = impersonate_schema_if_needed(conn, schema_name)
        try:
            execute_batches(conn, cleaned_sql)
        except DB_ERRORS as exc:
            return {
                "passed": False,
                "score": 0.0,
                "max_score": max_score,
                "message": "Không thể tạo ràng buộc CHECK (lỗi SQL hoặc dữ liệu hiện tại vi phạm CHECK).",
                "sql_error": _format_sql_error(exc),
                "warnings": warnings,
                "test_cases": [],
            }
        finally:
            revert_impersonation(conn, imp)

        after_checks = _snapshot_checks(conn, dataset.TABLES_DELETE_ORDER, schema_name=schema_name)
        new_checks = after_checks - before_checks
        target_checks = [c for c in new_checks if c[1].upper() == target_table.upper()]

        if not new_checks:
            return {
                "passed": False,
                "score": 0.0,
                "max_score": max_score,
                "message": f"Không tìm thấy ràng buộc CHECK mới nào được tạo trên bảng {target_table}.",
                "warnings": warnings,
                "test_cases": [
                    {"name": f"Tạo CHECK trên bảng {target_table}", "passed": False}
                ],
            }

        if not target_checks:
            actual_tables = ", ".join(sorted({c[1] for c in new_checks}))
            return {
                "passed": False,
                "score": 0.0,
                "max_score": max_score,
                "message": f"Bạn tạo CHECK trên bảng {actual_tables}, nhưng đề yêu cầu bảng {target_table}!",
                "warnings": warnings,
                "test_cases": [
                    {"name": f"Tạo CHECK đúng bảng {target_table}", "passed": False}
                ],
            }

        test_cases: list[dict[str, Any]] = [
            {"name": f"Tạo CHECK trên bảng {target_table}", "passed": True}
        ]
        all_passed = True

        # Run valid boundary tests inside rolled-back transactions
        for vt in question["valid_tests"]:
            test_conn = get_connection(dataset.DB_NAME, autocommit=False)
            ok = False
            detail = None
            vt_imp = False
            try:
                cur = test_conn.cursor()
                if schema_name.lower() != "dbo":
                    cur.execute(f"EXECUTE AS USER = '{schema_user_name(schema_name)}'")
                    while cur.nextset():
                        pass
                    vt_imp = True
                cur.execute(vt["sql"])
                cur.close()
                ok = True
            except DB_ERRORS as exc:
                ok = False
                detail = f"Bị chặn nhầm: {_format_sql_error(exc)}"
            finally:
                try:
                    test_conn.rollback()
                except Exception:
                    pass
                revert_impersonation(test_conn, vt_imp)
                test_conn.close()

            if not ok:
                all_passed = False
            test_cases.append({"name": vt["desc"], "passed": ok, "detail": detail})

        # Run invalid tests (MUST fail with DB_ERRORS)
        for it in question["invalid_tests"]:
            test_conn = get_connection(dataset.DB_NAME, autocommit=False)
            ok = False
            detail = None
            it_imp = False
            try:
                cur = test_conn.cursor()
                if schema_name.lower() != "dbo":
                    cur.execute(f"EXECUTE AS USER = '{schema_user_name(schema_name)}'")
                    while cur.nextset():
                        pass
                    it_imp = True
                cur.execute(it["sql"])
                cur.close()
                ok = False
                detail = "SQL cho phép lưu dữ liệu sai mà không chặn!"
            except DB_ERRORS:
                ok = True
            finally:
                try:
                    test_conn.rollback()
                except Exception:
                    pass
                revert_impersonation(test_conn, it_imp)
                test_conn.close()

            if not ok:
                all_passed = False
            test_cases.append({"name": it["desc"], "passed": ok, "detail": detail})

        duration_ms = round((time.perf_counter() - start) * 1000, 1)
        return {
            "passed": all_passed,
            "score": max_score if all_passed else 0.0,
            "max_score": max_score,
            "duration_ms": duration_ms,
            "message": (
                f"Tuyệt vời! Ràng buộc CHECK trên bảng {target_table} vượt qua tất cả {len(test_cases)} kiểm thử."
                if all_passed
                else "Ràng buộc CHECK chưa đạt tất cả các ca kiểm thử."
            ),
            "warnings": warnings,
            "test_cases": test_cases,
        }
    finally:
        try:
            drop_custom_triggers_and_checks(conn, dataset.TABLES_DELETE_ORDER, schema_name=schema_name)
        finally:
            conn.close()


def _snapshot_triggers(
    conn: Any,
    table_names: list[str] | None = None,
    schema_name: str = "dbo",
) -> dict[str, dict[str, Any]]:
    schema_lower = schema_name.lower()
    allowed = {t.upper() for t in table_names} if table_names is not None else None
    cur = conn.cursor()
    try:
        cur.execute(
            """
            SELECT t.name,
                   OBJECT_SCHEMA_NAME(t.parent_id) AS schema_name,
                   OBJECT_NAME(t.parent_id) AS table_name,
                   te.type_desc
            FROM sys.triggers t
            LEFT JOIN sys.trigger_events te ON t.object_id = te.object_id
            WHERE t.is_ms_shipped = 0
              AND t.parent_class = 1
            """
        )
        triggers: dict[str, dict[str, Any]] = {}
        for trg_name, row_schema, table_name, event_desc in cur.fetchall():
            if (row_schema or "dbo").lower() != schema_lower:
                continue
            if allowed is not None and (table_name or "").upper() not in allowed:
                continue
            info = triggers.setdefault(
                trg_name,
                {
                    "name": trg_name,
                    "schema": row_schema or "dbo",
                    "table": table_name or "",
                    "events": set(),
                },
            )
            if event_desc:
                info["events"].add(event_desc.upper())
        return triggers
    finally:
        cur.close()


def _exec_and_drain(conn: Any, sql: str) -> None:
    cur = conn.cursor()
    try:
        cur.execute(sql)
        while cur.nextset():
            pass
    finally:
        cur.close()


def _fetch_scalar(conn: Any, sql: str) -> Any:
    cur = conn.cursor()
    try:
        cur.execute(sql)
        row = cur.fetchone()
        return _canonical_cell(row[0]) if row else None
    finally:
        cur.close()


def _fetch_rows_canonical(conn: Any, sql: str) -> list[tuple[Any, ...]]:
    cur = conn.cursor()
    try:
        cur.execute(sql)
        return [_row_to_tuple(r) for r in cur.fetchall()]
    finally:
        cur.close()


def _grade_trigger(
    dataset: Any,
    question: dict[str, Any],
    cleaned_sql: str,
    warnings: list[str],
) -> dict[str, Any]:
    max_score = float(question["points"])
    target_table = question["target_table"]
    schema_name = get_dataset_schema(dataset)
    raw_events = question.get("expected_events")
    if raw_events:
        required_events = [e.upper() for e in raw_events]
    else:
        required_events = [question["expected_event"].upper()]
    required_set = set(required_events)
    events_label = ", ".join(required_events)
    start = time.perf_counter()

    conn = get_connection(dataset.DB_NAME, autocommit=True)
    try:
        drop_custom_triggers_and_checks(conn, dataset.TABLES_DELETE_ORDER, schema_name=schema_name)

        imp = impersonate_schema_if_needed(conn, schema_name)
        try:
            execute_batches(conn, cleaned_sql)
        except DB_ERRORS as exc:
            return {
                "passed": False,
                "score": 0.0,
                "max_score": max_score,
                "message": "Không thể tạo Trigger (lỗi cú pháp hoặc tên đối tượng).",
                "sql_error": _format_sql_error(exc),
                "warnings": warnings,
                "test_cases": [],
            }
        finally:
            revert_impersonation(conn, imp)

        triggers = _snapshot_triggers(conn, dataset.TABLES_DELETE_ORDER, schema_name=schema_name)
        if not triggers:
            return {
                "passed": False,
                "score": 0.0,
                "max_score": max_score,
                "message": "Không tìm thấy Trigger nào được tạo. Hãy kiểm tra lại lệnh CREATE TRIGGER.",
                "warnings": warnings,
                "test_cases": [
                    {"name": f"Tạo Trigger trên bảng {target_table}", "passed": False}
                ],
            }

        matching_table = [
            t for t in triggers.values() if t["table"].upper() == target_table.upper()
        ]
        if not matching_table:
            actual_tables = ", ".join(sorted({t["table"] for t in triggers.values()}))
            return {
                "passed": False,
                "score": 0.0,
                "max_score": max_score,
                "message": (
                    f"Bạn đang gắn Trigger lên bảng {actual_tables}, "
                    f"nhưng đề yêu cầu gắn lên bảng {target_table}!"
                ),
                "warnings": warnings,
                "test_cases": [
                    {"name": f"Gắn Trigger đúng bảng {target_table}", "passed": False}
                ],
            }

        covered_events = {ev for t in matching_table for ev in t["events"]}
        if not required_set.issubset(covered_events):
            actual_events = ", ".join(sorted(covered_events)) or "không có"
            missing_events = ", ".join(sorted(required_set - covered_events))
            return {
                "passed": False,
                "score": 0.0,
                "max_score": max_score,
                "message": (
                    f"Trigger trên bảng {target_table} đang bắt sự kiện ({actual_events}), "
                    f"nhưng đề yêu cầu bắt đủ ({events_label}) — đang thiếu: {missing_events}!"
                ),
                "warnings": warnings,
                "test_cases": [
                    {"name": f"Gắn Trigger đúng bảng {target_table}", "passed": True},
                    {"name": f"Bắt đủ sự kiện FOR {events_label}", "passed": False},
                ],
            }

        test_cases: list[dict[str, Any]] = [
            {"name": f"Gắn Trigger đúng bảng {target_table} (FOR {events_label})", "passed": True}
        ]
        all_passed = True

        mode = question["mode"]
        imp = impersonate_schema_if_needed(conn, schema_name)
        try:
            if mode == "aggregate_sync":
                all_passed = _run_aggregate_tests(conn, question, test_cases)
            elif mode == "calc_or_validate":
                all_passed = _run_calc_or_validate_tests(conn, question, test_cases)
            elif mode == "validate_only":
                all_passed = _run_validate_only_tests(conn, question, test_cases)
        finally:
            revert_impersonation(conn, imp)

        duration_ms = round((time.perf_counter() - start) * 1000, 1)
        return {
            "passed": all_passed,
            "score": max_score if all_passed else 0.0,
            "max_score": max_score,
            "duration_ms": duration_ms,
            "message": (
                f"Xuất sắc! Trigger trên {target_table} (FOR {events_label}) vượt qua tất cả {len(test_cases)} kiểm thử (kể cả xử lý nhiều dòng)."
                if all_passed
                else "Trigger chưa vượt qua hết các ca kiểm thử."
            ),
            "warnings": warnings,
            "test_cases": test_cases,
        }
    finally:
        conn.close()
        # Always restore clean seed state and remove student triggers
        reset_database_data(
            dataset.DB_NAME,
            dataset.TABLES_DELETE_ORDER,
            dataset.SEED_SQL,
            schema_name=schema_name,
        )


def _run_aggregate_tests(
    conn: Any,
    question: dict[str, Any],
    test_cases: list[dict[str, Any]],
) -> bool:
    all_passed = True
    for test in question["aggregate_tests"]:
        should_fail = bool(test.get("should_fail", False))
        if should_fail:
            threw = False
            try:
                _exec_and_drain(conn, test["sql"])
            except DB_ERRORS:
                threw = True

            if not threw:
                all_passed = False
                test_cases.append(
                    {
                        "name": test["desc"],
                        "passed": False,
                        "detail": "Trigger không chặn thao tác vi phạm (thiếu RAISERROR / ROLLBACK TRANSACTION)!",
                    }
                )
                continue

            sub_ok = True
            failures: list[str] = []
            for exp in test.get("expectations", []):
                actual = _fetch_scalar(conn, exp["verify_sql"])
                expected = _canonical_cell(exp["expected"])
                if actual != expected:
                    sub_ok = False
                    failures.append(
                        f"Trigger có báo lỗi nhưng QUÊN gọi ROLLBACK TRANSACTION! {exp['label']} (thực tế: {actual}, mong đợi: {expected})"
                    )
            if not sub_ok:
                all_passed = False
            test_cases.append(
                {
                    "name": test["desc"],
                    "passed": sub_ok,
                    "detail": "; ".join(failures) if failures else None,
                }
            )
            continue

        try:
            _exec_and_drain(conn, test["sql"])
        except DB_ERRORS as exc:
            all_passed = False
            test_cases.append(
                {
                    "name": test["desc"],
                    "passed": False,
                    "detail": f"Lệnh bị lỗi khi chạy Trigger: {_format_sql_error(exc)}",
                }
            )
            continue

        sub_ok = True
        failures = []
        for exp in test.get("expectations", []):
            actual = _fetch_scalar(conn, exp["verify_sql"])
            expected = _canonical_cell(exp["expected"])
            if actual != expected:
                sub_ok = False
                failures.append(f"{exp['label']} (thực tế: {actual}, mong đợi: {expected})")

        if not sub_ok:
            all_passed = False
        test_cases.append(
            {
                "name": test["desc"],
                "passed": sub_ok,
                "detail": "; ".join(failures) if failures else None,
            }
        )
    return all_passed


def _run_validate_only_tests(
    conn: Any,
    question: dict[str, Any],
    test_cases: list[dict[str, Any]],
) -> bool:
    all_passed = True
    for case in question["validation_cases"]:
        should_succeed = bool(case["should_succeed"])
        threw = False
        err_msg: str | None = None
        try:
            _exec_and_drain(conn, case["sql"])
        except DB_ERRORS as exc:
            threw = True
            err_msg = _format_sql_error(exc)

        ok = True
        detail: str | None = None
        if should_succeed:
            if threw:
                ok = False
                detail = f"Dữ liệu hợp lệ nhưng bị Trigger chặn nhầm: {err_msg}"
            elif "verify_sql" in case:
                actual = _fetch_scalar(conn, case["verify_sql"])
                expected = _canonical_cell(case["expected"])
                if actual != expected:
                    ok = False
                    detail = f"{case.get('verify_label', 'Giá trị kiểm tra')} (thực tế: {actual}, mong đợi: {expected})"
        else:
            if not threw:
                ok = False
                detail = "Trigger không chặn dữ liệu vi phạm! (Cẩn thận lỗi dùng biến @x nếu sai ở test nhiều dòng)."
            elif "verify_sql" in case:
                actual = _fetch_scalar(conn, case["verify_sql"])
                expected = _canonical_cell(case["expected"])
                if actual != expected:
                    ok = False
                    detail = (
                        "Trigger có báo lỗi (RAISERROR) nhưng QUÊN gọi ROLLBACK TRANSACTION "
                        f"nên dữ liệu sai vẫn bị lưu! (thực tế: {actual}, mong đợi: {expected})"
                    )

        if not ok:
            all_passed = False
        test_cases.append({"name": case["desc"], "passed": ok, "detail": detail})
    return all_passed


def _run_calc_or_validate_tests(
    conn: Any,
    question: dict[str, Any],
    test_cases: list[dict[str, Any]],
) -> bool:
    before_probe_val = _fetch_scalar(conn, question["probe_check_sql"])
    probe_rejected = False
    try:
        _exec_and_drain(conn, question["probe_sql"])
    except DB_ERRORS:
        probe_rejected = True

    if probe_rejected:
        after_probe_val = _fetch_scalar(conn, question["probe_check_sql"])
        if after_probe_val != before_probe_val:
            test_cases.append(
                {
                    "name": "Kiểm tra hủy giao dịch (ROLLBACK TRANSACTION) khi dữ liệu sai",
                    "passed": False,
                    "detail": (
                        "Trigger có báo lỗi (RAISERROR) nhưng QUÊN gọi ROLLBACK TRANSACTION, "
                        "nên dữ liệu sai vẫn bị lưu vào bảng!"
                    ),
                }
            )
            return False

        # Validation style trigger (ROLLBACK on invalid ThanhTien)
        test_cases.append(
            {
                "name": "Kiểu Trigger: Kiểm tra & ROLLBACK khi ThanhTien sai",
                "passed": True,
            }
        )
        vt = question["validation_tests"]
        checks = [
            ("1 dòng hợp lệ phải được phép lưu", vt["valid_single"], True),
            ("1 dòng sai ThanhTien phải bị chặn", vt["invalid_single"], False),
            ("Nhiều dòng đều hợp lệ phải được phép lưu", vt["valid_multi"], True),
            ("Nhiều dòng có 1 dòng sai (dòng cuối sai) phải bị chặn", vt["invalid_multi"], False),
        ]
        if "invalid_multi_2" in vt:
            checks.append(
                ("Nhiều dòng có 1 dòng sai (dòng đầu sai) phải bị chặn", vt["invalid_multi_2"], False)
            )

        all_passed = True
        for label, sql, should_succeed in checks:
            ok = False
            detail = None
            try:
                _exec_and_drain(conn, sql)
                if should_succeed:
                    ok = True
                else:
                    ok = False
                    detail = "Trigger không chặn dữ liệu sai! (Cẩn thận lỗi chỉ lấy 1 dòng bằng biến @x nếu sai ở test nhiều dòng)."
            except DB_ERRORS as exc:
                if should_succeed:
                    ok = False
                    detail = f"Dữ liệu hợp lệ nhưng bị Trigger chặn nhầm: {_format_sql_error(exc)}"
                else:
                    ok = True

            if not ok:
                all_passed = False
            test_cases.append({"name": label, "passed": ok, "detail": detail})
        return all_passed

    # Auto-update style trigger: probe_sql succeeded -> verify ThanhTien was recalculated
    actual_probe = _fetch_scalar(conn, question["probe_check_sql"])
    expected_probe = _canonical_cell(question["probe_expected"])
    if actual_probe != expected_probe:
        test_cases.append(
            {
                "name": "Kiểm tra tính lại ThanhTien cho 1 dòng",
                "passed": False,
                "detail": (
                    f"Trigger cho phép lưu ThanhTien = {actual_probe} mà không tính lại thành {expected_probe} "
                    "cũng không ROLLBACK!"
                ),
            }
        )
        return False

    test_cases.append(
        {
            "name": f"Kiểu Trigger: Tự động tính lại ThanhTien cho 1 dòng (= {expected_probe})",
            "passed": True,
        }
    )

    auto = question["auto_tests"]
    try:
        _exec_and_drain(conn, auto["multi_sql"])
    except DB_ERRORS as exc:
        test_cases.append(
            {
                "name": "Tự động tính lại ThanhTien cho nhiều dòng cùng lúc",
                "passed": False,
                "detail": f"Lỗi khi thực thi trên nhiều dòng: {_format_sql_error(exc)}",
            }
        )
        return False

    actual_multi = _fetch_rows_canonical(conn, auto["multi_verify_sql"])
    expected_multi = [_row_to_tuple(r) for r in auto["multi_expected"]]
    multi_ok = actual_multi == expected_multi
    test_cases.append(
        {
            "name": "Tự động tính lại ThanhTien cho nhiều dòng cùng lúc",
            "passed": multi_ok,
            "detail": (
                None
                if multi_ok
                else f"Kết quả thực tế: {actual_multi}, mong đợi: {expected_multi} (cẩn thận lỗi dùng biến @x thay vì JOIN inserted!)."
            ),
        }
    )
    return multi_ok


def _fetch_raw_rows(conn: Any, sql: str) -> list[tuple[Any, ...]]:
    """Execute a metadata query and return raw tuples, closing cursor before returning."""
    cur = conn.cursor()
    try:
        cur.execute(sql)
        return [tuple(r) for r in cur.fetchall()]
    finally:
        cur.close()


def _parse_base_type(type_str: str) -> str:
    """Extract normalized base SQL type name (e.g., 'nvarchar(50)' -> 'nvarchar')."""
    return re.split(r"\s*\(", type_str.strip().lower(), maxsplit=1)[0].strip()


def _create_ddl_sandbox(conn: Any) -> tuple[str, str]:
    """Create an isolated temporary SQL user and schema for DDL grading/preview."""
    token = uuid.uuid4().hex[:8]
    schema_name = f"ddl_{token}"
    user_name = f"ddl_u_{token}"
    try:
        _exec_and_drain(conn, f"CREATE USER [{user_name}] WITHOUT LOGIN")
        _exec_and_drain(
            conn, f"CREATE SCHEMA [{schema_name}] AUTHORIZATION [{user_name}]"
        )
        _exec_and_drain(
            conn, f"ALTER USER [{user_name}] WITH DEFAULT_SCHEMA = [{schema_name}]"
        )
        _exec_and_drain(conn, f"GRANT CREATE TABLE TO [{user_name}]")
        _exec_and_drain(
            conn,
            f"DENY SELECT, INSERT, UPDATE, DELETE, ALTER, REFERENCES ON SCHEMA::[dbo] TO [{user_name}]",
        )
        return schema_name, user_name
    except Exception:
        _cleanup_ddl_sandbox_on_conn(conn, schema_name, user_name)
        raise


def _cleanup_ddl_sandbox_on_conn(conn: Any, schema_name: str, user_name: str) -> None:
    """Drop all objects inside a DDL sandbox schema, then the schema, then its owner user."""
    fk_rows = _fetch_raw_rows(
        conn,
        f"""
        SELECT OBJECT_NAME(parent_object_id), name
        FROM sys.foreign_keys
        WHERE schema_id = SCHEMA_ID('{schema_name}')
        """,
    )
    for tbl, fk_name in fk_rows:
        _exec_and_drain(
            conn, f"ALTER TABLE [{schema_name}].[{tbl}] DROP CONSTRAINT [{fk_name}]"
        )

    non_tables = _fetch_raw_rows(
        conn,
        f"""
        SELECT type, name
        FROM sys.objects
        WHERE schema_id = SCHEMA_ID('{schema_name}')
          AND type IN ('V', 'P', 'FN', 'IF', 'TF')
        """,
    )
    type_kw_map = {
        "V": "VIEW",
        "P": "PROCEDURE",
        "FN": "FUNCTION",
        "IF": "FUNCTION",
        "TF": "FUNCTION",
    }
    for obj_type, obj_name in non_tables:
        kw = type_kw_map.get((obj_type or "").strip().upper())
        if kw:
            _exec_and_drain(conn, f"DROP {kw} [{schema_name}].[{obj_name}]")

    table_rows = _fetch_raw_rows(
        conn,
        f"SELECT name FROM sys.tables WHERE schema_id = SCHEMA_ID('{schema_name}')",
    )
    for (tbl,) in table_rows:
        _exec_and_drain(conn, f"DROP TABLE [{schema_name}].[{tbl}]")

    _exec_and_drain(
        conn,
        f"IF SCHEMA_ID('{schema_name}') IS NOT NULL DROP SCHEMA [{schema_name}]",
    )
    _exec_and_drain(
        conn,
        f"IF DATABASE_PRINCIPAL_ID('{user_name}') IS NOT NULL DROP USER [{user_name}]",
    )


def _cleanup_ddl_sandbox(
    db_name: str,
    conn: Any | None,
    schema_name: str,
    user_name: str,
    impersonated: bool,
) -> None:
    """Safely revert impersonation (falling back to a fresh connection if needed) and drop sandbox."""
    cleanup_conn: Any | None = None
    target_conn = conn
    try:
        if impersonated and target_conn is not None:
            try:
                _exec_and_drain(target_conn, "REVERT")
            except Exception:
                target_conn = None

        if target_conn is None:
            cleanup_conn = get_connection(db_name, autocommit=True)
            target_conn = cleanup_conn

        try:
            _cleanup_ddl_sandbox_on_conn(target_conn, schema_name, user_name)
        except Exception:
            if cleanup_conn is None:
                cleanup_conn = get_connection(db_name, autocommit=True)
                _cleanup_ddl_sandbox_on_conn(cleanup_conn, schema_name, user_name)
            else:
                raise
    finally:
        if cleanup_conn is not None:
            try:
                cleanup_conn.close()
            except Exception:
                pass


def _preview_ddl(
    dataset: Any,
    cleaned_sql: str,
    warnings: list[str],
) -> dict[str, Any]:
    """Run student DDL in an isolated temporary schema to preview table/PK/FK creation."""
    start = time.perf_counter()
    conn = get_connection(dataset.DB_NAME, autocommit=True)
    schema_name = ""
    user_name = ""
    impersonated = False
    try:
        schema_name, user_name = _create_ddl_sandbox(conn)
        _exec_and_drain(conn, f"EXECUTE AS USER = '{user_name}'")
        impersonated = True
        execute_batches(conn, cleaned_sql)
        _exec_and_drain(conn, "REVERT")
        impersonated = False

        tbl_count = _fetch_scalar(
            conn,
            f"SELECT COUNT(*) FROM sys.tables WHERE schema_id = SCHEMA_ID('{schema_name}')",
        ) or 0
        pk_count = _fetch_scalar(
            conn,
            f"SELECT COUNT(*) FROM sys.key_constraints WHERE type = 'PK' AND schema_id = SCHEMA_ID('{schema_name}')",
        ) or 0
        fk_count = _fetch_scalar(
            conn,
            f"SELECT COUNT(*) FROM sys.foreign_keys WHERE schema_id = SCHEMA_ID('{schema_name}')",
        ) or 0

        duration_ms = round((time.perf_counter() - start) * 1000, 1)
        return {
            "ok": True,
            "has_result_set": False,
            "columns": [],
            "rows": [],
            "row_count": 0,
            "truncated": False,
            "duration_ms": duration_ms,
            "warnings": warnings,
            "message": (
                f"Chạy thử DDL thành công trong vùng cách ly: đã tạo {tbl_count} bảng, "
                f"{pk_count} khóa chính, {fk_count} khóa ngoại ({duration_ms} ms). "
                "Hãy bấm 'Nộp & Chấm điểm' để chấm chi tiết từng bảng, cột và khóa!"
            ),
        }
    finally:
        try:
            if schema_name and user_name:
                _cleanup_ddl_sandbox(
                    dataset.DB_NAME, conn, schema_name, user_name, impersonated
                )
        finally:
            try:
                conn.close()
            except Exception:
                pass


def _grade_ddl(
    dataset: Any,
    question: dict[str, Any],
    cleaned_sql: str,
    warnings: list[str],
) -> dict[str, Any]:
    """Grade Câu 1 DDL statements (CREATE TABLE + PK + FK + seed check) inside an isolated schema."""
    max_score = float(question["points"])
    start = time.perf_counter()
    conn = get_connection(dataset.DB_NAME, autocommit=True)
    schema_name = ""
    user_name = ""
    impersonated = False

    try:
        schema_name, user_name = _create_ddl_sandbox(conn)

        try:
            _exec_and_drain(conn, f"EXECUTE AS USER = '{user_name}'")
            impersonated = True
            execute_batches(conn, cleaned_sql)
            _exec_and_drain(conn, "REVERT")
            impersonated = False
        except DB_ERRORS as exc:
            err_msg = _format_sql_error(exc)
            duration_ms = round((time.perf_counter() - start) * 1000, 1)
            return {
                "passed": False,
                "score": 0.0,
                "max_score": max_score,
                "duration_ms": duration_ms,
                "message": "Lỗi cú pháp hoặc thực thi khi tạo bảng / ràng buộc.",
                "sql_error": err_msg,
                "warnings": warnings,
                "test_cases": [
                    {
                        "name": "Thực thi lệnh tạo bảng & ràng buộc không lỗi",
                        "passed": False,
                        "detail": err_msg,
                    }
                ],
            }

        test_cases: list[dict[str, Any]] = [
            {
                "name": "Thực thi lệnh tạo bảng & ràng buộc không lỗi",
                "passed": True,
            }
        ]

        # TC2: All expected tables exist
        tbl_rows = _fetch_raw_rows(
            conn,
            f"SELECT name FROM sys.tables WHERE schema_id = SCHEMA_ID('{schema_name}')",
        )
        actual_tables: dict[str, str] = {r[0].upper(): r[0] for r in tbl_rows}
        expected_table_names = [m["table"] for m in dataset.SCHEMA_META]
        missing_tables = [t for t in expected_table_names if t.upper() not in actual_tables]
        tc2_ok = len(missing_tables) == 0
        test_cases.append(
            {
                "name": f"Tạo đủ {len(expected_table_names)} bảng theo lược đồ",
                "passed": tc2_ok,
                "detail": (
                    None
                    if tc2_ok
                    else f"Còn thiếu {len(missing_tables)} bảng: {', '.join(missing_tables)}."
                ),
            }
        )

        # TC3: All columns & compatible SQL Server types
        col_rows = _fetch_raw_rows(
            conn,
            f"""
            SELECT t.name AS table_name,
                   c.name AS col_name,
                   TYPE_NAME(c.user_type_id) AS type_name
            FROM sys.tables t
            JOIN sys.columns c ON t.object_id = c.object_id
            WHERE t.schema_id = SCHEMA_ID('{schema_name}')
            ORDER BY t.name, c.column_id
            """,
        )
        actual_cols: dict[str, dict[str, str]] = {}
        for tbl_name, col_name, type_name in col_rows:
            actual_cols.setdefault(tbl_name.upper(), {})[col_name.upper()] = (
                type_name or ""
            ).lower()

        missing_cols: list[str] = []
        wrong_types: list[str] = []
        unicode_warn = False
        for tbl_meta in dataset.SCHEMA_META:
            tbl_upper = tbl_meta["table"].upper()
            if tbl_upper not in actual_cols:
                continue
            tbl_actual_cols = actual_cols[tbl_upper]
            for col_meta in tbl_meta["columns"]:
                col_name = col_meta["name"]
                col_upper = col_name.upper()
                if col_upper not in tbl_actual_cols:
                    missing_cols.append(f"{tbl_meta['table']}.{col_name}")
                    continue
                actual_t = tbl_actual_cols[col_upper]
                exp_base = _parse_base_type(col_meta["type"])
                allowed = _DDL_TYPE_FAMILIES.get(exp_base, {exp_base})
                if actual_t not in allowed:
                    wrong_types.append(
                        f"{tbl_meta['table']}.{col_name} (đang dùng {actual_t}, cần {col_meta['type']})"
                    )
                elif exp_base == "nvarchar" and actual_t in {"char", "varchar"}:
                    unicode_warn = True

        if unicode_warn:
            warnings.append(
                "Một số cột tiếng Việt đang dùng char/varchar thay vì nvarchar (nên dùng nvarchar để không mất dấu tiếng Việt)."
            )

        tc3_parts: list[str] = []
        if not tc2_ok:
            tc3_parts.append(f"Chưa kiểm tra cột của bảng thiếu ({', '.join(missing_tables)})")
        if missing_cols:
            tc3_parts.append(f"Thiếu cột: {', '.join(missing_cols)}")
        if wrong_types:
            tc3_parts.append(f"Sai kiểu dữ liệu: {', '.join(wrong_types)}")

        tc3_ok = tc2_ok and not missing_cols and not wrong_types
        test_cases.append(
            {
                "name": "Đủ thuộc tính và kiểu dữ liệu tương thích cho các bảng",
                "passed": tc3_ok,
                "detail": "; ".join(tc3_parts) if tc3_parts else None,
            }
        )

        # TC4: Primary keys (single + composite)
        pk_rows = _fetch_raw_rows(
            conn,
            f"""
            SELECT t.name AS table_name,
                   c.name AS col_name
            FROM sys.key_constraints kc
            JOIN sys.tables t ON kc.parent_object_id = t.object_id
            JOIN sys.index_columns ic
              ON kc.parent_object_id = ic.object_id AND kc.unique_index_id = ic.index_id
            JOIN sys.columns c
              ON ic.object_id = c.object_id AND ic.column_id = c.column_id
            WHERE kc.type = 'PK'
              AND t.schema_id = SCHEMA_ID('{schema_name}')
            """,
        )
        actual_pks: dict[str, set[str]] = {}
        for tbl_name, col_name in pk_rows:
            actual_pks.setdefault(tbl_name.upper(), set()).add(col_name.upper())

        pk_errors: list[str] = []
        for tbl_meta in dataset.SCHEMA_META:
            tbl_name = tbl_meta["table"]
            exp_pk_cols = [c["name"] for c in tbl_meta["columns"] if c["pk"]]
            exp_pk_set = {c.upper() for c in exp_pk_cols}
            if tbl_name.upper() not in actual_tables:
                pk_errors.append(f"{tbl_name} (chưa có bảng)")
                continue
            act_pk_set = actual_pks.get(tbl_name.upper(), set())
            if act_pk_set != exp_pk_set:
                exp_disp = ", ".join(exp_pk_cols)
                if not act_pk_set:
                    pk_errors.append(f"{tbl_name} (thiếu PK ({exp_disp}))")
                else:
                    pk_errors.append(
                        f"{tbl_name} (đang là ({', '.join(sorted(act_pk_set))}), cần ({exp_disp}))"
                    )

        tc4_ok = len(pk_errors) == 0
        test_cases.append(
            {
                "name": f"Khai báo đúng khóa chính (PRIMARY KEY) cho cả {len(expected_table_names)} bảng",
                "passed": tc4_ok,
                "detail": "; ".join(pk_errors) if pk_errors else None,
            }
        )

        # TC5: Foreign keys
        fk_rows = _fetch_raw_rows(
            conn,
            f"""
            SELECT pt.name AS parent_table,
                   pc.name AS parent_col,
                   rt.name AS ref_table,
                   rc.name AS ref_col
            FROM sys.foreign_keys fk
            JOIN sys.foreign_key_columns fkc ON fk.object_id = fkc.constraint_object_id
            JOIN sys.tables pt ON fkc.parent_object_id = pt.object_id
            JOIN sys.columns pc
              ON fkc.parent_object_id = pc.object_id AND fkc.parent_column_id = pc.column_id
            JOIN sys.tables rt ON fkc.referenced_object_id = rt.object_id
            JOIN sys.columns rc
              ON fkc.referenced_object_id = rc.object_id AND fkc.referenced_column_id = rc.column_id
            WHERE pt.schema_id = SCHEMA_ID('{schema_name}')
              AND rt.schema_id = SCHEMA_ID('{schema_name}')
            """,
        )
        actual_fks = {
            (r[0].upper(), r[1].upper(), r[2].upper(), r[3].upper()) for r in fk_rows
        }
        expected_fk_count = 0
        missing_fks: list[str] = []
        for tbl_meta in dataset.SCHEMA_META:
            for col_meta in tbl_meta["columns"]:
                fk_spec = col_meta.get("fk")
                if not fk_spec:
                    continue
                expected_fk_count += 1
                m = re.match(
                    r"^([A-Za-z0-9_]+)\(([A-Za-z0-9_]+)\)$", fk_spec.strip()
                )
                if not m:
                    continue
                ref_tbl, ref_col = m.group(1), m.group(2)
                key = (
                    tbl_meta["table"].upper(),
                    col_meta["name"].upper(),
                    ref_tbl.upper(),
                    ref_col.upper(),
                )
                if key not in actual_fks:
                    missing_fks.append(
                        f"{tbl_meta['table']}({col_meta['name']}) -> {fk_spec}"
                    )

        tc5_ok = len(missing_fks) == 0
        test_cases.append(
            {
                "name": f"Khai báo đầy đủ {expected_fk_count} khóa ngoại (FOREIGN KEY)",
                "passed": tc5_ok,
                "detail": (
                    f"Thiếu khóa ngoại: {'; '.join(missing_fks)}"
                    if missing_fks
                    else None
                ),
            }
        )

        # TC6: Behavioral seed test inside sandbox
        tc6_ok = False
        tc6_detail: str | None = None
        if tc2_ok and tc3_ok:
            try:
                _exec_and_drain(conn, f"EXECUTE AS USER = '{user_name}'")
                impersonated = True
                _exec_and_drain(conn, "SET DATEFORMAT ymd;")
                execute_batches(conn, dataset.SEED_SQL)
                _exec_and_drain(conn, "REVERT")
                impersonated = False
                tc6_ok = True
            except DB_ERRORS as exc:
                tc6_ok = False
                tc6_detail = (
                    "Không chèn được dữ liệu mẫu vào các bảng vừa tạo "
                    "(kiểm tra độ dài chuỗi, kiểu số/ngày, hoặc NULL/NOT NULL): "
                    f"{_format_sql_error(exc)}"
                )
        else:
            tc6_detail = "Cần tạo đủ bảng và cột hợp lệ trước khi chèn thử dữ liệu mẫu."

        test_cases.append(
            {
                "name": "Chèn thử dữ liệu mẫu vào hệ thống bảng vừa tạo",
                "passed": tc6_ok,
                "detail": tc6_detail,
            }
        )

        all_passed = all(tc["passed"] for tc in test_cases)
        duration_ms = round((time.perf_counter() - start) * 1000, 1)
        return {
            "passed": all_passed,
            "score": max_score if all_passed else 0.0,
            "max_score": max_score,
            "duration_ms": duration_ms,
            "message": (
                f"Tuyệt vời! Bạn đã tạo đủ {len(expected_table_names)} bảng, khóa chính, khóa ngoại và dữ liệu mẫu chạy chuẩn ({duration_ms} ms)."
                if all_passed
                else "Bài tạo bảng & khóa chưa đạt hết các tiêu chí kiểm tra bên dưới."
            ),
            "warnings": warnings,
            "test_cases": test_cases,
        }
    finally:
        try:
            if schema_name and user_name:
                _cleanup_ddl_sandbox(
                    dataset.DB_NAME, conn, schema_name, user_name, impersonated
                )
        finally:
            try:
                conn.close()
            except Exception:
                pass
