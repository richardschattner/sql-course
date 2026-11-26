from ..exercise import Ex

EXERCISES = [
    # basic aggregates
    Ex("7.1", "SELECT SUM(quantity) FROM order_items", hint="SUM adds up every value of a column."),
    Ex("7.2", "SELECT MIN(price) AS cheapest, MAX(price) AS priciest FROM products", columns=True,
       hint="Two aggregates in one SELECT, each renamed with AS."),
    Ex("7.3", "SELECT ROUND(AVG(rating), 2) AS avg_rating FROM reviews", columns=True,
       hint="ROUND(AVG(rating), 2) AS avg_rating"),
    # COUNT(*) vs COUNT(col)
    Ex("7.4", "SELECT COUNT(*) AS customers, COUNT(phone) AS with_phone FROM customers", columns=True,
       hint="COUNT(*) counts rows, COUNT(phone) counts only rows where phone is not NULL."),
    Ex("7.5", "SELECT COUNT(*) - COUNT(comment) AS without_comment FROM reviews", columns=True,
       hint="Rows without a comment = all rows minus rows where comment is not NULL."),
    Ex("7.6", "SELECT COUNT(*) AS staff, COUNT(salary) AS with_salary, AVG(salary) AS avg_salary FROM employees",
       columns=True,
       hint="AVG(salary) already ignores NULLs. COUNT(salary) skips them too."),
    # GROUP BY
    Ex("7.7", "SELECT status, COUNT(*) AS orders FROM orders GROUP BY status", columns=True,
       hint="Every non-aggregated column in SELECT must appear in GROUP BY."),
    Ex("7.8", "SELECT category_id, ROUND(AVG(price), 2) AS avg_price, MAX(price) AS max_price FROM products GROUP BY category_id",
       columns=True, hint="GROUP BY category_id and use AVG and MAX."),
    Ex("7.9", "SELECT department, COUNT(*) AS staff, COUNT(salary) AS with_salary, AVG(salary) AS avg_salary "
              "FROM employees GROUP BY department", columns=True,
       hint="Same aggregates as exercise 7.6, but per department."),
    Ex("7.10", "SELECT country, city, COUNT(*) AS customers FROM customers GROUP BY country, city", columns=True,
       hint="You can group by two columns: GROUP BY country, city."),
    # HAVING
    Ex("7.11", "SELECT city, COUNT(*) AS customers FROM customers GROUP BY city HAVING COUNT(*) > 8", columns=True,
       require=[(r"\bHAVING\b", "Filtering on a group's count needs HAVING (WHERE cannot use COUNT).")],
       hint="Filter groups with HAVING COUNT(*) > 8, after GROUP BY."),
    Ex("7.12", "SELECT customer_id, COUNT(*) AS orders FROM orders WHERE status <> 'cancelled' "
               "GROUP BY customer_id HAVING COUNT(*) >= 8", columns=True,
       hint="Two filters: WHERE removes cancelled orders before grouping, HAVING keeps big groups afterwards."),
    Ex("7.13", "SELECT product_id, ROUND(AVG(rating), 2) AS avg_rating, COUNT(*) AS reviews FROM reviews "
               "GROUP BY product_id HAVING AVG(rating) >= 4.5 AND COUNT(*) >= 5 ORDER BY avg_rating DESC, product_id",
       ordered=True, columns=True,
       hint="HAVING can combine several aggregate conditions with AND."),
    # analysis
    Ex("7.14", "SELECT product_id, SUM(quantity) AS units FROM order_items GROUP BY product_id "
               "ORDER BY units DESC, product_id LIMIT 3", ordered=True, columns=True,
       hint="GROUP BY, then ORDER BY the aggregate (units DESC, product_id), then LIMIT 3."),
    Ex("7.15", "SELECT SUBSTR(order_date, 1, 7) AS month, COUNT(*) AS orders FROM orders WHERE status = 'delivered' "
               "GROUP BY month HAVING COUNT(*) >= 15 ORDER BY month", ordered=True, columns=True,
       hint="SUBSTR(order_date, 1, 7) gives 'YYYY-MM'. Group by it, filter with HAVING, sort by month."),
]
