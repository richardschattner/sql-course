import re

from ..exercise import Ex, first_problem, plan


def _index_on(conn, table, cols):
    """True if some index on `table` starts with exactly the columns `cols` (in order)."""
    for row in conn.execute(f"PRAGMA index_list({table})"):
        name = row[1]
        got = [r[2] for r in sorted(conn.execute(f"PRAGMA index_info({name})"), key=lambda r: r[0])]
        if got[: len(cols)] == list(cols):
            return True
    return False


def _uses_index(conn, sql):
    lines = plan(conn, sql)
    return any(re.search(r"SEARCH .*USING (COVERING )?INDEX", l) for l in lines), lines


def _index_check(table, cols, query):
    def verify(conn, student_sql):
        if not _index_on(conn, table, cols):
            return (f"No index on {table}({', '.join(cols)}) was found. "
                    "Use CREATE INDEX name ON table (column, ...).")
        ok, lines = _uses_index(conn, query)
        if not ok:
            return f"The index exists, but the query plan is still: {'; '.join(lines)}. Is it on the column that the WHERE uses?"
        if len(cols) > 1:
            detail = " ".join(lines)
            if not all(f"{c}=?" in detail for c in cols):
                return f"The plan should use both columns of the index, but it says: {detail}"
        return None
    return verify


Q_USER = "SELECT * FROM big_events WHERE user_id = 42"

EXERCISES = [
    Ex("11.1", "EXPLAIN QUERY PLAN SELECT * FROM big_events WHERE user_id = 42",
       require=((r"explain\s+query\s+plan", "Start your statement with EXPLAIN QUERY PLAN."),
                (r"big_events", "Ask for the plan of the query on big_events.")),
       hint="Write: EXPLAIN QUERY PLAN SELECT * FROM big_events WHERE user_id = 42"),
    Ex("11.2", "CREATE INDEX idx_events_created ON big_events (created_at)", kind="state",
       verify=_index_check("big_events", ["created_at"], "SELECT * FROM big_events WHERE created_at = '2025-03-15'"),
       hint="The WHERE uses created_at, so index that column."),
    Ex("11.3", "CREATE INDEX idx_items_product ON order_items (product_id)", kind="state",
       verify=_index_check("order_items", ["product_id"], "SELECT * FROM order_items WHERE product_id = 5"),
       hint="Index order_items(product_id)."),
    Ex("11.4", "CREATE INDEX idx_events_user_type ON big_events (user_id, event_type)", kind="state",
       verify=_index_check("big_events", ["user_id", "event_type"],
                           "SELECT * FROM big_events WHERE user_id = 42 AND event_type = 'purchase'"),
       hint="One index with both columns: (user_id, event_type)."),
    Ex("11.5", "SELECT id, user_id, value FROM big_events ORDER BY value DESC, id ASC LIMIT 5",
       ordered=True, columns=True),
    Ex("11.6", "SELECT COUNT(*) FROM big_events WHERE created_at >= '2025-03-01' AND created_at < '2025-04-01'",
       require=((r"\A(?!.*\b(substr|substring|strftime|date|like|upper|lower)\b)",
                 "Do not use a function (or LIKE) on created_at; compare the bare column with >= and <."),)),
    Ex("11.7", """SELECT c.name, o.id, o.order_date
FROM customers AS c
JOIN orders AS o ON o.customer_id = c.id
WHERE c.id <= 5""",
       require=((r"\bjoin\b", "Use a JOIN to combine customers and orders in one query."),)),
    Ex("11.8", "CREATE INDEX idx_orders_customer ON orders (customer_id)", kind="state",
       verify=_index_check("orders", ["customer_id"], "SELECT * FROM orders WHERE customer_id = 10"),
       hint="Index orders(customer_id)."),
]
