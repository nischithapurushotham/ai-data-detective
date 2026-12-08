import pytest
from app.sql_validator import validate_sql

TABLES = ["Album", "Artist"]


@pytest.mark.parametrize("sql", [
    "SELECT * FROM Album",
    "WITH a AS (SELECT * FROM Artist) SELECT * FROM a",
])
def test_safe_queries(sql):
    assert validate_sql(sql, TABLES)[0]


@pytest.mark.parametrize("sql", [
    "DELETE FROM Album",
    "DROP TABLE Album",
    "SELECT 1; DROP TABLE Album",
    "SELECT * FROM sqlite_master",
    "PRAGMA table_info(Album)",
])
def test_blocked_queries(sql):
    assert not validate_sql(sql, TABLES)[0]