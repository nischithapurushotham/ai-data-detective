from app.query_runner import run_query


def test_row_limit():
    result = run_query("SELECT * FROM Artist", max_rows=5)
    assert len(result["rows"]) == 5
    assert result["truncated"]


def test_blocks_delete():
    assert not run_query("DELETE FROM Customer")["ok"]


def test_timeout():
    sql = """WITH RECURSIVE n(x) AS (SELECT 1 UNION ALL SELECT x + 1 FROM n)
             SELECT count(*) FROM n"""
    result = run_query(sql, timeout=0.2)
    assert result == {"ok": False, "error": "interrupted"}