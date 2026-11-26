from ..exercise import Ex

EXERCISES = [
    # ORDER BY, ASC / DESC
    Ex("6.1", "SELECT name, price FROM products ORDER BY name", ordered=True,
       hint="Add ORDER BY name at the end of the query."),
    Ex("6.2", "SELECT id, name, price FROM products ORDER BY price DESC, id", ordered=True,
       hint="ORDER BY price DESC puts the biggest first; add ', id' to break ties."),
    Ex("6.3", "SELECT name, city, country FROM customers ORDER BY country, city, name", ordered=True,
       hint="ORDER BY takes several columns separated by commas: country, then city, then name."),
    Ex("6.4", "SELECT id, name, category_id, price FROM products ORDER BY category_id, price DESC, id", ordered=True,
       hint="Each column in ORDER BY has its own direction: category_id (ascending), price DESC, id."),
    # NULLs
    Ex("6.5", "SELECT id, name, salary FROM employees ORDER BY salary IS NULL, salary, id", ordered=True,
       hint="NULLs sort first in ASC order. 'salary IS NULL' is 0 for real salaries and 1 for NULL, so sort by it first."),
    Ex("6.6", "SELECT id, name, phone FROM customers ORDER BY phone DESC, id", ordered=True,
       hint="In DESC order the NULLs come last. Break ties with id."),
    # LIMIT
    Ex("6.7", "SELECT id, name, price FROM products ORDER BY price, id LIMIT 5", ordered=True,
       hint="ORDER BY price (ascending), then id, then LIMIT 5."),
    Ex("6.8", "SELECT id, name, stock FROM products WHERE discontinued = 0 ORDER BY stock DESC, id LIMIT 3", ordered=True,
       hint="WHERE comes before ORDER BY, and LIMIT comes last."),
    Ex("6.9", "SELECT id, order_date FROM orders ORDER BY order_date DESC, id DESC LIMIT 1", ordered=True,
       hint="Sort newest first (order_date DESC, id DESC) and keep one row."),
    # OFFSET / pagination
    Ex("6.10", "SELECT id, name FROM customers ORDER BY name LIMIT 10 OFFSET 20", ordered=True,
       hint="Page 3 with 10 rows per page skips 2 pages = 20 rows: LIMIT 10 OFFSET 20."),
    Ex("6.11", "SELECT id, order_date, status FROM orders ORDER BY order_date DESC, id DESC LIMIT 15 OFFSET 15", ordered=True,
       hint="Page 2 of 15 rows skips the first 15: LIMIT 15 OFFSET 15."),
    # aliases / organizing
    Ex("6.12", "SELECT name, price * stock AS stock_value FROM products ORDER BY stock_value DESC, id LIMIT 5",
       ordered=True, columns=True,
       hint="Compute price * stock AS stock_value, then ORDER BY stock_value DESC, id. Remember LIMIT 5."),
    Ex("6.13", "SELECT name AS customer, city AS town FROM customers WHERE country = 'UK' ORDER BY town, customer",
       ordered=True, columns=True,
       hint="Rename with AS, and you may use the new names in ORDER BY."),
]
