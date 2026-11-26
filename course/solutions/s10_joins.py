from ..exercise import Ex

EXERCISES = [
    Ex("10.1", """SELECT c.name, o.id, o.order_date
FROM orders AS o
INNER JOIN customers AS c ON c.id = o.customer_id""",
       hint="Join orders to customers with ON customers.id = orders.customer_id."),
    Ex("10.2", """SELECT p.name AS product, c.name AS category
FROM products AS p
JOIN categories AS c ON c.id = p.category_id
WHERE p.price > 50""", columns=True),
    Ex("10.3", """SELECT c.name, c.city, o.order_date
FROM orders AS o
JOIN customers AS c ON c.id = o.customer_id
WHERE o.status = 'delivered' AND o.order_date >= '2025-06-01'"""),
    Ex("10.4", """SELECT p.name
FROM products AS p
JOIN product_tags AS pt ON pt.product_id = p.id
JOIN tags AS t ON t.id = pt.tag_id
WHERE t.name = 'eco'""", hint="Hop products -> product_tags -> tags and filter on the tag name."),
    Ex("10.5", """SELECT c.name, p.name, i.quantity
FROM orders AS o
JOIN customers AS c ON c.id = o.customer_id
JOIN order_items AS i ON i.order_id = o.id
JOIN products AS p ON p.id = i.product_id
WHERE o.status = 'cancelled'"""),
    Ex("10.6", """SELECT p.name
FROM products AS p
JOIN categories AS c ON c.id = p.category_id
JOIN product_tags AS pt ON pt.product_id = p.id
JOIN tags AS t ON t.id = pt.tag_id
WHERE c.name = 'Toys' AND t.name = 'kids'"""),
    Ex("10.7", """SELECT c.name, o.id AS order_id
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.id""",
       hint="With an INNER JOIN the customers without orders disappear; use LEFT JOIN with customers on the left."),
    Ex("10.8", """SELECT c.name, c.email
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.id
WHERE o.id IS NULL""",
       hint="LEFT JOIN customers to orders, then keep rows where o.id IS NULL."),
    Ex("10.9", """SELECT p.name AS product, c.name AS category
FROM products AS p
LEFT JOIN order_items AS i ON i.product_id = p.id
JOIN categories AS c ON c.id = p.category_id
WHERE i.product_id IS NULL""", columns=True),
    Ex("10.10", """SELECT e.name AS employee, m.name AS manager
FROM employees AS e
LEFT JOIN employees AS m ON m.id = e.manager_id""", columns=True,
       hint="Join employees to itself with two aliases; LEFT JOIN keeps the CEO."),
    Ex("10.11", """SELECT e.name AS employee, e.department AS department,
       m.name AS manager, m.department AS manager_department
FROM employees AS e
JOIN employees AS m ON m.id = e.manager_id
WHERE e.department <> m.department""", columns=True),
    Ex("10.12", """SELECT c.name, COUNT(o.id) AS order_count
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.id
GROUP BY c.id, c.name""", columns=True,
       hint="LEFT JOIN so every customer stays, and COUNT(o.id) (not COUNT(*)) so customers without orders get 0."),
    Ex("10.13", """SELECT c.name AS category, SUM(i.quantity) AS units_sold
FROM order_items AS i
JOIN products AS p ON p.id = i.product_id
JOIN categories AS c ON c.id = p.category_id
GROUP BY c.id, c.name""", columns=True),
    Ex("10.14", """SELECT p.name, COUNT(*) AS review_count, AVG(r.rating) AS avg_rating
FROM products AS p
JOIN reviews AS r ON r.product_id = p.id
GROUP BY p.id, p.name
HAVING COUNT(*) >= 5""", columns=True),
]
