import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

APP_DB = Path(__file__).resolve().parents[2] / "data" / "app.db"


def _run(sql, params=(), fetch=True):
    connection = sqlite3.connect(APP_DB)
    connection.row_factory = sqlite3.Row
    try:
        with connection:
            cursor = connection.execute(sql, params)
            return cursor.fetchall() if fetch else cursor.lastrowid
    finally:
        connection.close()


def init_db():
    _run(
        """CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            ok INTEGER NOT NULL,
            result TEXT NOT NULL,
            created_at TEXT NOT NULL
        )""",
        fetch=False,
    )


def save_item(question, result):
    return _run(
        "INSERT INTO history (question, ok, result, created_at) VALUES (?, ?, ?, ?)",
        (
            question,
            int(bool(result.get("ok"))),
            json.dumps(result),
            datetime.now(timezone.utc).isoformat(),
        ),
        fetch=False,
    )


def find_cached(question):
    rows = _run(
        "SELECT result FROM history WHERE lower(question) = lower(?) AND ok = 1 "
        "ORDER BY id DESC LIMIT 1",
        (question,),
    )
    return json.loads(rows[0]["result"]) if rows else None


def list_items(limit=50):
    rows = _run(
        "SELECT id, question, created_at FROM history ORDER BY id DESC LIMIT ?",
        (limit,),
    )
    return [dict(row) for row in rows]


def get_item(item_id):
    rows = _run("SELECT id, question, result FROM history WHERE id = ?", (item_id,))
    if not rows:
        return None
    row = rows[0]
    return {"id": row["id"], "question": row["question"], **json.loads(row["result"])}