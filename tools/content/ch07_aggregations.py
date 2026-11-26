from nbspec import example, exercise, md

CELLS = [
    md("""
    # Chapter 7 · Aggregations

    So far each result row came from one row of a table. An **aggregation** squeezes *many* rows into one answer:
    a count, a total, an average. Add `GROUP BY` and you get one answer per group, such as "orders per status".

    **In this chapter**
    1. `COUNT`, `SUM`, `AVG`, `MIN`, `MAX`
    2. `COUNT(*)` versus `COUNT(column)` and NULLs
    3. `GROUP BY`
    4. `HAVING`: filtering groups (and how it differs from `WHERE`)
    5. Putting it together: aggregate analysis
    """),
    # --- 1 ---
    md("""
    ## 1. The aggregate functions

    An **aggregate function** reads a whole column of values and returns one value:

    | function | returns |
    |---|---|
    | `COUNT(x)` | how many values |
    | `SUM(x)` | the total |
    | `AVG(x)` | the average |
    | `MIN(x)` / `MAX(x)` | smallest / largest |

    ```sql
    SELECT COUNT(*), SUM(quantity), AVG(unit_price)
    FROM   order_items;
    ```

    Think of the bottom row of a spreadsheet where you add up a column. Without `GROUP BY`, the whole table is
    one big group, so you get exactly **one row**. `AVG` often gives long decimals, so wrap it in `ROUND(value, 2)`.

    **Example:** a summary of the product prices.
    """),
    example("""
    SELECT COUNT(*) AS products, MIN(price) AS cheapest, MAX(price) AS priciest,
           ROUND(AVG(price), 2) AS average
    FROM products
    """),
    md("""
    **What to notice:** many rows in, one row out. `MIN` and `MAX` also work on text (alphabetical) and dates.
    """),
    exercise("7.1", "What is the **total number of items sold**, i.e. the sum of `quantity` over all `order_items`? One value."),
    exercise("7.2", "In one row, show the lowest price as `cheapest` and the highest price as `priciest` from `products`."),
    exercise("7.3", "What is the average review rating, **rounded to 2 decimals**, named `avg_rating`?"),
    # --- 2 ---
    md("""
    ## 2. COUNT(*) versus COUNT(column), and NULLs

    * `COUNT(*)` counts **rows**.
    * `COUNT(column)` counts rows where that column is **not NULL**.

    All the other aggregates (`SUM`, `AVG`, `MIN`, `MAX`) also **ignore NULLs**. That matters: an average over 29 salaries is
    not the same as the total divided by 30 staff members.

    **Example:** how many customers do we have, and for how many do we know a phone number?
    """),
    example("SELECT COUNT(*) AS customers, COUNT(phone) AS with_phone FROM customers"),
    md("""
    **What to notice:** 100 versus 75. The missing 25 are exactly the rows where `phone IS NULL`.
    """),
    exercise("7.4", "In one row, show the number of customers as `customers` and the number with a phone number as `with_phone`."),
    exercise("7.5", "How many reviews have **no comment**? Name the column `without_comment`. Do it with `COUNT`s, not with `WHERE`."),
    exercise("7.6", "From `employees` show in one row `staff` (all employees), `with_salary` (employees with a salary) and `avg_salary` (average of `salary`).",
             tip="Do not round avg_salary."),
    # --- 3 ---
    md("""
    ## 3. GROUP BY

    `GROUP BY` splits the rows into groups that share a value, then the aggregates are computed **once per group**.
    Imagine sorting a pile of orders into stacks by status, then counting each stack.

    ```sql
    SELECT status, COUNT(*)
    FROM   orders
    GROUP BY status;
    ```

    The rule: every column in `SELECT` must either be in `GROUP BY` or be inside an aggregate function.
    You can group by several columns; each distinct *combination* is a group.

    **Example:** orders per status.
    """),
    example("SELECT status, COUNT(*) AS orders FROM orders GROUP BY status ORDER BY orders DESC"),
    md("""
    **What to notice:** one row per status, and the counts add up to the 500 orders.
    """),
    exercise("7.7", "Count the orders per `status`. Show `status` and `orders` (the count)."),
    exercise("7.8", "Per `category_id`, show the average product price rounded to 2 decimals as `avg_price` and the highest price as `max_price`."),
    exercise("7.9", "Per `department` in `employees` show `staff` (rows), `with_salary` (`COUNT(salary)`) and `avg_salary` (not rounded).",
             tip="Which department has staff without a salary?"),
    exercise("7.10", "Count the customers per **country and city together**: show `country`, `city`, `customers`."),
    # --- 4 ---
    md("""
    ## 4. HAVING: filtering groups

    `WHERE` filters **rows** *before* they are grouped, so it cannot see aggregate results.
    `HAVING` filters **groups** *after* they are formed, so it can use `COUNT`, `SUM`, and so on.

    ```sql
    SELECT   city, COUNT(*)
    FROM     customers
    WHERE    country = 'UK'          -- row filter: before grouping
    GROUP BY city
    HAVING   COUNT(*) > 5;           -- group filter: after grouping
    ```

    The clause order is fixed: `WHERE`, `GROUP BY`, `HAVING`, `ORDER BY`, `LIMIT`.
    Rule of thumb: if the condition mentions an aggregate, it belongs in `HAVING`; otherwise prefer `WHERE`,
    because it removes rows early. Writing `WHERE COUNT(*) > 5` is an error.

    **Example:** cities with more than 8 customers.
    """),
    example("""
    SELECT city, COUNT(*) AS customers
    FROM customers
    GROUP BY city
    HAVING COUNT(*) > 8
    ORDER BY customers DESC, city
    """),
    md("""
    **What to notice:** there are 12 cities in the table, but only 6 groups survive the `HAVING`.

    `WHERE` and `HAVING` often work **together**. Here, `WHERE` first throws away cancelled orders (rows), then
    `HAVING` keeps customers with at least 8 of the remaining ones (groups):
    """),
    example("""
    SELECT customer_id, COUNT(*) AS orders
    FROM orders
    WHERE status <> 'cancelled'
    GROUP BY customer_id
    HAVING COUNT(*) >= 8
    ORDER BY orders DESC, customer_id
    """),
    exercise("7.11", "Show the cities with **more than 8 customers**: `city` and `customers` (count).",
             tip="The condition is about a count, so which clause?"),
    exercise("7.12", "Per `customer_id`, count their orders as `orders`, **ignoring cancelled orders**, and keep only customers with **at least 8** such orders."),
    exercise("7.13", """
             Per `product_id` in `reviews`, show `avg_rating` (rounded to 2 decimals) and `reviews` (count).
             Keep products whose **average rating is at least 4.5 and that have at least 5 reviews**.
             Sort by `avg_rating` descending, then `product_id`.
             """),
    # --- 5 ---
    md("""
    ## 5. Aggregate analysis

    Real questions combine everything: group, aggregate, filter groups, sort, and take the top few.
    Sorting by an aggregate works with the alias you gave it, just like in chapter 6.

    **Example:** the three products that sold the most units.
    """),
    example("""
    SELECT product_id, SUM(quantity) AS units
    FROM order_items
    GROUP BY product_id
    ORDER BY units DESC, product_id
    LIMIT 3
    """),
    md("""
    **What to notice:** `GROUP BY` runs first (one row per product), then the sort and `LIMIT` work on those groups.

    Groups can also come from an expression. `SUBSTR(order_date, 1, 7)` cuts the text `'2024-03-15'` down to `'2024-03'`, the month.
    """),
    exercise("7.14", "Find the **3 products with the most units sold** (sum of `quantity` in `order_items`). Show `product_id` and `units`; break ties by `product_id`."),
    exercise("7.15", "Count **delivered** orders per month as `orders`, showing the month as `month` (`'YYYY-MM'`, use `SUBSTR(order_date, 1, 7)`). Keep months with **at least 15** delivered orders, sorted by month."),
    md("""
    ## Recap

    * `COUNT`, `SUM`, `AVG`, `MIN`, `MAX` turn many rows into one value.
    * `COUNT(*)` counts rows; `COUNT(col)` and all other aggregates skip NULLs.
    * `GROUP BY` makes one result row per group; every selected column is grouped or aggregated.
    * `WHERE` filters rows before grouping; `HAVING` filters groups after, and is the place for aggregate conditions.

    **Common mistakes**
    * Writing `WHERE COUNT(*) > 3`: use `HAVING`.
    * Putting a plain column in `SELECT` that is not in `GROUP BY`.
    * Moving a row filter into `HAVING` (it works sometimes but is slower and confusing), or the other way round.
    * Assuming `AVG` divides by all rows: it ignores NULLs.
    * Forgetting a tie-breaker after `ORDER BY` on an aggregate.

    Next up: **Chapter 8 · Subqueries**, queries inside queries.
    """),
]
