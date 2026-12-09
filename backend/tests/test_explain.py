from app.explain import summarize


def test_single_value():
    assert summarize(["n"], [(59,)]) == "The result is 59."


def test_ranking_names_top_and_bottom():
    text = summarize(["Genre", "Revenue"], [("Rock", 826.65), ("Latin", 382.14)])
    assert "826.65 (Rock)" in text
    assert "382.14 (Latin)" in text


def test_missing_values_are_not_zero():
    text = summarize(["Name", "Total"], [("A", 5), ("B", None)])
    assert "1 row(s) have no data" in text
    assert "0" not in text


def test_empty_result():
    assert "no matching records" in summarize(["x"], [])