import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.config import settings


import os


def _db_path() -> str:
    url = settings.database_url
    if url.startswith("sqlite:///"):
        path = url.replace("sqlite:///", "", 1)
        if os.environ.get("VERCEL") and not os.path.isabs(path):
            return os.path.join("/tmp", os.path.basename(path))
        return path
    return "/tmp/career_assistant.db" if os.environ.get("VERCEL") else "career_assistant.db"


@contextmanager
def get_conn():
    path = _db_path()
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    with get_conn() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS resumes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                raw_text TEXT NOT NULL,
                parsed_json TEXT NOT NULL,
                analysis_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                job_title TEXT NOT NULL,
                company TEXT NOT NULL,
                location TEXT DEFAULT '',
                job_url TEXT DEFAULT '',
                salary_range TEXT DEFAULT '',
                status TEXT NOT NULL DEFAULT 'Saved',
                match_score INTEGER DEFAULT 0,
                ats_score INTEGER DEFAULT 0,
                notes TEXT DEFAULT '',
                job_description TEXT DEFAULT '',
                cover_letter TEXT DEFAULT '',
                applied_date TEXT DEFAULT '',
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS agent_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                workflow_name TEXT NOT NULL,
                input_summary TEXT NOT NULL,
                trace_json TEXT NOT NULL,
                result_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def save_resume(filename: str, raw_text: str, parsed: Dict[str, Any], analysis: Dict[str, Any]) -> int:
    with get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO resumes (filename, raw_text, parsed_json, analysis_json, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (filename, raw_text, json.dumps(parsed), json.dumps(analysis), now_iso()),
        )
        return int(cur.lastrowid)


def list_resumes() -> List[Dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM resumes ORDER BY id DESC").fetchall()
        return [
            {
                "id": r["id"],
                "filename": r["filename"],
                "raw_text": r["raw_text"],
                "parsed": json.loads(r["parsed_json"]),
                "analysis": json.loads(r["analysis_json"]),
                "created_at": r["created_at"],
            }
            for r in rows
        ]


def get_resume(resume_id: int) -> Optional[Dict[str, Any]]:
    with get_conn() as conn:
        r = conn.execute("SELECT * FROM resumes WHERE id = ?", (resume_id,)).fetchone()
        if not r:
            return None
        return {
            "id": r["id"],
            "filename": r["filename"],
            "raw_text": r["raw_text"],
            "parsed": json.loads(r["parsed_json"]),
            "analysis": json.loads(r["analysis_json"]),
            "created_at": r["created_at"],
        }


def delete_resume(resume_id: int) -> bool:
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM resumes WHERE id = ?", (resume_id,))
        return cur.rowcount > 0


def create_application(data: Dict[str, Any]) -> Dict[str, Any]:
    ts = now_iso()
    with get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO applications (
                job_title, company, location, job_url, salary_range, status,
                match_score, ats_score, notes, job_description, cover_letter,
                applied_date, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data["job_title"],
                data["company"],
                data.get("location", ""),
                data.get("job_url", ""),
                data.get("salary_range", ""),
                data.get("status", "Saved"),
                int(data.get("match_score", 0)),
                int(data.get("ats_score", 0)),
                data.get("notes", ""),
                data.get("job_description", ""),
                data.get("cover_letter", ""),
                data.get("applied_date", ""),
                ts,
            ),
        )
        app_id = int(cur.lastrowid)
        row = conn.execute("SELECT * FROM applications WHERE id = ?", (app_id,)).fetchone()
        return dict(row)


def list_applications(status: Optional[str] = None) -> List[Dict[str, Any]]:
    with get_conn() as conn:
        if status and status != "All":
            rows = conn.execute(
                "SELECT * FROM applications WHERE status = ? ORDER BY id DESC", (status,)
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM applications ORDER BY id DESC").fetchall()
        return [dict(r) for r in rows]


def update_application(app_id: int, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    allowed = {
        "job_title",
        "company",
        "location",
        "job_url",
        "salary_range",
        "status",
        "match_score",
        "ats_score",
        "notes",
        "job_description",
        "cover_letter",
        "applied_date",
    }
    fields = {k: v for k, v in updates.items() if k in allowed and v is not None}
    if not fields:
        with get_conn() as conn:
            row = conn.execute("SELECT * FROM applications WHERE id = ?", (app_id,)).fetchone()
            return dict(row) if row else None
    fields["updated_at"] = now_iso()
    set_clause = ", ".join(f"{k} = ?" for k in fields)
    values = list(fields.values()) + [app_id]
    with get_conn() as conn:
        cur = conn.execute(f"UPDATE applications SET {set_clause} WHERE id = ?", values)
        if cur.rowcount == 0:
            return None
        row = conn.execute("SELECT * FROM applications WHERE id = ?", (app_id,)).fetchone()
        return dict(row)


def delete_application(app_id: int) -> bool:
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM applications WHERE id = ?", (app_id,))
        return cur.rowcount > 0


def save_agent_run(
    workflow_name: str, input_summary: str, trace: List[Dict[str, Any]], result: Dict[str, Any]
) -> int:
    with get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO agent_runs (workflow_name, input_summary, trace_json, result_json, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (workflow_name, input_summary, json.dumps(trace), json.dumps(result), now_iso()),
        )
        return int(cur.lastrowid)


def list_agent_runs(limit: int = 15) -> List[Dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM agent_runs ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
        return [
            {
                "id": r["id"],
                "workflow_name": r["workflow_name"],
                "input_summary": r["input_summary"],
                "trace": json.loads(r["trace_json"]),
                "result": json.loads(r["result_json"]),
                "created_at": r["created_at"],
            }
            for r in rows
        ]
