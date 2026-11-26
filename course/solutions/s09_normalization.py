from ..exercise import Ex, columns, first_problem, scalar, tables

CLEAN = """
UPDATE legacy_sales_flat SET customer_email = 'cara@example.com' WHERE customer_name = 'Cara Lund';
UPDATE legacy_sales_flat SET product_price = 19.99 WHERE product_name = 'Yoga Mat';
UPDATE legacy_sales_flat SET customer_city = 'Austin' WHERE customer_name = 'Dev Patel';
UPDATE legacy_sales_flat SET product_category = 'Books' WHERE product_name = 'SQL Basics';
"""

CATEGORIES = """
CREATE TABLE sale_categories (
    id    INTEGER PRIMARY KEY,
    name  TEXT NOT NULL UNIQUE
);
INSERT INTO sale_categories (name) SELECT DISTINCT product_category FROM legacy_sales_flat;
"""

CUSTOMERS = """
CREATE TABLE sale_customers (
    id     INTEGER PRIMARY KEY,
    name   TEXT NOT NULL,
    email  TEXT NOT NULL UNIQUE,
    city   TEXT NOT NULL
);
INSERT INTO sale_customers (name, email, city)
SELECT DISTINCT customer_name, customer_email, customer_city FROM legacy_sales_flat;
"""

PRODUCTS = """
CREATE TABLE sale_products (
    id           INTEGER PRIMARY KEY,
    name         TEXT NOT NULL,
    category_id  INTEGER NOT NULL REFERENCES sale_categories(id),
    price        REAL NOT NULL
);
INSERT INTO sale_products (name, category_id, price)
SELECT DISTINCT product_name,
       (SELECT id FROM sale_categories WHERE name = product_category),
       product_price
FROM legacy_sales_flat;
"""

SALES = """
CREATE TABLE sales (
    id           INTEGER PRIMARY KEY,
    customer_id  INTEGER NOT NULL REFERENCES sale_customers(id),
    product_id   INTEGER NOT NULL REFERENCES sale_products(id),
    quantity     INTEGER NOT NULL,
    sale_date    TEXT NOT NULL
);
INSERT INTO sales (id, customer_id, product_id, quantity, sale_date)
SELECT sale_id,
       (SELECT id FROM sale_customers WHERE name = customer_name),
       (SELECT id FROM sale_products WHERE name = product_name),
       quantity, sale_date
FROM legacy_sales_flat;
"""

FLAT = "legacy_sales_flat"


def _flat_count(conn):
    return scalar(conn, f"SELECT COUNT(*) FROM {FLAT}")


def v_emails_prices(conn, sql):
    if _flat_count(conn) != 40:
        return "The table should still have all 40 rows: change values with UPDATE, do not delete rows."
    if scalar(conn, "SELECT COUNT(*) FROM (SELECT customer_name FROM legacy_sales_flat GROUP BY customer_name HAVING COUNT(DISTINCT customer_email) > 1)"):
        return "Some customer still has more than one email address."
    if scalar(conn, "SELECT COUNT(*) FROM (SELECT product_name FROM legacy_sales_flat GROUP BY product_name HAVING COUNT(DISTINCT product_price) > 1)"):
        return "Some product still has more than one price."
    if scalar(conn, "SELECT COUNT(*) FROM legacy_sales_flat WHERE customer_name = 'Cara Lund' AND customer_email <> 'cara@example.com'"):
        return "Cara Lund's email should be the one most rows already use (cara@example.com)."
    if scalar(conn, "SELECT COUNT(*) FROM legacy_sales_flat WHERE product_name = 'Yoga Mat' AND product_price <> 19.99"):
        return "Yoga Mat's price should be 19.99, the value used in most rows."


def v_city_category(conn, sql):
    if _flat_count(conn) != 40:
        return "The table should still have all 40 rows: change values with UPDATE, do not delete rows."
    n_city = scalar(conn, "SELECT COUNT(DISTINCT customer_city) FROM legacy_sales_flat")
    n_cat = scalar(conn, "SELECT COUNT(DISTINCT product_category) FROM legacy_sales_flat")
    if n_city != 5:
        return f"There should be 5 distinct cities, but there are {n_city}. Is a typo left?"
    if n_cat != 5:
        return f"There should be 5 distinct categories, but there are {n_cat}. Look at capital letters."
    if not scalar(conn, "SELECT COUNT(*) FROM legacy_sales_flat WHERE customer_city = 'Austin'"):
        return "Dev Patel lives in Austin: fix the typo rather than removing the city."


