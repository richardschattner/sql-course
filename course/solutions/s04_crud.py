from ..exercise import Ex, baseline_rows, baseline_scalar, scalar


def _count(conn, sql):
    return scalar(conn, sql)


def v_4_1(conn, sql):
    n = _count(conn, "SELECT COUNT(*) FROM categories WHERE name = 'Garden'")
    if n != 1:
        return f"Expected exactly one category named 'Garden' but found {n}."
    if _count(conn, "SELECT COUNT(*) FROM categories") != 7:
        return "Only the one new category should have been added."


def v_4_2(conn, sql):
    names = {r[0] for r in conn.execute("SELECT name FROM tags")}
    for t in ("handmade", "vegan"):
        if t not in names:
            return f"The tag '{t}' is missing from tags."
    if len(names) != 10:
        return f"tags should have 10 rows after adding two, but has {len(names)}."


def v_4_3(conn, sql):
    rows = conn.execute("SELECT category_id, price, stock, discontinued, description FROM products WHERE name = 'Desk Organiser'").fetchall()
    if len(rows) != 1:
        return f"Expected exactly one product named 'Desk Organiser' but found {len(rows)}."
    if rows[0][:2] != (3, 12.5) or rows[0][2] != 40:
        return f"Category, price or stock is wrong: got category_id={rows[0][0]}, price={rows[0][1]}, stock={rows[0][2]}."
    if rows[0][3] != 0 or rows[0][4] is not None:
        return "discontinued should be 0 and description NULL (leave those columns out)."
    if _count(conn, "SELECT COUNT(*) FROM products") != 61:
        return "Exactly one product should have been added."


def v_4_6(conn, sql):
    if scalar(conn, "SELECT price FROM products WHERE id = 2") != 99.0:
        return "Product 2 does not have price 99.0 yet."
    changed = _count(conn, "SELECT COUNT(*) FROM products WHERE price = 99.0")
    base = baseline_scalar("SELECT COUNT(*) FROM products WHERE price = 99.0")
    if changed != base + 1:
        return "Other products were changed too. Did you forget the WHERE?"
    want = baseline_rows("SELECT id, price FROM products WHERE id <> 2 ORDER BY id")
    got = conn.execute("SELECT id, price FROM products WHERE id <> 2 ORDER BY id").fetchall()
    if got != want:
        return "Products other than id 2 changed. Restrict the UPDATE with WHERE id = 2."


def v_4_7(conn, sql):
    want = baseline_rows("SELECT id, ROUND(CASE WHEN category_id = 4 THEN price * 1.1 ELSE price END, 4) FROM products ORDER BY id")
    got = conn.execute("SELECT id, ROUND(price, 4) FROM products ORDER BY id").fetchall()
    if got == want:
        return None
    base = dict(baseline_rows("SELECT id, ROUND(price, 4) FROM products"))
    cats = dict(baseline_rows("SELECT id, category_id FROM products"))
    for pid, price in got:
        if cats[pid] != 4 and price != base[pid]:
            return "Products outside category 4 were changed. Add a WHERE on category_id."
        if cats[pid] == 4 and price == base[pid]:
            return "Some Sports products were not changed. Every product with category_id = 4 should cost 10% more."
    return "Sports prices should be the old price multiplied by 1.1."


def v_4_8(conn, sql):
    bad = _count(conn, "SELECT COUNT(*) FROM products WHERE id >= 53 AND (discontinued <> 1 OR stock <> 0)")
    if bad:
        return f"{bad} of products 53-60 are not yet discontinued with stock 0."
    want = baseline_rows("SELECT id, stock, discontinued FROM products WHERE id < 53 ORDER BY id")
    got = conn.execute("SELECT id, stock, discontinued FROM products WHERE id < 53 ORDER BY id").fetchall()
    if got != want:
        return "Products below id 53 were changed too. Restrict the UPDATE with WHERE."


def v_4_9(conn, sql):
    low = _count(conn, "SELECT COUNT(*) FROM reviews WHERE rating <= 2")
    if low:
        return f"{low} review(s) with rating 2 or lower are still there."
    want = baseline_scalar("SELECT COUNT(*) FROM reviews WHERE rating > 2")
    got = _count(conn, "SELECT COUNT(*) FROM reviews")
    if got != want:
        return f"Reviews rated 3 or higher must stay: expected {want} reviews left, found {got}."


