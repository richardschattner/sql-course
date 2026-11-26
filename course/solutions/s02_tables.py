from ..exercise import Ex, columns, first_problem, scalar, tables


def _has_table(conn, name: str):
    if name not in tables(conn):
        return f"There is no table called `{name}`. Check the spelling and that your CREATE TABLE ran."
    return None


def _cols(conn, table: str, want: dict[str, str]):
    """Check that `table` has exactly these columns with these (case-insensitive) declared types."""
    missing = _has_table(conn, table)
    if missing:
        return missing
    have = columns(conn, table)
    for name, typ in want.items():
        if name not in have:
            return f"`{table}` has no column `{name}`. It has: {', '.join(have)}."
        if (have[name][2] or "").upper() != typ:
            return f"Column `{table}.{name}` should have type {typ}, but has type {have[name][2] or '(none)'}."
    extra = [c for c in have if c not in want]
    if extra:
        return f"`{table}` has unexpected column(s): {', '.join(extra)}."
    return None


def _v21(conn, sql):
    return _cols(conn, "suppliers", {"id": "INTEGER", "name": "TEXT", "country": "TEXT"})


def _v22(conn, sql):
    bad = _cols(conn, "coupons", {"code": "TEXT", "discount": "REAL", "active": "INTEGER"})
    if bad:
        return bad
    return first_problem(
        None if scalar(conn, "SELECT COUNT(*) FROM coupons") == 1
        else "`coupons` should contain exactly one row. Use INSERT INTO ... VALUES (...).",
        None if conn.execute("SELECT code, discount, active FROM coupons").fetchone() == ("WELCOME10", 0.1, 1)
        else "The row is not ('WELCOME10', 0.10, 1). Check the order of your values.",
    )


def _v23(conn, sql):
    if "scratch" in tables(conn):
        return "The table `scratch` still exists."
    if "customers" not in tables(conn) or "orders" not in tables(conn):
        return "You dropped a real table too. Only `scratch` should go."
    return None


def _v24(conn, sql):
    return _cols(conn, "payments", {"id": "INTEGER", "order_id": "INTEGER", "amount": "REAL",
                                    "paid_on": "TEXT", "method": "TEXT"})


def _v26(conn, sql):
    bad = _cols(conn, "daily_sales", {"day": "TEXT", "total": "REAL"})
    if bad:
        return bad
    return first_problem(
        None if scalar(conn, "SELECT COUNT(*) FROM daily_sales") == 1 else "`daily_sales` should hold exactly one row.",
        None if scalar(conn, "SELECT day FROM daily_sales") == "2025-01-15" else "The day should be '2025-01-15' (as text, in quotes).",
        None if scalar(conn, "SELECT typeof(total) FROM daily_sales") == "real"
        else "`total` is not stored as a decimal. Declare it as REAL, then insert 120.",
        None if scalar(conn, "SELECT total FROM daily_sales") == 120 else "The total should be 120.",
    )


def _v27(conn, sql):
    return first_problem(
        _cols(conn, "authors", {"id": "INTEGER", "name": "TEXT"}),
        _cols(conn, "books", {"id": "INTEGER", "title": "TEXT", "published_year": "INTEGER", "author_id": "INTEGER"}),
    )


_SUPPLIERS = ("CREATE TABLE suppliers (id INTEGER, name TEXT);"
              "INSERT INTO suppliers VALUES (1, 'Acme Ltd'), (2, 'Bolt & Co');")


def _v28(conn, sql):
    have = columns(conn, "suppliers")
    if "email" not in have:
        return "`suppliers` has no `email` column yet."
    if (have["email"][2] or "").upper() != "TEXT":
        return "The `email` column should have type TEXT."
    if scalar(conn, "SELECT COUNT(*) FROM suppliers") != 2:
        return "The two original rows should still be there. Use ALTER TABLE, not DROP TABLE."
    return None


def _v29(conn, sql):
    t = tables(conn)
    if "vendors" not in t:
        return "There is no table `vendors` yet."
    if "suppliers" in t:
        return "The old table `suppliers` still exists. Rename it instead of creating a copy."
    if scalar(conn, "SELECT COUNT(*) FROM vendors") != 2:
        return "`vendors` should still contain the two original rows."
    return None


EXERCISES = [
    Ex("2.1", "CREATE TABLE suppliers (id INTEGER, name TEXT, country TEXT);", kind="state", verify=_v21,
       hint="CREATE TABLE suppliers (id INTEGER, ...);"),
    Ex("2.2", "CREATE TABLE coupons (code TEXT, discount REAL, active INTEGER);"
              "INSERT INTO coupons VALUES ('WELCOME10', 0.10, 1);", kind="state", verify=_v22),
    Ex("2.3", "DROP TABLE scratch;", kind="state", setup="CREATE TABLE scratch (x INTEGER);", verify=_v23),
    Ex("2.4", "CREATE TABLE payments (id INTEGER, order_id INTEGER, amount REAL, paid_on TEXT, method TEXT);",
       kind="state", verify=_v24),
    Ex("2.5", "SELECT id, typeof(description) AS description_type FROM products", columns=True,
       hint="typeof(description) AS description_type"),
    Ex("2.6", "CREATE TABLE daily_sales (day TEXT, total REAL);INSERT INTO daily_sales VALUES ('2025-01-15', 120);",
       kind="state", verify=_v26),
    Ex("2.7", "CREATE TABLE authors (id INTEGER, name TEXT);"
              "CREATE TABLE books (id INTEGER, title TEXT, published_year INTEGER, author_id INTEGER);",
       kind="state", verify=_v27),
    Ex("2.8", "ALTER TABLE suppliers ADD COLUMN email TEXT;", kind="state", setup=_SUPPLIERS, verify=_v28),
    Ex("2.9", "ALTER TABLE suppliers RENAME TO vendors;", kind="state", setup=_SUPPLIERS, verify=_v29),
]