def v_phones(conn, sql):
    if "contact_phones" not in tables(conn):
        return "Create a table called contact_phones."
    cols = columns(conn, "contact_phones")
    if not {"contact_id", "phone"} <= set(cols):
        return "contact_phones needs the columns contact_id and phone."
    rows = {(r[0], str(r[1]).strip()) for r in conn.execute("SELECT contact_id, phone FROM contact_phones")}
    want = {(1, "555-0101"), (1, "555-0102"), (2, "555-0201")}
    n = scalar(conn, "SELECT COUNT(*) FROM contact_phones")
    if n != 3:
        return f"There are 3 phone numbers in total, but contact_phones has {n} row(s): one number per row."
    if rows != want:
        return "The rows do not match: one row per phone number, with the contact's id and the number (no spaces around it)."


def v_categories(conn, sql):
    if "sale_categories" not in tables(conn):
        return "Create a table called sale_categories."
    cols = columns(conn, "sale_categories")
    if not {"id", "name"} <= set(cols):
        return "sale_categories needs the columns id and name."
    if not cols["id"][5]:
        return "Make id the PRIMARY KEY."
    names = [r[0] for r in conn.execute("SELECT name FROM sale_categories")]
    if len(names) != 5 or len(set(names)) != 5:
        return f"Expected 5 different category names, found {len(names)} row(s) with {len(set(names))} different name(s). Use SELECT DISTINCT."
    want = {r[0] for r in conn.execute("SELECT DISTINCT product_category FROM legacy_sales_flat")}
    if set(names) != want:
        return "The names do not match the categories in legacy_sales_flat."


def v_customers(conn, sql):
    if "sale_customers" not in tables(conn):
        return "Create a table called sale_customers."
    cols = columns(conn, "sale_customers")
    if not {"id", "name", "email", "city"} <= set(cols):
        return "sale_customers needs the columns id, name, email and city."
    if not cols["id"][5]:
        return "Make id the PRIMARY KEY."
    got = {tuple(r) for r in conn.execute("SELECT name, email, city FROM sale_customers")}
    n = scalar(conn, "SELECT COUNT(*) FROM sale_customers")
    if n != 5:
        return f"Expected one row per customer (5), found {n}. Use SELECT DISTINCT and leave out sale_id and the other sale columns."
    want = {tuple(r) for r in conn.execute("SELECT DISTINCT customer_name, customer_email, customer_city FROM legacy_sales_flat")}
    if got != want:
        return "The name/email/city values do not match the customers in legacy_sales_flat."


def v_products(conn, sql):
    if "sale_products" not in tables(conn):
        return "Create a table called sale_products."
    cols = columns(conn, "sale_products")
    if not {"id", "name", "category_id", "price"} <= set(cols):
        return "sale_products needs the columns id, name, category_id and price."
    if not cols["id"][5]:
        return "Make id the PRIMARY KEY."
    n = scalar(conn, "SELECT COUNT(*) FROM sale_products")
    if n != 5:
        return f"Expected one row per product (5), found {n}."
    fks = [(r[2], r[3]) for r in conn.execute("PRAGMA foreign_key_list(sale_products)")]
    if ("sale_categories", "category_id") not in fks:
        return "category_id should be declared as a foreign key: REFERENCES sale_categories(id)."
    ok = scalar(conn, """SELECT COUNT(*) FROM sale_products p
        JOIN sale_categories c ON c.id = p.category_id
        JOIN (SELECT DISTINCT product_name, product_category, product_price FROM legacy_sales_flat) f
          ON f.product_name = p.name AND f.product_category = c.name AND f.product_price = p.price""")
    if ok != 5:
        return "category_id must point to the row of sale_categories whose name is the product's category (look it up with a subquery)."


def v_sales(conn, sql):
    if "sales" not in tables(conn):
        return "Create a table called sales."
    cols = columns(conn, "sales")
    if not {"id", "customer_id", "product_id", "quantity", "sale_date"} <= set(cols):
        return "sales needs the columns id, customer_id, product_id, quantity and sale_date."
    n = scalar(conn, "SELECT COUNT(*) FROM sales")
    if n != 40:
        return f"Every one of the 40 sales should be copied, but sales has {n} row(s)."
    fks = {(r[2], r[3]) for r in conn.execute("PRAGMA foreign_key_list(sales)")}
    if not {("sale_customers", "customer_id"), ("sale_products", "product_id")} <= fks:
        return "Declare both foreign keys: customer_id REFERENCES sale_customers(id) and product_id REFERENCES sale_products(id)."
    ok = scalar(conn, """SELECT COUNT(*) FROM sales s
        JOIN legacy_sales_flat f ON f.sale_id = s.id
        JOIN sale_customers c ON c.id = s.customer_id AND c.name = f.customer_name
        JOIN sale_products p ON p.id = s.product_id AND p.name = f.product_name
        WHERE s.quantity = f.quantity AND s.sale_date = f.sale_date""")
    if ok != 40:
        return f"Only {ok} of 40 sales point at the right customer and product. Look the ids up by name with subqueries."


