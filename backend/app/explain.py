def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _show(value):
    if value is None:
        return "no data"
    if isinstance(value, float):
        return f"{value:,.2f}"
    if isinstance(value, int):
        return f"{value:,}"
    return str(value)


def summarize(columns, rows, truncated=False):
    if not rows:
        return "The query returned no matching records."

    if len(rows) == 1:
        if len(columns) == 1:
            return f"The result is {_show(rows[0][0])}."
        parts = [f"{c}: {_show(v)}" for c, v in zip(columns, rows[0])]
        return "The result is " + ", ".join(parts) + "."

    sentence = f"The query returned {len(rows)} rows"
    if truncated:
        sentence += " (the first rows only; more exist)"
    sentence += "."

    if len(columns) >= 2:
        measure = len(columns) - 1
        known = [r for r in rows if _is_number(r[measure])]
        missing = len(rows) - len(known)
        if known:
            top = max(known, key=lambda r: r[measure])
            low = min(known, key=lambda r: r[measure])
            sentence += (
                f" The highest {columns[measure]} is {_show(top[measure])} "
                f"({_show(top[0])})"
            )
            if low is not top:
                sentence += (
                    f", and the lowest is {_show(low[measure])} ({_show(low[0])})"
                )
            sentence += "."
        if missing:
            sentence += f" {missing} row(s) have no data for {columns[measure]}."
    return sentence