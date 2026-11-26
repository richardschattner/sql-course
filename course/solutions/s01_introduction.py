from ..exercise import Ex

EXERCISES = [
    Ex("1.1", "SELECT * FROM categories"),
    Ex("1.2", "SELECT name, price FROM products", columns=True),
    Ex("1.3", "SELECT COUNT(*) FROM orders"),
    Ex("1.4", "SELECT id, customer_id, order_date FROM orders"),
    Ex("1.5", "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name",
       hint="Look in sqlite_master, and keep only rows where type is 'table'."),
    Ex("1.6", "SELECT name FROM pragma_table_info('customers')",
       hint="pragma_table_info('customers') behaves like a table with one row per column."),
]
