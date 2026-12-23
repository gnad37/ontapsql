"""SQL Server connection (local pyodbc + cloud pymssql), sanitization, and reset helpers."""

from __future__ import annotations

import datetime
import decimal
import os
import re
from typing import Any

try:
    import pyodbc  # type: ignore
except ImportError:
    pyodbc = None  # type: ignore

try:
    import pymssql  # type: ignore
except ImportError:
    pymssql = None  # type: ignore

_error_classes: list[type[BaseException]] = []
if pyodbc is not None:
    _error_classes.append(pyodbc.Error)
if pymssql is not None:
    _error_classes.append(pymssql.Error)
DB_ERRORS: tuple[type[BaseException], ...] = tuple(_error_classes) or (Exception,)

PREFERRED_DRIVERS = (
    "ODBC Driver 18 for SQL Server",
    "ODBC Driver 17 for SQL Server",
)

DANGEROUS_PATTERNS = (
    (re.compile(r"\bDROP\s+DATABASE\b", re.IGNORECASE), "DROP DATABASE"),
    (re.compile(r"\bCREATE\s+DATABASE\b", re.IGNORECASE), "CREATE DATABASE"),
    (re.compile(r"\bALTER\s+DATABASE\b", re.IGNORECASE), "ALTER DATABASE"),
    (re.compile(r"\bSHUTDOWN\b", re.IGNORECASE), "SHUTDOWN"),
    (re.compile(r"\bxp_cmdshell\b", re.IGNORECASE), "xp_cmdshell"),
    (re.compile(r"\bsp_configure\b", re.IGNORECASE), "sp_configure"),
    (re.compile(r"\bREVERT\b", re.IGNORECASE), "REVERT"),
    (re.compile(r"\bEXECUTE\s+AS\b", re.IGNORECASE), "EXECUTE AS"),
    (re.compile(r"\bEXEC\s*\(", re.IGNORECASE), "EXEC(...)"),
    (re.compile(r"\bsp_executesql\b", re.IGNORECASE), "sp_executesql"),
)

USE_STATEMENT_RE = re.compile(
    r"(?im)^\s*USE\s+\[?[\w.\-]+\]?\s*;?\s*(?:--[^\n]*)?$"
)
CREATE_DB_LINE_RE = re.compile(
    r"(?im)^\s*CREATE\s+DATABASE\s+\[?[\w.\-]+\]?\s*;?\s*(?:--[^\n]*)?$"
)
CREATE_DB_INLINE_RE = re.compile(
    r"(?im)^\s*CREATE\s+DATABASE\s+\[?[\w.\-]+\]?\s*;\s*"
)
DBO_PREFIX_RE = re.compile(r"(?i)(?<![\w\]])\[?dbo\]?\.")
GO_SPLIT_RE = re.compile(r"(?im)^\s*GO\s*(?:--[^\n]*)?$")


def is_cloud_mode() -> bool:
    """Return True when SQL_SERVER_HOST is configured (Azure SQL / remote SQL Server)."""
    return bool(os.environ.get("SQL_SERVER_HOST", "").strip())


def is_cloud_configured() -> bool:
    """Return True when all 4 required Azure SQL env vars are non-empty."""
    required = (
        "SQL_SERVER_HOST",
        "SQL_SERVER_DATABASE",
        "SQL_SERVER_USER",
        "SQL_SERVER_PASSWORD",
    )
    return all(bool(os.environ.get(k, "").strip()) for k in required)


def is_vercel_env() -> bool:
    """Return True when running inside Vercel Functions."""
    return bool(os.environ.get("VERCEL"))


def resolve_database_name(default_db_name: str) -> str:
    """In cloud mode all datasets share SQL_SERVER_DATABASE; locally each uses its own DB."""
    if is_cloud_mode():
        cloud_db = os.environ.get("SQL_SERVER_DATABASE", "").strip()
        if cloud_db:
            return cloud_db
    return default_db_name


def get_dataset_schema(dataset: Any) -> str:
    """Return the SQL Server schema name assigned to a dataset (defaults to 'dbo')."""
    return getattr(dataset, "SCHEMA_NAME", "dbo") or "dbo"


def schema_user_name(schema_name: str) -> str:
    """Return the isolated SQL principal name owning a non-dbo dataset schema."""
    return f"ds_u_{schema_name}"


