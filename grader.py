"""SQL preview execution and auto-grading engine for UIT SQL Judge."""

from __future__ import annotations

import re
import threading
import time
from collections import Counter
from typing import Any

from datasets import DATASETS
from db import (
    DB_ERRORS,
    drop_custom_triggers_and_checks,
    execute_batches,
    get_connection,
    is_cloud_configured,
    is_cloud_mode,
    is_vercel_env,
    reset_database_data,
    sanitize_student_sql,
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
) -> tuple[list[str] | None, list[list[Any]], bool, float]:
    """Run SQL inside a rolled-back transaction and return the last result set."""
    conn = get_connection(db_name, autocommit=False)
    start = time.perf_counter()
    columns: list[str] | None = None
    rows: list[list[Any]] = []
    truncated = False

    try:
        cur = conn.cursor()
        try:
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
        conn.close()

    duration_ms = round((time.perf_counter() - start) * 1000, 1)
    return columns, rows, truncated, duration_ms


def run_preview_query(db_key: str, sql: str) -> dict[str, Any]:
    """Run student SQL safely inside a rolled-back transaction for previewing results."""
    dataset = DATASETS.get(db_key)
    if not dataset:
        return {"ok": False, "error": f"Không tìm thấy CSDL '{db_key}'."}

    if (is_vercel_env() or is_cloud_mode()) and not is_cloud_configured():
        return {"ok": False, "error": _CLOUD_SETUP_MSG, "warnings": []}

    try:
        cleaned_sql, warnings = sanitize_student_sql(sql)
    except ValueError as exc:
        return {"ok": False, "error": str(exc), "warnings": []}

    if not cleaned_sql:
        return {"ok": False, "error": "Vui lòng nhập câu lệnh SQL trước khi chạy.", "warnings": warnings}

    vn_warn = _detect_unprefixed_vietnamese(cleaned_sql)
    if vn_warn:
        warnings.append(vn_warn)

    try:
        columns, rows, truncated, duration_ms = _execute_select_in_rollback(
            dataset.DB_NAME, cleaned_sql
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

    if (is_vercel_env() or is_cloud_mode()) and not is_cloud_configured():
        return {
            "passed": False,
            "score": 0.0,
            "max_score": max_score,
            "message": _CLOUD_SETUP_MSG,
            "warnings": [],
            "test_cases": [],
        }

    try:
        cleaned_sql, warnings = sanitize_student_sql(sql)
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

    q_type = question["type"]
    try:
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
    try:
        student_cols, student_rows, _, duration_ms = _execute_select_in_rollback(
            dataset.DB_NAME, cleaned_sql, max_rows=1000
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
        dataset.DB_NAME, question["solution"], max_rows=1000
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
) -> set[tuple[str, str, str]]:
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
            if allowed is None or (r[1] or "").upper() in allowed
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
    start = time.perf_counter()

    conn = get_connection(dataset.DB_NAME, autocommit=True)
    try:
        drop_custom_triggers_and_checks(conn, dataset.TABLES_DELETE_ORDER)
        before_checks = _snapshot_checks(conn, dataset.TABLES_DELETE_ORDER)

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

        after_checks = _snapshot_checks(conn, dataset.TABLES_DELETE_ORDER)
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
            try:
                cur = test_conn.cursor()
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
                test_conn.close()

            if not ok:
                all_passed = False
            test_cases.append({"name": vt["desc"], "passed": ok, "detail": detail})

        # Run invalid tests (MUST fail with DB_ERRORS)
        for it in question["invalid_tests"]:
            test_conn = get_connection(dataset.DB_NAME, autocommit=False)
            ok = False
            detail = None
            try:
                cur = test_conn.cursor()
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
            drop_custom_triggers_and_checks(conn, dataset.TABLES_DELETE_ORDER)
        finally:
            conn.close()


def _snapshot_triggers(
    conn: Any,
    table_names: list[str] | None = None,
) -> dict[str, dict[str, Any]]:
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
        for trg_name, schema_name, table_name, event_desc in cur.fetchall():
            if allowed is not None and (table_name or "").upper() not in allowed:
                continue
            info = triggers.setdefault(
                trg_name,
                {
                    "name": trg_name,
                    "schema": schema_name or "dbo",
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
    expected_event = question["expected_event"].upper()
    start = time.perf_counter()

    conn = get_connection(dataset.DB_NAME, autocommit=True)
    try:
        drop_custom_triggers_and_checks(conn, dataset.TABLES_DELETE_ORDER)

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

        triggers = _snapshot_triggers(conn, dataset.TABLES_DELETE_ORDER)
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

        matching_event = [t for t in matching_table if expected_event in t["events"]]
        if not matching_event:
            actual_events = ", ".join(
                sorted({ev for t in matching_table for ev in t["events"]})
            )
            return {
                "passed": False,
                "score": 0.0,
                "max_score": max_score,
                "message": (
                    f"Trigger trên bảng {target_table} đang bắt sự kiện ({actual_events}), "
                    f"nhưng đề yêu cầu thao tác {expected_event}!"
                ),
                "warnings": warnings,
                "test_cases": [
                    {"name": f"Gắn Trigger đúng bảng {target_table}", "passed": True},
                    {"name": f"Bắt sự kiện FOR {expected_event}", "passed": False},
                ],
            }

        test_cases: list[dict[str, Any]] = [
            {"name": f"Gắn Trigger đúng bảng {target_table} (FOR {expected_event})", "passed": True}
        ]
        all_passed = True

        mode = question["mode"]
        if mode == "aggregate_sync":
            all_passed = _run_aggregate_tests(conn, question, test_cases)
        elif mode == "calc_or_validate":
            all_passed = _run_calc_or_validate_tests(conn, question, test_cases)

        duration_ms = round((time.perf_counter() - start) * 1000, 1)
        return {
            "passed": all_passed,
            "score": max_score if all_passed else 0.0,
            "max_score": max_score,
            "duration_ms": duration_ms,
            "message": (
                f"Xuất sắc! Trigger trên {target_table} (FOR {expected_event}) vượt qua tất cả {len(test_cases)} kiểm thử (kể cả xử lý nhiều dòng)."
                if all_passed
                else "Trigger chưa vượt qua hết các ca kiểm thử."
            ),
            "warnings": warnings,
            "test_cases": test_cases,
        }
    finally:
        conn.close()
        # Always restore clean seed state and remove student triggers
        reset_database_data(dataset.DB_NAME, dataset.TABLES_DELETE_ORDER, dataset.SEED_SQL)


def _run_aggregate_tests(
    conn: Any,
    question: dict[str, Any],
    test_cases: list[dict[str, Any]],
) -> bool:
    all_passed = True
    for test in question["aggregate_tests"]:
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
        failures: list[str] = []
        for exp in test["expectations"]:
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