MIGRATE = CLEAN + CATEGORIES + CUSTOMERS + PRODUCTS + SALES


def v_price_change(conn, sql):
    rows = {r[0]: r[1] for r in conn.execute("SELECT name, price FROM sale_products")}
    if rows.get("Yoga Mat") != 20.99:
        return "Yoga Mat should now cost 20.99 in sale_products."
    others = {k: v for k, v in rows.items() if k != "Yoga Mat"}
    if others != {"Desk Lamp": 24.5, "SQL Basics": 29.99, "Headphones": 79.99, "Board Game": 29.99}:
        return "Only Yoga Mat's price should change: another product was modified or removed."


def v_delete_sales(conn, sql):
    if scalar(conn, "SELECT COUNT(*) FROM sale_customers WHERE name = 'Dev Patel'") != 1:
        return "Dev Patel's customer row should stay: only delete the rows in sales."
    left = scalar(conn, "SELECT COUNT(*) FROM sales WHERE customer_id = (SELECT id FROM sale_customers WHERE name = 'Dev Patel')")
    if left:
        return f"Dev Patel still has {left} sale(s) in sales."
    n = scalar(conn, "SELECT COUNT(*) FROM sales")
    if n != 40 - 6:
        return f"Only Dev Patel's 6 sales should be removed, leaving 34, but sales has {n} row(s)."


EXERCISES = [
    Ex("9.1", "SELECT COUNT(*) - COUNT(DISTINCT customer_name) FROM legacy_sales_flat",
       hint="Rows minus the number of different customers: COUNT(*) - COUNT(DISTINCT ...)."),
    Ex("9.2", """SELECT customer_name FROM legacy_sales_flat
GROUP BY customer_name HAVING COUNT(DISTINCT customer_email) > 1""",
       hint="Group by customer, then keep groups with more than one distinct email (HAVING)."),
    Ex("9.3", """SELECT product_name FROM legacy_sales_flat
GROUP BY product_name HAVING COUNT(DISTINCT product_price) > 1""",
       hint="Same idea as the email check, with product_price."),
    Ex("9.4", CLEAN.split("\n")[1] + "\n" + CLEAN.split("\n")[2], kind="state",
       verify=v_emails_prices, hint="Two UPDATE statements: one for Cara Lund's email, one for Yoga Mat's price. Use WHERE."),
    Ex("9.5", "\n".join(CLEAN.split("\n")[3:5]), kind="state", setup="\n".join(CLEAN.split("\n")[1:3]),
       verify=v_city_category, hint="Two UPDATE statements with a WHERE each: the city typo and the lower-case category."),
    Ex("9.6", """CREATE TABLE contact_phones (contact_id INTEGER, phone TEXT);
INSERT INTO contact_phones VALUES (1, '555-0101'), (1, '555-0102'), (2, '555-0201');""",
       kind="state",
       setup="""CREATE TABLE contacts_bad (id INTEGER PRIMARY KEY, name TEXT, phones TEXT);
INSERT INTO contacts_bad VALUES (1, 'Ann', '555-0101, 555-0102'), (2, 'Ben', '555-0201');""",
       verify=v_phones, hint="One row per phone number: Ann (id 1) gets two rows."),
    Ex("9.7", CATEGORIES, kind="state", setup=CLEAN, verify=v_categories,
       hint="CREATE TABLE sale_categories (...), then INSERT INTO sale_categories (name) SELECT DISTINCT ... FROM legacy_sales_flat."),
    Ex("9.8", CUSTOMERS, kind="state", setup=CLEAN, verify=v_customers,
       hint="Leave id out of the INSERT so SQLite numbers the rows itself."),
    Ex("9.9", PRODUCTS, kind="state", setup=CLEAN + CATEGORIES, verify=v_products,
       hint="For category_id use a subquery: (SELECT id FROM sale_categories WHERE name = product_category)."),
    Ex("9.10", SALES, kind="state", setup=CLEAN + CATEGORIES + CUSTOMERS + PRODUCTS, verify=v_sales,
       hint="Copy sale_id into id, and replace the names with ids using two subqueries, like in the products step."),
    Ex("9.11", "UPDATE sale_products SET price = 20.99 WHERE name = 'Yoga Mat';", kind="state",
       setup=MIGRATE, verify=v_price_change, hint="One UPDATE with a WHERE on the product name."),
    Ex("9.12", "DELETE FROM sales WHERE customer_id = (SELECT id FROM sale_customers WHERE name = 'Dev Patel');",
       kind="state", setup=MIGRATE, verify=v_delete_sales,
       hint="Delete from sales only, and find Dev's id with a subquery on sale_customers."),
]
