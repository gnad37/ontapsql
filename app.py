"""FastAPI server for UIT SQL Judge (local SQL Server + Vercel/Azure SQL)."""

from __future__ import annotations

import threading
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from datasets import DATASETS
from db import (
    ensure_database_exists,
    get_connection,
    get_dataset_schema,
    is_cloud_configured,
    is_cloud_mode,
    is_vercel_env,
    reset_database_data,
    resolve_database_name,
    serialize_value,
)
from exams import ALL_EXAMS
from grader import grade_question, run_preview_query

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

_INIT_LOCK = threading.Lock()
_INITIALIZED = False


def init_all_practice_databases() -> None:
    """Ensure all practice tables exist and are seeded."""
    for ds in DATASETS.values():
        ensure_database_exists(
            ds.DB_NAME,
            ds.DDL_SQL,
            ds.SEED_SQL,
            expected_tables=ds.TABLES_DELETE_ORDER,
            schema_name=get_dataset_schema(ds),
        )


def ensure_initialized() -> None:
    """Lazily initialize databases once per process when DB config is ready."""
    global _INITIALIZED
    if _INITIALIZED:
        return
    if (is_vercel_env() or is_cloud_mode()) and not is_cloud_configured():
        return
    with _INIT_LOCK:
        if _INITIALIZED:
            return
        init_all_practice_databases()
        _INITIALIZED = True


@asynccontextmanager
async def lifespan(_app: FastAPI):
    try:
        ensure_initialized()
    except Exception:
        # Never crash ASGI startup if Azure SQL is unconfigured or auto-pausing
        pass
    yield


app = FastAPI(title="UIT SQL Judge", lifespan=lifespan)
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


class RunRequest(BaseModel):
    db_key: str
    sql: str
    question_type: str | None = None


class GradeRequest(BaseModel):
    exam_id: str
    question_id: str
    sql: str


@app.get("/")
def serve_index() -> FileResponse:
    return FileResponse(str(STATIC_DIR / "index.html"))


@app.get("/api/health")
def api_health() -> dict[str, Any]:
    if (is_vercel_env() or is_cloud_mode()) and not is_cloud_configured():
        return {
            "ok": False,
            "needs_setup": True,
            "mode": "azure_sql",
            "error": (
                "Chưa cấu hình Azure SQL trên Vercel "
                "(thiếu SQL_SERVER_HOST / SQL_SERVER_DATABASE / SQL_SERVER_USER / SQL_SERVER_PASSWORD)."
            ),
            "practice_databases": [],
        }

    try:
        ensure_initialized()
        target_db = resolve_database_name("master")
        conn = get_connection(target_db, autocommit=True)
        try:
            cur = conn.cursor()
            cur.execute("SELECT @@VERSION")
            version_line = str(cur.fetchone()[0]).splitlines()[0]
            if is_cloud_mode():
                dbs = [resolve_database_name("UIT_PRACTICE_QLPT")]
                mode = "azure_sql"
            else:
                cur.execute(
                    "SELECT name FROM sys.databases WHERE name LIKE 'UIT_PRACTICE_%' ORDER BY name"
                )
                dbs = [r[0] for r in cur.fetchall()]
                mode = "local_sql_server"
            cur.close()
        finally:
            conn.close()
        return {
            "ok": True,
            "needs_setup": False,
            "mode": mode,
            "sql_server": version_line,
            "practice_databases": dbs,
        }
    except Exception as exc:
        return {
            "ok": False,
            "needs_setup": False,
            "mode": "azure_sql" if is_cloud_mode() else "local_sql_server",
            "error": str(exc),
            "practice_databases": [],
        }