def ensure_schema_principal(conn: Any, schema_name: str) -> str:
    """Idempotently ensure a non-dbo dataset schema and its isolated owner user exist."""
    user_name = schema_user_name(schema_name)
    if schema_name.lower() == "dbo":
        return "dbo"

    cur = conn.cursor()
    try:
        statements = (
            f"IF DATABASE_PRINCIPAL_ID('{user_name}') IS NULL CREATE USER [{user_name}] WITHOUT LOGIN",
            f"IF SCHEMA_ID('{schema_name}') IS NULL EXEC('CREATE SCHEMA [{schema_name}] AUTHORIZATION [{user_name}]')",
            f"ALTER AUTHORIZATION ON SCHEMA::[{schema_name}] TO [{user_name}]",
            f"ALTER USER [{user_name}] WITH DEFAULT_SCHEMA = [{schema_name}]",
            f"GRANT CREATE TABLE TO [{user_name}]",
            f"DENY SELECT, INSERT, UPDATE, DELETE, ALTER, REFERENCES ON SCHEMA::[dbo] TO [{user_name}]",
        )
        for stmt in statements:
            cur.execute(stmt)
            while cur.nextset():
                pass
    finally:
        cur.close()
    return user_name


def impersonate_schema_if_needed(conn: Any, schema_name: str) -> bool:
    """Switch execution context to the dataset schema owner when schema_name != 'dbo'."""
    if schema_name.lower() == "dbo":
        return False
    user_name = schema_user_name(schema_name)
    cur = conn.cursor()
    try:
        cur.execute(f"EXECUTE AS USER = '{user_name}'")
        while cur.nextset():
            pass
    finally:
        cur.close()
    return True


def revert_impersonation(conn: Any, impersonated: bool) -> None:
    """Revert EXECUTE AS USER context when active."""
    if not impersonated:
        return
    try:
        cur = conn.cursor()
        try:
            cur.execute("REVERT")
            while cur.nextset():
                pass
        finally:
            cur.close()
    except Exception:
        pass


def get_odbc_driver() -> str:
    """Return the preferred installed SQL Server ODBC driver name for local Windows mode."""
    if pyodbc is None:
        raise RuntimeError("Thư viện pyodbc chưa được cài đặt.")
    installed = set(pyodbc.drivers())
    for driver in PREFERRED_DRIVERS:
        if driver in installed:
            return driver
    sql_drivers = [d for d in installed if "SQL Server" in d]
    if sql_drivers:
        return sql_drivers[0]
    raise RuntimeError(
        "Không tìm thấy ODBC Driver cho SQL Server (cần ODBC Driver 18 hoặc 17)."
    )


def get_connection(database: str = "master", autocommit: bool = True) -> Any:
    """Open a connection to Azure SQL (pymssql) in cloud mode or local SQL Server (pyodbc)."""
    if is_cloud_mode():
        if pymssql is None:
            raise RuntimeError("Thư viện pymssql chưa được cài đặt.")
        if not is_cloud_configured():
            raise RuntimeError(
                "Thiếu cấu hình Azure SQL (cần đủ SQL_SERVER_HOST, SQL_SERVER_DATABASE, "
                "SQL_SERVER_USER, SQL_SERVER_PASSWORD)."
            )
        host = os.environ["SQL_SERVER_HOST"].strip()
        port = str(os.environ.get("SQL_SERVER_PORT", "1433")).strip() or "1433"
        user = os.environ["SQL_SERVER_USER"].strip()
        password = os.environ["SQL_SERVER_PASSWORD"]
        target_db = resolve_database_name(database)
        encryption = os.environ.get("SQL_SERVER_ENCRYPT", "require").strip() or "require"
        return pymssql.connect(
            server=host,
            port=port,
            user=user,
            password=password,
            database=target_db,
            timeout=20,
            login_timeout=20,
            autocommit=autocommit,
            tds_version="7.4",
            encryption=encryption,
        )

    if pyodbc is None:
        raise RuntimeError(
            "Không tìm thấy driver SQL Server cục bộ (pyodbc) và chưa cấu hình SQL_SERVER_HOST."
        )
    driver = get_odbc_driver()
    conn_str = (
        f"Driver={{{driver}}};"
        "Server=localhost;"
        f"Database={database};"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )
    conn = pyodbc.connect(conn_str, autocommit=autocommit, timeout=15)
    conn.timeout = 15
    return conn


