import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[2] / "data" / "chinook.db"


def connect():
    return sqlite3.connect(f"{DB_PATH.as_uri()}?mode=ro", uri=True)


def list_tables():
    connection = connect()
    try:
        rows = connection.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name"
        ).fetchall()
        return [row[0] for row in rows]
    finally:
        connection.close()


if __name__ == "__main__":
    for table in list_tables():
        print(table)