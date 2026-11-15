import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

from core.config import settings


def _now() -> str:
    return datetime.now().astimezone().isoformat()


class CareStore:
    def __init__(self, database_path: Optional[str] = None):
        raw_path = database_path or settings.CARE_DATABASE_PATH
        path = Path(raw_path)
        if not path.is_absolute():
            path = Path(__file__).resolve().parents[1] / path
        self.database_path = path.resolve()

    @contextmanager
    def connect(self):
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(str(self.database_path), timeout=10)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def initialize(self) -> None:
        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS care_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    care_recipient TEXT NOT NULL,
                    raw_text TEXT NOT NULL,
                    occurred_at TEXT NOT NULL,
                    events_json TEXT NOT NULL,
                    observations_json TEXT NOT NULL,
                    handoff_note TEXT NOT NULL,
                    safety_flags_json TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    confirmed INTEGER NOT NULL DEFAULT 1,
                    confirmed_by TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS care_tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    record_id INTEGER NOT NULL,
                    user_id INTEGER NOT NULL,
                    title TEXT NOT NULL,
                    due_at TEXT,
                    assignee TEXT,
                    priority TEXT NOT NULL DEFAULT '中',
                    status TEXT NOT NULL DEFAULT '待办',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    FOREIGN KEY(record_id) REFERENCES care_records(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS knowledge_sources (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    title TEXT NOT NULL,
                    content TEXT NOT NULL,
                    source_ref TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE INDEX IF NOT EXISTS idx_care_records_user_time
                    ON care_records(user_id, occurred_at);
                CREATE INDEX IF NOT EXISTS idx_care_tasks_user_status
                    ON care_tasks(user_id, status, due_at);
                CREATE INDEX IF NOT EXISTS idx_sources_user
                    ON knowledge_sources(user_id);
                """
            )

    @staticmethod
    def _record_from_row(row: sqlite3.Row, tasks: List[Dict[str, Any]]) -> Dict[str, Any]:
        return {
            "id": row["id"],
            "user_id": row["user_id"],
            "care_recipient": row["care_recipient"],
            "raw_text": row["raw_text"],
            "occurred_at": row["occurred_at"],
            "events": json.loads(row["events_json"]),
            "observations": json.loads(row["observations_json"]),
            "tasks": [
                {
                    "title": task["title"],
                    "due_at": task["due_at"],
                    "assignee": task["assignee"],
                    "priority": task["priority"],
                }
                for task in tasks
            ],
            "handoff_note": row["handoff_note"],
            "safety_flags": json.loads(row["safety_flags_json"]),
            "confidence": row["confidence"],
            "requires_confirmation": False,
            "confirmed": bool(row["confirmed"]),
            "confirmed_by": row["confirmed_by"],
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        }

    @staticmethod
    def _task_from_row(row: sqlite3.Row) -> Dict[str, Any]:
        return dict(row)

    def create_record(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        now = _now()
        with self.connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO care_records (
                    user_id, care_recipient, raw_text, occurred_at, events_json,
                    observations_json, handoff_note, safety_flags_json, confidence,
                    confirmed, confirmed_by, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?, ?, ?)
                """,
                (
                    payload["user_id"], payload["care_recipient"], payload["raw_text"],
                    payload["occurred_at"], json.dumps(payload["events"], ensure_ascii=False),
                    json.dumps(payload["observations"], ensure_ascii=False),
                    payload.get("handoff_note", ""),
                    json.dumps(payload.get("safety_flags", []), ensure_ascii=False),
                    payload.get("confidence", 0.0), payload["confirmed_by"], now, now,
                ),
            )
            record_id = cursor.lastrowid
            for task in payload.get("tasks", []):
                conn.execute(
                    """
                    INSERT INTO care_tasks (
                        record_id, user_id, title, due_at, assignee, priority,
                        status, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, '待办', ?, ?)
                    """,
                    (
                        record_id, payload["user_id"], task["title"], task.get("due_at"),
                        task.get("assignee"), task.get("priority", "中"), now, now,
                    ),
                )
        return self.get_record(record_id)

    def get_record(self, record_id: int) -> Dict[str, Any]:
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM care_records WHERE id = ?", (record_id,)).fetchone()
            if not row:
                raise KeyError(record_id)
            task_rows = conn.execute(
                "SELECT * FROM care_tasks WHERE record_id = ? ORDER BY id", (record_id,)
            ).fetchall()
        return self._record_from_row(row, [dict(item) for item in task_rows])

    def list_records(
        self, user_id: int, start_at: Optional[str] = None, end_at: Optional[str] = None, limit: int = 100
    ) -> List[Dict[str, Any]]:
        where = ["user_id = ?"]
        params: List[Any] = [user_id]
        if start_at:
            where.append("occurred_at >= ?")
            params.append(start_at)
        if end_at:
            where.append("occurred_at <= ?")
            params.append(end_at)
        params.append(limit)
        with self.connect() as conn:
            rows = conn.execute(
                f"SELECT * FROM care_records WHERE {' AND '.join(where)} ORDER BY occurred_at DESC LIMIT ?",
                params,
            ).fetchall()
            records = []
            for row in rows:
                task_rows = conn.execute(
                    "SELECT * FROM care_tasks WHERE record_id = ? ORDER BY id", (row["id"],)
                ).fetchall()
                records.append(self._record_from_row(row, [dict(item) for item in task_rows]))
        return records

    def list_tasks(self, user_id: int, status: Optional[str] = None) -> List[Dict[str, Any]]:
        query = "SELECT * FROM care_tasks WHERE user_id = ?"
        params: List[Any] = [user_id]
        if status:
            query += " AND status = ?"
            params.append(status)
        query += " ORDER BY CASE WHEN due_at IS NULL THEN 1 ELSE 0 END, due_at, id DESC"
        with self.connect() as conn:
            return [self._task_from_row(row) for row in conn.execute(query, params).fetchall()]

    def update_task(self, task_id: int, changes: Dict[str, Any]) -> Dict[str, Any]:
        allowed = {"title", "due_at", "assignee", "priority", "status"}
        updates = {key: value for key, value in changes.items() if key in allowed}
        if not updates:
            return self.get_task(task_id)
        updates["updated_at"] = _now()
        columns = ", ".join(f"{key} = ?" for key in updates)
        with self.connect() as conn:
            cursor = conn.execute(
                f"UPDATE care_tasks SET {columns} WHERE id = ?",
                [*updates.values(), task_id],
            )
            if cursor.rowcount == 0:
                raise KeyError(task_id)
        return self.get_task(task_id)

    def get_task(self, task_id: int) -> Dict[str, Any]:
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM care_tasks WHERE id = ?", (task_id,)).fetchone()
            if not row:
                raise KeyError(task_id)
            return self._task_from_row(row)

    def create_source(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        now = _now()
        with self.connect() as conn:
            cursor = conn.execute(
                "INSERT INTO knowledge_sources (user_id, title, content, source_ref, created_at) VALUES (?, ?, ?, ?, ?)",
                (payload["user_id"], payload["title"], payload["content"], payload["source_ref"], now),
            )
            source_id = cursor.lastrowid
        return self.get_source(source_id)

    def get_source(self, source_id: int) -> Dict[str, Any]:
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM knowledge_sources WHERE id = ?", (source_id,)).fetchone()
            if not row:
                raise KeyError(source_id)
            return dict(row)

    def list_sources(self, user_id: int) -> List[Dict[str, Any]]:
        with self.connect() as conn:
            return [
                dict(row)
                for row in conn.execute(
                    "SELECT * FROM knowledge_sources WHERE user_id = ? ORDER BY id DESC", (user_id,)
                ).fetchall()
            ]


care_store = CareStore()