@app.get("/api/exams")
def api_exams() -> dict[str, Any]:
    exams_payload = []
    for exam in ALL_EXAMS:
        questions_payload = []
        for q in exam["questions"]:
            questions_payload.append(
                {
                    "id": q["id"],
                    "label": q["label"],
                    "points": q["points"],
                    "type": q["type"],
                    "prompt": q["prompt"],
                    "hint": q["hint"],
                    "solution": q["solution"],
                    "difficulty": q.get("difficulty"),
                }
            )
        exams_payload.append(
            {
                "id": exam["id"],
                "code": exam["code"],
                "title": exam["title"],
                "subtitle": exam["subtitle"],
                "db_key": exam["db_key"],
                "duration_minutes": exam["duration_minutes"],
                "total_points": sum(q["points"] for q in exam["questions"]),
                "questions": questions_payload,
            }
        )
    return {"exams": exams_payload}


@app.get("/api/schema/{db_key}")
def api_schema(db_key: str) -> dict[str, Any]:
    ds = DATASETS.get(db_key)
    if not ds:
        raise HTTPException(status_code=404, detail=f"Không tìm thấy CSDL '{db_key}'.")

    if (is_vercel_env() or is_cloud_mode()) and not is_cloud_configured():
        return {
            "db_key": db_key,
            "db_name": "Azure SQL (chưa cấu hình)",
            "title": ds.TITLE,
            "schema": ds.SCHEMA_META,
            "tables": [],
            "db_not_configured": True,
        }

    try:
        ensure_initialized()
        schema_name = get_dataset_schema(ds)
        conn = get_connection(ds.DB_NAME, autocommit=True)
        tables_data: list[dict[str, Any]] = []
        try:
            cur = conn.cursor()
            try:
                for meta in ds.SCHEMA_META:
                    tbl = meta["table"]
                    cur.execute(f"SELECT TOP 100 * FROM [{schema_name}].[{tbl}]")
                    cols = [c[0] for c in cur.description]
                    rows = [[serialize_value(v) for v in r] for r in cur.fetchall()]
                    tables_data.append(
                        {
                            "table": tbl,
                            "columns": cols,
                            "rows": rows,
                            "row_count": len(rows),
                        }
                    )
            finally:
                cur.close()
        finally:
            conn.close()
    except Exception as exc:
        return {
            "db_key": db_key,
            "db_name": resolve_database_name(ds.DB_NAME),
            "title": ds.TITLE,
            "schema": ds.SCHEMA_META,
            "tables": [],
            "db_error": str(exc),
        }

    return {
        "db_key": db_key,
        "db_name": resolve_database_name(ds.DB_NAME),
        "title": ds.TITLE,
        "schema": ds.SCHEMA_META,
        "tables": tables_data,
        "db_not_configured": False,
    }


@app.post("/api/reset/{db_key}")
def api_reset(db_key: str) -> dict[str, Any]:
    ds = DATASETS.get(db_key)
    if not ds:
        raise HTTPException(status_code=404, detail=f"Không tìm thấy CSDL '{db_key}'.")

    if (is_vercel_env() or is_cloud_mode()) and not is_cloud_configured():
        return {
            "ok": False,
            "needs_setup": True,
            "message": "Chưa cấu hình Azure SQL trên Vercel.",
        }

    ensure_initialized()
    reset_database_data(
        ds.DB_NAME,
        ds.TABLES_DELETE_ORDER,
        ds.SEED_SQL,
        schema_name=get_dataset_schema(ds),
    )
    return {
        "ok": True,
        "message": f"Đã khôi phục dữ liệu mẫu gốc cho {ds.TITLE}.",
    }


@app.post("/api/run")
def api_run(req: RunRequest) -> dict[str, Any]:
    try:
        ensure_initialized()
    except Exception as exc:
        return {"ok": False, "error": f"Không thể khởi tạo CSDL: {exc}", "warnings": []}
    return run_preview_query(req.db_key, req.sql, req.question_type)


@app.post("/api/grade")
def api_grade(req: GradeRequest) -> dict[str, Any]:
    try:
        ensure_initialized()
    except Exception as exc:
        return {
            "passed": False,
            "score": 0.0,
            "max_score": 0.0,
            "message": f"Không thể kết nối CSDL để chấm bài: {exc}",
            "warnings": [],
            "test_cases": [],
        }
    return grade_question(req.exam_id, req.question_id, req.sql)


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
