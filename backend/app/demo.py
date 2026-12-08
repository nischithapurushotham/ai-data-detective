import sqlite3

from app.database import connect, list_tables
from app.sql_validator import validate_sql

tables = list_tables()

while True:
    sql = input("\nSQL (or quit): ").strip()
    if sql == "quit":
        break

    allowed, reason = validate_sql(sql, tables)
    if not allowed:
        print("BLOCKED:", reason)
        continue

    connection = connect()
    try:
        print("ALLOWED")
        for row in connection.execute(sql).fetchmany(5):
            print(row)
    except sqlite3.Error as error:
        print("Database error:", error)
    finally:
        connection.close()