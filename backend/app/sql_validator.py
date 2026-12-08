import sqlglot
from sqlglot import exp


def validate_sql(sql, allowed_tables):
    try:
        statements = [s for s in sqlglot.parse(sql, read="sqlite") if s]
    except sqlglot.errors.SqlglotError:
        return False, "Invalid SQL"

    if len(statements) != 1:
        return False, "Exactly one statement is allowed"

    query = statements[0]
    if not isinstance(query, exp.Query):
        return False, "Only SELECT queries are allowed"

    if query.find(exp.Insert, exp.Update, exp.Delete, exp.Into):
        return False, "Changing data is not allowed"

    temporary = {c.alias.lower() for c in query.find_all(exp.CTE)}
    if any(n.startswith(("sqlite_", "pragma_")) for n in temporary):
        return False, "Reserved name"

    allowed = {t.lower() for t in allowed_tables} | temporary
    for table in query.find_all(exp.Table):
        if table.db or table.name.lower() not in allowed:
            return False, "Table is not allowed"

    return True, "OK"