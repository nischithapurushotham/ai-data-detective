import sqlite3
import time

from app.database import connect, list_tables
from app.sql_validator import validate_sql

READ_ACTIONS = {
    sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ,
    sqlite3.SQLITE_FUNCTION, sqlite3.SQLITE_RECURSIVE,
}


def authorize(action, arg1, arg2, database, source):
    if action not in READ_ACTIONS:
        return sqlite3.SQLITE_DENY
    if action == sqlite3.SQLITE_READ and arg1.startswith("sqlite_"):
        return sqlite3.SQLITE_DENY
    return sqlite3.SQLITE_OK


def run_query(sql, max_rows=100, timeout=3):
    allowed, reason = validate_sql(sql, list_tables())
    if not allowed:
        return {"ok": False, "error": reason}

    connection = connect()
    try:
        connection.set_authorizer(authorize)
        deadline = time.monotonic() + timeout
        connection.set_progress_handler(lambda: time.monotonic() > deadline, 1000)
        cursor = connection.execute(sql)
        rows = cursor.fetchmany(max_rows + 1)
        return {
            "ok": True,
            "columns": [c[0] for c in cursor.description],
            "rows": rows[:max_rows],
            "truncated": len(rows) > max_rows,
        }
    except sqlite3.Error as error:
        return {"ok": False, "error": str(error)}
    finally:
        connection.close()