def v_4_10(conn, sql):
    n = _count(conn, "SELECT COUNT(*) FROM orders WHERE status = 'cancelled'")
    if n:
        return f"{n} cancelled order(s) still exist."
    want = baseline_scalar("SELECT COUNT(*) FROM orders WHERE status <> 'cancelled'")
    got = _count(conn, "SELECT COUNT(*) FROM orders")
    if got != want:
        return f"Only cancelled orders should go: expected {want} orders left, found {got}."
    want_items = baseline_scalar("SELECT COUNT(*) FROM order_items WHERE order_id IN (SELECT id FROM orders WHERE status <> 'cancelled')")
    if _count(conn, "SELECT COUNT(*) FROM order_items") != want_items:
        return "order_items is not as expected: items of the remaining orders must stay."


def v_4_11(conn, sql):
    base_stock = baseline_scalar("SELECT stock FROM products WHERE id = 7")
    got = scalar(conn, "SELECT stock FROM products WHERE id = 7")
    if got != base_stock + 10:
        return f"Product 7 should have stock {base_stock + 10} (old {base_stock} + 10), but has {got}."
    want = baseline_rows("SELECT id, stock FROM products WHERE id <> 7 ORDER BY id")
    if conn.execute("SELECT id, stock FROM products WHERE id <> 7 ORDER BY id").fetchall() != want:
        return "Other products' stock changed. Use WHERE id = 7."
    if _count(conn, "SELECT COUNT(*) FROM tags WHERE name = 'sale'"):
        return "The tag 'sale' still exists."
    if _count(conn, "SELECT COUNT(*) FROM tags") != baseline_scalar("SELECT COUNT(*) FROM tags") - 1:
        return "Exactly one tag (sale) should have been deleted."


EXERCISES = [
    Ex("4.1", "INSERT INTO categories (name) VALUES ('Garden');", kind="state", verify=v_4_1, hint="INSERT INTO categories (name) VALUES ('...');"),
    Ex("4.2", "INSERT INTO tags (name) VALUES ('handmade'), ('vegan');", kind="state", verify=v_4_2, hint="One INSERT, with two value lists separated by a comma."),
    Ex("4.3", "INSERT INTO products (name, category_id, price, stock) VALUES ('Desk Organiser', 3, 12.5, 40);", kind="state", verify=v_4_3, hint="INSERT INTO products (name, category_id, price, stock) VALUES (...);"),
    Ex("4.4", "SELECT name, city, country FROM customers"),
    Ex("4.5", "SELECT name, price * 1.2 AS price_with_vat FROM products", columns=True),
    Ex("4.6", "UPDATE products SET price = 99.0 WHERE id = 2;", kind="state", verify=v_4_6, hint="UPDATE products SET price = ... WHERE id = 2;"),
    Ex("4.7", "UPDATE products SET price = price * 1.1 WHERE category_id = 4;", kind="state", verify=v_4_7, hint="SET price = price * 1.1 and restrict it with WHERE category_id = 4."),
    Ex("4.8", "UPDATE products SET discontinued = 1, stock = 0 WHERE id >= 53;", kind="state", verify=v_4_8, hint="SET discontinued = 1, stock = 0 WHERE id >= 53"),
    Ex("4.9", "DELETE FROM reviews WHERE rating <= 2;", kind="state", verify=v_4_9, hint="DELETE FROM reviews WHERE rating <= 2;"),
    Ex("4.10", "DELETE FROM orders WHERE status = 'cancelled';", kind="state", verify=v_4_10, hint="DELETE FROM orders WHERE status = 'cancelled'; the items are removed by cascade."),
    Ex("4.11", "UPDATE products SET stock = stock + 10 WHERE id = 7;\nDELETE FROM tags WHERE name = 'sale';", kind="state", verify=v_4_11, hint="UPDATE products SET stock = stock + 10 WHERE id = 7; then a DELETE on tags."),
]
