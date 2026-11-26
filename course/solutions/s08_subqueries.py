from ..exercise import Ex

SUB = (r"\(\s*SELECT", "This exercise is about subqueries: put a SELECT inside parentheses somewhere in your query.")
CTE = (r"\bWITH\b", "This exercise asks for a CTE: start your query with WITH name AS ( ... ).")
EXISTS = (r"\bEXISTS\b", "Use EXISTS (SELECT ... ) for this one.")
FROM_SUB = (r"\bFROM\s*\(\s*SELECT", "Put the inner query in the FROM clause: FROM (SELECT ...).")

EXERCISES = [
    # --- scalar subqueries
    Ex("8.1", "SELECT name, price FROM products WHERE price > (SELECT AVG(price) FROM products)",
       require=(SUB,), hint="The inner query returns one number: the average price."),
    Ex("8.2", "SELECT name, price FROM products WHERE price = (SELECT MAX(price) FROM products)",
       require=(SUB,), hint="More than one product can share the highest price, so do not use LIMIT 1."),
    Ex("8.3", "SELECT name, price, ROUND(price - (SELECT AVG(price) FROM products), 2) AS diff_from_avg FROM products",
       columns=True, require=(SUB,),
       hint="A scalar subquery can sit in the SELECT list, e.g. price - (SELECT ...)."),
    # --- IN
    Ex("8.4", "SELECT name FROM customers WHERE id IN (SELECT customer_id FROM orders)",
       require=(SUB,), hint="The inner query lists customer ids that appear in orders."),
    Ex("8.5", "SELECT name FROM products WHERE id NOT IN (SELECT product_id FROM order_items)",
       require=(SUB,), hint="NOT IN keeps the rows whose id is missing from the inner list."),
    Ex("8.6", """SELECT name FROM customers WHERE id IN (
  SELECT customer_id FROM orders WHERE id IN (
    SELECT order_id FROM order_items WHERE product_id IN (
      SELECT id FROM products WHERE category_id IN (
        SELECT id FROM categories WHERE name = 'Electronics'))))""",
       require=((r"\(\s*SELECT.*\(\s*SELECT", "Nest at least two subqueries: work from the category name outwards to the customer."),),
       hint="Chain it: category -> products -> order_items -> orders -> customers, each step an IN (SELECT ...)."),
    # --- EXISTS
    Ex("8.7", """SELECT name FROM customers c
WHERE EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.id AND o.status = 'cancelled')""",
       require=(EXISTS,), hint="Inside EXISTS, connect the order to the outer customer with o.customer_id = c.id."),
    Ex("8.8", """SELECT name FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.id)""",
       require=((r"\bNOT\s+EXISTS\b", "Use NOT EXISTS (SELECT ... ) for this one."),),
       hint="Keep customers for whom no matching order exists."),
    Ex("8.9", """SELECT name FROM customers c
WHERE EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.id)
  AND NOT EXISTS (SELECT 1 FROM reviews r WHERE r.customer_id = c.id)""",
       require=(EXISTS,), hint="Combine one EXISTS (has orders) and one NOT EXISTS (has reviews) with AND."),
    # --- subquery in FROM
    Ex("8.10", "SELECT AVG(n) FROM (SELECT customer_id, COUNT(*) AS n FROM orders GROUP BY customer_id)",
       require=(FROM_SUB,), hint="Inner query: one row per customer with their order count. Outer query: the average of that count."),
    Ex("8.11", """SELECT n AS orders_placed, COUNT(*) AS customers
FROM (SELECT customer_id, COUNT(*) AS n FROM orders GROUP BY customer_id)
GROUP BY n ORDER BY n""", ordered=True, columns=True, require=(FROM_SUB,),
       hint="Group the inner result again: this time by the count itself."),
    Ex("8.12", """SELECT category_id, avg_price
FROM (SELECT category_id, AVG(price) AS avg_price FROM products GROUP BY category_id)
ORDER BY avg_price DESC LIMIT 1""", ordered=True, columns=True, require=(FROM_SUB,),
       hint="Compute the average price per category in a subquery, then sort that little table."),
    # --- correlated
    Ex("8.13", """SELECT name, price FROM products p
WHERE price > (SELECT AVG(price) FROM products WHERE category_id = p.category_id)""",
       require=(SUB,), hint="Inside the subquery, compare category_id with p.category_id from the outer row."),
    Ex("8.14", """SELECT name, department, salary FROM employees e
WHERE salary > (SELECT AVG(salary) FROM employees WHERE department = e.department)""",
       require=(SUB,), hint="Same pattern as the products exercise, with department instead of category."),
    Ex("8.15", """SELECT name, (SELECT MAX(order_date) FROM orders o WHERE o.customer_id = c.id) AS last_order
FROM customers c""", columns=True, require=(SUB,),
       hint="A correlated scalar subquery in the SELECT list, aliased AS last_order. Customers without orders get NULL."),
    # --- CTE
    Ex("8.16", """WITH recent AS (SELECT * FROM orders WHERE order_date >= '2025-01-01')
SELECT status, COUNT(*) AS orders FROM recent GROUP BY status""", columns=True, require=(CTE,),
       hint="Define the CTE first, then group it like any table."),
    Ex("8.17", """WITH order_counts AS (SELECT customer_id, COUNT(*) AS n FROM orders GROUP BY customer_id)
SELECT customer_id, n FROM order_counts
WHERE n > (SELECT AVG(n) FROM order_counts)""", columns=True, require=(CTE,),
       hint="You can use the CTE twice: once in FROM and once inside the subquery that computes the average."),
    # --- multiple CTEs
    Ex("8.18", """WITH dept AS (SELECT department, AVG(salary) AS avg_salary FROM employees GROUP BY department),
     company AS (SELECT AVG(salary) AS avg_salary FROM employees)
SELECT department, avg_salary FROM dept
WHERE avg_salary > (SELECT avg_salary FROM company)""", columns=True,
       require=(CTE, (r"\)\s*,\s*\w+\s+AS\s*\(", "Define two CTEs, separated by a comma (WITH a AS (...), b AS (...)).")),
       hint="One CTE per department, one for the whole company, then compare."),
    Ex("8.19", """WITH review_stats AS (
  SELECT product_id, AVG(rating) AS avg_rating, COUNT(*) AS n FROM reviews GROUP BY product_id),
best AS (SELECT MAX(avg_rating) AS top FROM review_stats WHERE n >= 5)
SELECT product_id, avg_rating FROM review_stats
WHERE n >= 5 AND avg_rating = (SELECT top FROM best)""", columns=True,
       require=(CTE, (r"\)\s*,\s*\w+\s+AS\s*\(", "Define two CTEs; the second may use the first.")),
       hint="Remember the n >= 5 filter in both places: the best average only counts products with enough reviews."),
    # --- CTE vs subquery
    Ex("8.20", """WITH order_counts AS (SELECT customer_id, COUNT(*) AS n FROM orders GROUP BY customer_id)
SELECT customer_id, n FROM order_counts WHERE n >= 8""", columns=True, require=(CTE,),
       hint="Move the inner SELECT to the top as a CTE, give it a name, and select from that name."),
    Ex("8.21", """WITH cat AS (SELECT category_id, AVG(price) AS avg_price FROM products GROUP BY category_id)
SELECT name, price FROM products p
WHERE price > (SELECT avg_price FROM cat WHERE cat.category_id = p.category_id)""", require=(CTE,),
       hint="The CTE holds one average per category; look up the matching one for each product."),
]