def split_sql_batches(sql: str) -> list[str]:
    """Split T-SQL script into batches on standalone GO lines."""
    normalized = sql.replace("\r\n", "\n").replace("\r", "\n")
    raw_batches = GO_SPLIT_RE.split(normalized)
    return [b.strip() for b in raw_batches if b and b.strip()]


def _strip_comments_for_inspection(sql: str) -> str:
    """Remove block and line comments so safety checks do not trigger on comments."""
    without_block = re.sub(r"/\*.*?\*/", " ", sql, flags=re.DOTALL)
    without_line = re.sub(r"--[^\n]*", " ", without_block)
    return without_line


def sanitize_student_sql(
    sql: str,
    allow_create_db: bool = False,
    strip_dbo_prefix: bool = False,
) -> tuple[str, list[str]]:
    """Validate SQL against dangerous server commands and strip USE/sandbox statements."""
    if not sql or not sql.strip():
        return "", []

    normalized = sql.replace("\r\n", "\n").replace("\r", "\n")
    inspectable = _strip_comments_for_inspection(normalized)
    for pattern, label in DANGEROUS_PATTERNS:
        if allow_create_db and label == "CREATE DATABASE":
            continue
        if pattern.search(inspectable):
            raise ValueError(
                f"Lệnh '{label}' không được phép chạy trong môi trường luyện tập."
            )

    warnings: list[str] = []
    if allow_create_db:
        create_db_stripped = False
        if CREATE_DB_LINE_RE.search(normalized):
            normalized = CREATE_DB_LINE_RE.sub("", normalized)
            create_db_stripped = True
        if CREATE_DB_INLINE_RE.search(normalized):
            normalized = CREATE_DB_INLINE_RE.sub("", normalized)
            create_db_stripped = True
        if create_db_stripped:
            warnings.append(
                "Đã tự động bỏ qua câu lệnh CREATE DATABASE ... (hệ thống tự tạo không gian riêng để chấm các bảng của bạn)."
            )

    if (allow_create_db or strip_dbo_prefix) and DBO_PREFIX_RE.search(normalized):
        normalized = DBO_PREFIX_RE.sub("", normalized)
        warnings.append(
            "Đã tự động bỏ tiền tố schema dbo. để các bảng được tạo an toàn trong vùng cách ly."
        )

    if USE_STATEMENT_RE.search(normalized):
        normalized = USE_STATEMENT_RE.sub("", normalized)
        warnings.append(
            "Đã tự động bỏ qua câu lệnh USE ... để đảm bảo bài làm chỉ chạy trên CSDL luyện tập."
        )

    inline_use_re = re.compile(r"(?im)^\s*USE\s+\[?[\w.\-]+\]?\s*;\s*")
    if inline_use_re.search(normalized):
        normalized = inline_use_re.sub("", normalized)
        msg = (
            "Đã tự động bỏ qua câu lệnh USE ... để đảm bảo bài làm chỉ chạy trên CSDL luyện tập."
        )
        if msg not in warnings:
            warnings.append(msg)

    return normalized.strip(), warnings


def execute_batches(conn: Any, sql: str) -> None:
    """Execute a multi-batch T-SQL string on an open connection."""
    cursor = conn.cursor()
    try:
        for batch in split_sql_batches(sql):
            cursor.execute(batch)
            while cursor.nextset():
                pass
    finally:
        cursor.close()


