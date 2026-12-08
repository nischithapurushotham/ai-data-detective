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

def list_relationships():
    connection = connect()
    try:
        return connection.execute(
            """
            SELECT m.name, f."from", f."table", f."to"
            FROM sqlite_master AS m
            JOIN pragma_foreign_key_list(m.name) AS f
            WHERE m.type = 'table'
            ORDER BY m.name
            """
        ).fetchall()
    finally:
        connection.close()
if __name__ == "__main__":
    for table in list_tables():
        print(table)

    print("\nRelationships:")
    for table, column, target, target_column in list_relationships():
        print(f"{table}.{column} -> {target}.{target_column}")
        