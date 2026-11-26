from nbspec import example, exercise, md

CELLS = [
    md("""
    # Chapter 10 · Joins

    So far every query has read **one table**. Real questions usually need **several**: "Which customer placed
    this order?", "Which products carry the *eco* tag?", "Who is Rosa's manager?". A **join** lets one query
    combine rows from two or more tables, using the id links you met in chapters 1 and 9.

    **In this chapter**
    1. Why we join, and `INNER JOIN` (with table aliases)
    2. Joining more than two tables, including many-to-many links
    3. `LEFT JOIN`: keeping rows that have no match (and the anti-join trick)
    4. Self joins: a table joined to itself
    5. Joins together with `GROUP BY`

    Everything in this chapter only **reads** data, so it runs straight against `playground.db`.
    """),
    # --- 1. INNER JOIN ----------------------------------------------------------------
    md("""
    ## 1. `INNER JOIN` and table aliases

    Data is split across tables on purpose: an order stores only a `customer_id`, not the customer's name.
    A join glues the pieces back together. You say which two tables to combine and **which columns must be equal**
    for two rows to belong together.

    ```sql
    SELECT   columns
    FROM     orders
    INNER JOIN customers ON customers.id = orders.customer_id;
    ```

    Think of two sheets of paper. Each order slip has a customer number written on it, and a separate card index
    holds one card per customer. A join walks through the slips and, for each one, finds the card with the same number
    and clips them together.

    ```
    orders                        customers
    id | customer_id              id | name
    ---+------------              ---+--------
    91 |     17    ---------+----> 17 | Ava S
    92 |     17    ---------+
    93 |      4    ----------------> 4 | Ben T
    94 |    999    (no such customer: this row is dropped by INNER JOIN)
    ```

    An **INNER JOIN** keeps only the pairs that match. A row with no partner on the other side simply does not appear.
    (`JOIN` on its own means `INNER JOIN`.)

    Two small habits make joins readable:
    * **Table aliases**: `FROM orders AS o JOIN customers AS c` lets you write `o.id` and `c.id` instead of the long names.
    * **Qualify columns**: both tables have an `id` column, so you must say which one you mean (`c.id`). Writing `id` alone gives an "ambiguous column" error.

    **Example:** each order together with the name of the customer who placed it.
    """),
    example("""
    SELECT o.id AS order_id, c.name AS customer, o.order_date, o.status
    FROM orders AS o
    INNER JOIN customers AS c ON c.id = o.customer_id
    ORDER BY o.id
    LIMIT 8
    """),
    md("""
    **What to notice:** the result mixes columns from both tables, one row per order. The `ON` condition is the
    "which rows belong together" rule: here `c.id = o.customer_id`. Using `AS` after a column also lets you give clear names to the output.

    A join can still be filtered and sorted like any query: `WHERE` runs on the combined rows.
    """),
    exercise("10.1", """
    List every order together with the customer's name. Return three columns: the customer's `name`,
    the order's `id`, and the order's `order_date`. (500 rows, one per order.)
    """),
    exercise("10.2", """
    List the **name of each product** and the **name of its category** (from the `categories` table) for products
    that cost **more than 50**. Name the two columns `product` and `category`.
    """, tip="products.category_id points to categories.id."),
    exercise("10.3", """
    For orders with status `'delivered'` placed **on or after `'2025-06-01'`**, return the customer's `name`,
    the customer's `city` and the order's `order_date`.
    """),
    # --- 2. Multi-table ---------------------------------------------------------------
    md("""
    ## 2. Joining more than two tables (and many-to-many)

    You can chain joins: the result of the first join is simply "a table" that you join to the next one. Add one
    `JOIN ... ON ...` line per extra table and read the query top to bottom as a path through the data.

    The most interesting case is a **many-to-many** relationship: one order contains many products, and one product
    appears in many orders. A single foreign key cannot express that, so a **junction table** sits in the middle.
    In our database:

    * `order_items` links `orders` and `products` (and stores `quantity` and `unit_price`).
    * `product_tags` links `products` and `tags`.

    ```
    orders ---< order_items >--- products ---< product_tags >--- tags
    ```

    To go from an order to its product names you hop through the junction table:

    ```sql
    FROM orders o
    JOIN order_items i ON i.order_id   = o.id
    JOIN products    p ON p.id         = i.product_id
    ```

    **Example:** the products tagged `eco`, with the category of each. This path crosses four tables.
    """),
    example("""
    SELECT p.name AS product, c.name AS category, t.name AS tag
    FROM tags AS t
    JOIN product_tags AS pt ON pt.tag_id = t.id
    JOIN products     AS p  ON p.id = pt.product_id
    JOIN categories   AS c  ON c.id = p.category_id
    WHERE t.name = 'eco'
    ORDER BY p.name
    """),
    md("""
    **What to notice:** we started from `tags` because the filter is on a tag, and followed the links outward.
    The junction table `product_tags` never shows in the output, it only provides the bridge. Each `JOIN` has its own `ON`.
    """),
    exercise("10.4", """
    List the `name` of every product that has the tag `'eco'`, no other columns.
    (This crosses `products`, `product_tags` and `tags`.)
    """),
    exercise("10.5", """
    For every order with status `'cancelled'`, list each line item as: customer `name`, product `name`,
    and the `quantity`. (Four tables: `customers`, `orders`, `order_items`, `products`.)
    """, tip="The product's name and the customer's name are both called `name`: qualify them with aliases."),
    exercise("10.6", """
    Which products in the **`'Toys'`** category also carry the tag **`'kids'`**? Return just the product `name`.
    """, tip="You need products, categories, product_tags and tags."),
    # --- 3. LEFT JOIN ----------------------------------------------------------------
    md("""
    ## 3. `LEFT JOIN`: keep the rows with no match

    `INNER JOIN` silently drops rows that have no partner. Sometimes those rows are exactly what you care about:
    "customers who never ordered", "products nobody bought". A **LEFT JOIN** keeps **every row of the left table**
    (the one written first) and fills in `NULL` for the right table's columns when there is no match.

    ```sql
    SELECT c.name, o.id
    FROM customers c
    LEFT JOIN orders o ON o.customer_id = c.id;
    ```

    ```
    customers          orders (matching rows)
    Ava  ------------> 91, 92         -> two result rows
    Ben  ------------> 93             -> one result row
    Cleo ---- (none)                  -> one result row with NULL for the order columns
    ```

    **The anti-join.** Because unmatched rows come back with `NULL`, you can find them by filtering on that `NULL`:

    ```sql
    ... LEFT JOIN orders o ON o.customer_id = c.id
    WHERE o.id IS NULL        -- "no matching order exists"
    ```

    Use the right table's **primary key** (or any column that can never be `NULL` in a real row) for that test.

    **Example:** the first few customers with their orders. Customers without orders still appear once, with empty order columns.
    """),
    example("""
    SELECT c.id AS customer_id, c.name, o.id AS order_id, o.order_date
    FROM customers AS c
    LEFT JOIN orders AS o ON o.customer_id = c.id
    WHERE c.id IN (1, 2, 3, 4, 5, 6, 7, 8)
    ORDER BY c.id, o.id
    """),
    md("""
    **What to notice:** a customer with several orders appears several times. If any customer here has no orders, you
    see them once with `NaN`/`None` in the order columns: that is how `NULL` is displayed. With an `INNER JOIN` such customers would vanish.

    Now the anti-join in action, **products that nobody has ever ordered**:
    """),
    example("""
    SELECT p.id, p.name, p.price
    FROM products AS p
    LEFT JOIN order_items AS i ON i.product_id = p.id
    WHERE i.product_id IS NULL
    ORDER BY p.id
    """),
    md("""
    **What to notice:** we only keep rows where the right side is `NULL`, so every row printed is a product with no order lines.
    """),
    exercise("10.7", """
    List **every customer** together with the ids of their orders: columns `name` and `order_id` (the order's `id`).
    Customers who never ordered must still appear, once, with `NULL` as the order id.
    """, tip="Which table must keep all of its rows? Put it on the left."),
    exercise("10.8", """
    Find the customers who have **never placed an order**. Return their `name` and `email`.
    """, tip="LEFT JOIN, then keep the rows where the order side is NULL."),
    exercise("10.9", """
    List the products that have **never been ordered**, with their `name` and the `name` of their category
    (name the columns `product` and `category`).
    """, tip="One LEFT JOIN for the anti-join, and one ordinary join for the category."),
    # --- 4. Self join ----------------------------------------------------------------
    md("""
    ## 4. Self joins

    Sometimes a table points **to itself**. In `employees`, the column `manager_id` holds the `id` of another employee
    (the boss). To show an employee's name next to the manager's name, join `employees` to **itself**. The trick is to
    use two different aliases, so SQL can tell the two "copies" apart: one plays the employee, the other the manager.

    ```sql
    FROM employees AS e
    JOIN employees AS m ON m.id = e.manager_id
    ```

    Imagine two photocopies of the same staff list on your desk: on one you read the employee, on the other you look up the boss.

    The CEO has no manager (`manager_id` is `NULL`), so an `INNER JOIN` would drop them; use a `LEFT JOIN` to keep them.

    **Example:** each employee with their manager (the CEO shows an empty manager).
    """),
    example("""
    SELECT e.name AS employee, e.title, m.name AS manager
    FROM employees AS e
    LEFT JOIN employees AS m ON m.id = e.manager_id
    ORDER BY e.id
    LIMIT 8
    """),
    md("""
    **What to notice:** the same table appears twice with different aliases (`e` and `m`). The first row is the CEO: no manager, so `manager` is `NULL`
    thanks to the `LEFT JOIN`.
    """),
    exercise("10.10", """
    List **every employee** with their manager's name. Return the columns `employee` and `manager`.
    The CEO (who has no manager) must be included, with `NULL` as manager.
    """),
    exercise("10.11", """
    Find employees who work in a **different department than their manager**. Return four columns:
    `employee`, `department` (the employee's), `manager`, and `manager_department`.
    """, tip="An ordinary join is enough; compare e.department with m.department in WHERE."),
    # --- 5. Join + GROUP BY ----------------------------------------------------------
    md("""
    ## 5. Joins together with `GROUP BY`

    Joins and aggregation (chapter 7) work as a team: first the join builds the combined rows, then `GROUP BY`
    summarises them. A typical question: "how many orders per customer?", "revenue per category?".

    ```sql
    SELECT c.name, COUNT(o.id) AS orders
    FROM customers c
    LEFT JOIN orders o ON o.customer_id = c.id
    GROUP BY c.id, c.name;
    ```

    Two points to remember:
    * **Count a column from the right-hand table** (`COUNT(o.id)`), not `COUNT(*)`. For a customer with no orders the left join still makes one row, filled with `NULL`.
      `COUNT(*)` would count that row as 1, while `COUNT(o.id)` skips the `NULL` and correctly gives 0.
    * `WHERE` filters rows *before* grouping, `HAVING` filters groups *after* (see chapter 7).

    **Example:** revenue per category. Each order line is worth `quantity * unit_price`.
    """),
    example("""
    SELECT c.name AS category,
           COUNT(*)                          AS order_lines,
           ROUND(SUM(i.quantity * i.unit_price), 2) AS revenue
    FROM order_items AS i
    JOIN products   AS p ON p.id = i.product_id
    JOIN categories AS c ON c.id = p.category_id
    GROUP BY c.id, c.name
    ORDER BY revenue DESC
    """),
    md("""
    **What to notice:** the join first attaches each order line to its category, then `GROUP BY` collapses the lines into one row per category.
    """),
    exercise("10.12", """
    For **every customer** (even those with no orders) return the `name` and the number of orders they placed,
    as `order_count`. Customers without orders must show `0`.
    """, tip="LEFT JOIN, and COUNT a column of the orders table rather than *."),
    exercise("10.13", """
    Total quantity sold per category: return the category `name` (as `category`) and `SUM(quantity)` as `units_sold`.
    Every category that has at least one sale is listed.
    """),
    exercise("10.14", """
    For products with **at least 5 reviews**, return the product `name`, the number of reviews as `review_count`,
    and the average rating as `avg_rating`.
    """, tip="Join products and reviews, GROUP BY the product, and filter the groups with HAVING."),
    md("""
    ## Recap

    * A **join** combines rows from several tables; the `ON` clause says which rows belong together (usually `child.fk = parent.id`).
    * **`INNER JOIN`** keeps only matching pairs. **`LEFT JOIN`** keeps every left row and fills in `NULL` where nothing matches.
    * **Many-to-many** relationships go through a junction table (`order_items`, `product_tags`): join through it with two `ON` clauses.
    * **Anti-join:** `LEFT JOIN ... WHERE right.key IS NULL` finds rows with no partner.
    * **Self join:** join a table to itself using two aliases (employee and manager).
    * With `GROUP BY`, the join builds rows first and the grouping summarises them. Use `COUNT(right_table.column)` after a `LEFT JOIN`.
    * Aliases (`o`, `c`) keep queries short, and qualifying columns (`c.id`) avoids ambiguity.

    **Common mistakes**
    * Using `INNER JOIN` when you need the unmatched rows too (customers with no orders silently vanish).
    * Putting the "no match" test in the wrong place: `WHERE o.id IS NULL` works for an anti-join, but a filter such as `WHERE o.status = 'shipped'` on the right table turns a `LEFT JOIN` back into an inner join. Move such filters into the `ON` clause if you want to keep unmatched left rows.
    * Forgetting an `ON` condition: every row of one table is paired with every row of the other (a huge, meaningless result).
    * Using `COUNT(*)` after a `LEFT JOIN`: it counts the `NULL` placeholder row as 1.
    * Not qualifying columns that exist in both tables (`id`, `name`): SQLite complains about an ambiguous column.
    * Joining through a junction table but forgetting that one product can appear in many rows: counts and sums multiply with the number of matching rows.

    Next up: **Chapter 11 · Performance**, how to keep these queries fast on large tables.
    """),
]