def ensure_database_exists(
    db_name: str,
    ddl_sql: str,
    seed_sql: str,
    expected_tables: list[str] | None = None,
    schema_name: str = "dbo",
) -> None:
    """Ensure target schema tables exist and are seeded (supports local multi-DB and cloud 1-DB)."""
    schema_lower = schema_name.lower()
    if is_cloud_mode():
        db_conn = get_connection(db_name, autocommit=True)
        try:
            cur = db_conn.cursor()
            cur.execute(
                f"SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_TYPE = 'BASE TABLE' AND LOWER(TABLE_SCHEMA) = '{schema_lower}'"
            )
            existing_tables = {row[0].upper() for row in cur.fetchall()}
            cur.close()

            expected_upper = {t.upper() for t in (expected_tables or [])}
            needs_build = (
                (not existing_tables)
                if not expected_upper
                else (not expected_upper.issubset(existing_tables))
            )
            if needs_build:
                if schema_lower != "dbo":
                    ensure_schema_principal(db_conn, schema_name)
                _drop_scoped_tables(db_conn, expected_tables or [], schema_name=schema_name)
                imp = impersonate_schema_if_needed(db_conn, schema_name)
                try:
                    execute_batches(db_conn, ddl_sql)
                    execute_batches(db_conn, seed_sql)
                finally:
                    revert_impersonation(db_conn, imp)
        finally:
            db_conn.close()
        return

    if not db_name.startswith("UIT_PRACTICE_"):
        raise ValueError(f"Refusing to initialize non-isolated database: {db_name}")

    master_conn = get_connection("master", autocommit=True)
    try:
        cur = master_conn.cursor()
        cur.execute("SELECT DB_ID(?)", db_name)
        db_id = cur.fetchone()[0]
        if db_id is None:
            cur.execute(f"CREATE DATABASE [{db_name}]")
        cur.close()
    finally:
        master_conn.close()

    db_conn = get_connection(db_name, autocommit=True)
    try:
        cur = db_conn.cursor()
        cur.execute(
            f"SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_TYPE = 'BASE TABLE' AND LOWER(TABLE_SCHEMA) = '{schema_lower}'"
        )
        existing_tables = {row[0].upper() for row in cur.fetchall()}
        cur.close()

        needs_build = not existing_tables
        if expected_tables:
            expected_upper = {t.upper() for t in expected_tables}
            if not expected_upper.issubset(existing_tables):
                needs_build = True

        if needs_build:
            if schema_lower == "dbo":
                _drop_all_user_objects(db_conn)
            else:
                ensure_schema_principal(db_conn, schema_name)
                _drop_scoped_tables(db_conn, expected_tables or [], schema_name=schema_name)
            imp = impersonate_schema_if_needed(db_conn, schema_name)
            try:
                execute_batches(db_conn, ddl_sql)
                execute_batches(db_conn, seed_sql)
            finally:
                revert_impersonation(db_conn, imp)
    finally:
        db_conn.close()


def _drop_scoped_tables(
    conn: Any,
    target_tables: list[str],
    schema_name: str = "dbo",
) -> None:
    """Drop only tables (and their FKs/triggers/checks) belonging to a specific dataset/schema."""
    if not target_tables:
        return
    schema_lower = schema_name.lower()
    allowed = {t.upper() for t in target_tables}
    drop_custom_triggers_and_checks(conn, target_tables, schema_name=schema_name)
    cur = conn.cursor()
    try:
        cur.execute(
            f"""
            SELECT OBJECT_SCHEMA_NAME(fk.parent_object_id) AS schema_name,
                   OBJECT_NAME(fk.parent_object_id) AS parent_table,
                   OBJECT_NAME(fk.referenced_object_id) AS ref_table,
                   fk.name
            FROM sys.foreign_keys fk
            WHERE LOWER(OBJECT_SCHEMA_NAME(fk.parent_object_id)) = '{schema_lower}'
            """
        )
        for row_schema, parent_table, ref_table, fk_name in cur.fetchall():
            if (parent_table or "").upper() in allowed or (ref_table or "").upper() in allowed:
                schema = row_schema or schema_name
                cur.execute(
                    f"ALTER TABLE [{schema}].[{parent_table}] DROP CONSTRAINT [{fk_name}]"
                )

        cur.execute(
            f"SELECT TABLE_SCHEMA, TABLE_NAME FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_TYPE = 'BASE TABLE' AND LOWER(TABLE_SCHEMA) = '{schema_lower}'"
        )
        existing = {(r[1] or "").upper(): (r[0] or schema_name, r[1]) for r in cur.fetchall()}
        for tbl in target_tables:
            found = existing.get(tbl.upper())
            if found:
                schema, actual_name = found
                cur.execute(f"DROP TABLE [{schema}].[{actual_name}]")
    finally:
        cur.close()


def _drop_all_user_objects(conn: Any) -> None:
    """Drop all custom triggers, check constraints, and tables in an isolated local DB."""
    drop_custom_triggers_and_checks(conn)
    cur = conn.cursor()
    try:
        cur.execute(
            """
            SELECT OBJECT_SCHEMA_NAME(parent_object_id) AS schema_name,
                   OBJECT_NAME(parent_object_id) AS table_name,
                   name
            FROM sys.foreign_keys
            """
        )
        for schema_name, table_name, fk_name in cur.fetchall():
            cur.execute(
                f"ALTER TABLE [{schema_name}].[{table_name}] DROP CONSTRAINT [{fk_name}]"
            )
        cur.execute(
            "SELECT TABLE_SCHEMA, TABLE_NAME FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_TYPE = 'BASE TABLE'"
        )
        for schema_name, table_name in cur.fetchall():
            cur.execute(f"DROP TABLE [{schema_name}].[{table_name}]")
    finally:
        cur.close()


def drop_custom_triggers_and_checks(
    conn: Any,
    table_names: list[str] | None = None,
    schema_name: str = "dbo",
) -> None:
    """Remove user triggers and CHECK constraints (scoped to schema_name and table_names when given)."""
    schema_lower = schema_name.lower()
    allowed = {t.upper() for t in table_names} if table_names is not None else None
    cur = conn.cursor()
    try:
        cur.execute(
            """
            SELECT t.name,
                   t.parent_class,
                   OBJECT_SCHEMA_NAME(t.parent_id) AS schema_name,
                   OBJECT_NAME(t.parent_id) AS table_name
            FROM sys.triggers t
            WHERE t.is_ms_shipped = 0
            """
        )
        for trg_name, parent_class, row_schema, table_name in cur.fetchall():
            if parent_class == 0:
                if allowed is None and not is_cloud_mode():
                    cur.execute(f"DROP TRIGGER [{trg_name}] ON DATABASE")
            else:
                effective_schema = row_schema or "dbo"
                if effective_schema.lower() == schema_lower and (
                    allowed is None or (table_name or "").upper() in allowed
                ):
                    cur.execute(f"DROP TRIGGER [{effective_schema}].[{trg_name}]")

        cur.execute(
            """
            SELECT OBJECT_SCHEMA_NAME(parent_object_id) AS schema_name,
                   OBJECT_NAME(parent_object_id) AS table_name,
                   name
            FROM sys.check_constraints
            WHERE is_ms_shipped = 0
            """
        )
        for row_schema, table_name, chk_name in cur.fetchall():
            effective_schema = row_schema or "dbo"
            if effective_schema.lower() == schema_lower and (
                allowed is None or (table_name or "").upper() in allowed
            ):
                cur.execute(
                    f"ALTER TABLE [{effective_schema}].[{table_name}] DROP CONSTRAINT [{chk_name}]"
                )
    finally:
        cur.close()


def reset_database_data(
    db_name: str,
    tables_delete_order: list[str],
    seed_sql: str,
    schema_name: str = "dbo",
) -> None:
    """Drop custom checks/triggers for the dataset, wipe its rows, and re-seed."""
    if not is_cloud_mode() and not db_name.startswith("UIT_PRACTICE_"):
        raise ValueError(f"Refusing to reset non-isolated database: {db_name}")

    conn = get_connection(db_name, autocommit=True)
    try:
        drop_custom_triggers_and_checks(conn, tables_delete_order, schema_name=schema_name)
        cur = conn.cursor()
        try:
            for table_name in tables_delete_order:
                cur.execute(f"DELETE FROM [{schema_name}].[{table_name}]")
        finally:
            cur.close()
        if schema_name.lower() != "dbo":
            ensure_schema_principal(conn, schema_name)
            imp = impersonate_schema_if_needed(conn, schema_name)
            try:
                execute_batches(conn, seed_sql)
            finally:
                revert_impersonation(conn, imp)
        else:
            execute_batches(conn, seed_sql)
    finally:
        conn.close()


def serialize_value(val: Any) -> Any:
    """Normalize SQL Server return values to JSON-safe Python primitives."""
    if val is None:
        return None
    if isinstance(val, bool):
        return val
    if isinstance(val, int):
        return val
    if isinstance(val, decimal.Decimal):
        if val == val.to_integral_value():
            return int(val)
        return float(val.normalize())
    if isinstance(val, float):
        if val.is_integer():
            return int(val)
        return round(val, 4)
    if isinstance(val, datetime.datetime):
        if val.hour == 0 and val.minute == 0 and val.second == 0 and val.microsecond == 0:
            return val.strftime("%Y-%m-%d")
        return val.strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(val, datetime.date):
        return val.strftime("%Y-%m-%d")
    if isinstance(val, str):
        return val.rstrip()
    if isinstance(val, (bytes, bytearray)):
        return val.hex()
    return str(val)
