from nbspec import example, exercise, md

CELLS = [
    md("""
    # Chapter 8 · Subqueries and CTEs

    So far every query had one `SELECT`. Real questions are often **two questions in one**:
    "Which products cost more than the *average* price?" First you need the average, then you compare.
    A **subquery** lets you put the first question *inside* the second. A **CTE** (a `WITH` clause) lets you give
    that inner question a name, so long queries stay readable.

    **In this chapter**
    1. Scalar subqueries (a subquery that returns one value)
    2. Subqueries with `IN` (a subquery that returns a list)
    3. `EXISTS` and `NOT EXISTS`
    4. A subquery in the `FROM` clause
    5. Correlated subqueries
    6. CTEs with `WITH`
    7. Several CTEs in one query
    8. CTE or subquery: which one when?

    All of this chapter is read-only: we only run `SELECT`s. Joins (chapter 10) can often solve the same problems;
    here we deliberately use the subquery way so you see both tools later.
    """),
    # --- 1 scalar
    md("""
    ## 1. Scalar subqueries

    A **subquery** is a `SELECT` written inside parentheses inside another query. A **scalar** subquery returns
    exactly **one value** (one row, one column), so you can use it anywhere a single value fits: in a `WHERE`
    comparison, or even in the `SELECT` list.

    ```sql
    SELECT name, price
    FROM products
    WHERE price > (SELECT AVG(price) FROM products);
    ```

    The database runs the inner query first, gets one number, and then runs the outer query with that number
    plugged in. It is like asking a colleague "what is the average price?" before you can answer "which
    products are above it?".

    Why not just type the number? Because the data changes: the subquery stays correct without you editing anything.

    **Example:** products priced above the average price.
    """),
    example("""
    SELECT name, price
    FROM products
    WHERE price > (SELECT AVG(price) FROM products)
    ORDER BY price
    """),
    md("""
    **What to notice:** the inner query on its own returns a single number (try running it). The outer query
    never mentions that number; it just uses it. If the inner query returned several rows, a comparison like `>` would be ambiguous, so keep scalar subqueries to one value.
    """),
    exercise("8.1", "List the `name` and `price` of every product that costs **more than the average price** of all products.",
             tip="Use a subquery, not a hard-coded number."),
    exercise("8.2", "List the `name` and `price` of the **most expensive product(s)**. Several products may share the top price: return all of them.",
             tip="Compare with (SELECT MAX(price) ...). LIMIT 1 would return only one of the ties."),
    exercise("8.3", """
    List every product's `name` and `price`, plus a third column named `diff_from_avg`: its price minus the average price of all
    products, rounded to 2 decimals.""", tip="A scalar subquery can also appear in the SELECT list. Use ROUND(..., 2)."),
    # --- 2 IN
    md("""
    ## 2. Subqueries with IN

    When the inner query returns **a list** (one column, many rows), use `IN` (you met `IN` with a typed list in chapter 5).
    `x IN (subquery)` is true if `x` appears anywhere in the list the subquery produces. `NOT IN` is the opposite.

    ```sql
    SELECT name
    FROM customers
    WHERE id IN (SELECT customer_id FROM orders);
    ```

    Analogy: you have a guest list from one sheet (the inner query) and you check each person in another sheet
    against it. The subquery builds the list for you, so you never type ids by hand.

    **Example:** customers who have placed at least one order.
    """),
    example("""
    SELECT name
    FROM customers
    WHERE id IN (SELECT customer_id FROM orders)
    ORDER BY name
    LIMIT 10
    """),
    md("""
    **What to notice:** a customer who ordered 20 times is still shown once: `IN` only asks "is this id in the list?",
    it does not multiply rows. (`LIMIT 10` just keeps the output short.)

    > Watch out: if the inner list contains a `NULL`, `NOT IN` returns *no rows at all* (any comparison with NULL is unknown).
    > When the list could contain NULLs, add `WHERE column IS NOT NULL` inside the subquery, or use `NOT EXISTS` (next section).
    """),
    exercise("8.4", "List the `name` of every customer who has **placed at least one order**."),
    exercise("8.5", "List the `name` of every product that has **never been ordered** (its id never appears in `order_items.product_id`)."),
    exercise("8.6", """
    List the `name` of every customer who has ordered at least one product from the **Electronics** category.
    Use nested subqueries, working outwards: category name -> product ids -> order ids (via `order_items`) -> customer ids (via `orders`).""",
             tip="Four tables: categories, products, order_items, orders. Each step is an IN (SELECT ...)."),
    # --- 3 EXISTS
    md("""
    ## 3. EXISTS and NOT EXISTS

    `EXISTS (subquery)` is true if the subquery returns **at least one row**, and false otherwise. It does not care
    what the rows contain, which is why people write `SELECT 1`.

    ```sql
    SELECT name
    FROM customers c
    WHERE EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.id);
    ```

    Here the inner query refers to the outer row (`c.id`), so it is checked **once per customer**: "does an order exist for *this* customer?".
    The little letters `c` and `o` are **aliases** (short nicknames for tables) so we can tell the two apart.

    Analogy: `EXISTS` is a bouncer asking "is there at least one booking under this name?". He does not read the whole booking.

    `NOT EXISTS` flips the answer, and it is the safest way to find "things with no match": it is not troubled by NULLs the way `NOT IN` is.

    **Example:** customers who have **never** placed an order.
    """),
    example("""
    SELECT name, signup_date
    FROM customers c
    WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.id)
    ORDER BY name
    """),
    md("""
    **What to notice:** these are the customers who signed up but never bought anything. The inner query runs
    "for each customer" and the customer is kept only when it finds nothing.
    """),
    exercise("8.7", "List the `name` of every customer who has at least one **cancelled** order (`status = 'cancelled'`). Use `EXISTS`."),
    exercise("8.8", "List the `name` of every customer who has **no orders at all**, using `NOT EXISTS`."),
    exercise("8.9", """
    List the `name` of every customer who has **placed at least one order but never written a review**.
    Use one `EXISTS` and one `NOT EXISTS`.""", tip="reviews has a customer_id column."),
    # --- 4 FROM
    md("""
    ## 4. A subquery in the FROM clause

    A subquery can also stand **where a table would stand**. The inner query produces a small temporary table,
    and the outer query selects from it. SQL requires that this temporary table is something you can query like any other, so its columns
    need names (give calculated columns an `AS` alias).

    ```sql
    SELECT AVG(n)
    FROM (SELECT customer_id, COUNT(*) AS n
          FROM orders
          GROUP BY customer_id);
    ```

    This is the way to **aggregate an aggregate**. You cannot write `AVG(COUNT(*))` directly, but you can
    count in the inner query and average those counts in the outer one. Think of it as a two-step spreadsheet: first
    build a helper sheet of order counts per customer, then take the average of that sheet.

    **Example:** the average number of orders per customer (among customers who ordered).
    """),
    example("""
    SELECT AVG(n) AS avg_orders_per_customer
    FROM (SELECT customer_id, COUNT(*) AS n
          FROM orders
          GROUP BY customer_id)
    """),
    md("""
    **What to notice:** run the inner query alone first: it has one row per customer. The outer query reduces those rows to one number.
    """),
    exercise("8.10", "What is the **average number of orders per customer** (customers with at least one order)? Return one number.",
             tip="Count orders per customer in a subquery in FROM, then average the counts."),
    exercise("8.11", """
    How many customers placed exactly 1 order, exactly 2 orders, and so on? Return two columns, `orders_placed` and `customers`,
    sorted by `orders_placed` ascending.""", tip="Inner query: orders per customer. Outer query: group by that count."),
    exercise("8.12", """
    Which product category has the highest **average product price**? Return its `category_id` and the average as `avg_price`
    (one row). Compute the average per category in a subquery in `FROM`, then sort/limit in the outer query."""),
    # --- 5 correlated
    md("""
    ## 5. Correlated subqueries

    Until now the inner query ran **once** and the outer query used its answer. A **correlated** subquery
    refers to a column of the **outer row**, so it is re-evaluated for every outer row. You already saw one in `EXISTS`.

    ```sql
    SELECT name, price
    FROM products p
    WHERE price > (SELECT AVG(price)
                   FROM products
                   WHERE category_id = p.category_id);
    ```

    For each product `p`, the inner query computes the average price **of that product's own category**, and the
    product is kept if it beats it. Analogy: "who earns more than the average in *their own* department?" The comparison group changes row by row.

    The price of this flexibility: it can be slower on huge tables, because the inner query may run many times. For our small data it is instant.

    **Example:** products that cost more than the average of their own category.
    """),
    example("""
    SELECT name, category_id, price
    FROM products p
    WHERE price > (SELECT AVG(price)
                   FROM products
                   WHERE category_id = p.category_id)
    ORDER BY category_id, price DESC
    """),
    md("""
    **What to notice:** a product costing 50 could be "expensive" in Books but "cheap" in Electronics. The inner query changes
    with the row because it mentions `p.category_id`. Remove that reference and it becomes an ordinary, uncorrelated subquery with a single global average.
    """),
    exercise("8.13", "List the `name` and `price` of every product that costs **more than the average price in its own category**.",
             tip="Use the alias p for the outer products table and refer to p.category_id inside."),
    exercise("8.14", "List the `name`, `department` and `salary` of every employee who earns **more than the average salary of their own department**."),
    exercise("8.15", """
    List every customer's `name` together with the date of their **latest order** as a column named `last_order`
    (customers without orders get NULL). Put a correlated subquery in the SELECT list.""", tip="(SELECT MAX(order_date) FROM orders WHERE customer_id = ...)"),
    # --- 6 CTE
    md("""
    ## 6. CTEs with WITH

    A **CTE** (Common Table Expression) gives a query a **name**, defined at the top with `WITH`. After that, you use the name like a table.

    ```sql
    WITH order_counts AS (
        SELECT customer_id, COUNT(*) AS n
        FROM orders
        GROUP BY customer_id
    )
    SELECT customer_id, n
    FROM order_counts
    WHERE n > 6;
    ```

    It is the same idea as a subquery in `FROM`, but written **first** and **named**. Analogy: instead of
    folding a recipe step into the middle of a sentence, you write "Step 1: make the sauce" as a labelled step and refer to it afterwards.
    The big payoffs are readability (read top to bottom) and **reuse**: you can use the same CTE more than once in the same query.

    The CTE exists only for that one query, it is not saved in the database.

    **Example:** customers with an above-average number of orders. The CTE is used twice: once to list, once to compute the average.
    """),
    example("""
    WITH order_counts AS (
        SELECT customer_id, COUNT(*) AS n
        FROM orders
        GROUP BY customer_id
    )
    SELECT customer_id, n
    FROM order_counts
    WHERE n > (SELECT AVG(n) FROM order_counts)
    ORDER BY n DESC, customer_id
    LIMIT 10
    """),
    md("""
    **What to notice:** without the CTE you would have to copy the whole `GROUP BY` query twice. With it, the logic
    is written once and given a meaningful name.
    """),
    exercise("8.16", """
    Define a CTE `recent` containing orders with `order_date >= '2025-01-01'`. Then count those orders **per status**:
    return `status` and `orders` (the count).""", tip="Start with WITH recent AS (...), then SELECT from recent."),
    exercise("8.17", """
    Using a CTE that counts orders per customer, list the `customer_id` and `n` (the count) of customers whose number of orders is **above the average
    number of orders per (ordering) customer**."""),
    # --- 7 multiple
    md("""
    ## 7. Several CTEs in one query

    You can define **more than one** CTE after a single `WITH`. Separate them with commas, and write `WITH` only once.
    A later CTE may use an earlier one, so you can build an answer in small, named steps.

    ```sql
    WITH step_one AS (SELECT ...),
         step_two AS (SELECT ... FROM step_one ...)
    SELECT ... FROM step_two;
    ```

    Think of an assembly line: each station (CTE) takes what the previous one produced and adds something.

    **Example:** which departments pay more on average than the company as a whole? Step 1: average per department.
    Step 2: the company-wide average. Final query: compare.
    """),
    example("""
    WITH dept AS (
        SELECT department, AVG(salary) AS avg_salary
        FROM employees
        GROUP BY department
    ),
    company AS (
        SELECT AVG(salary) AS avg_salary
        FROM employees
    )
    SELECT department, ROUND(avg_salary) AS avg_salary
    FROM dept
    WHERE avg_salary > (SELECT avg_salary FROM company)
    """),
    md("""
    **What to notice:** each CTE does one small job and has a name that says which. Notice the comma between the two CTEs and no comma before the final `SELECT`.
    (`AVG` ignores NULL salaries, e.g. interns.)
    """),
    exercise("8.18", """
    Using **two CTEs** (one with the average salary per `department`, one with the company-wide average salary), list the `department` and `avg_salary`
    of departments whose average is **above the company average**.""", tip="Name the columns avg_salary in the result. Separate the CTEs with a comma."),
    exercise("8.19", """
    Find the best-rated product among those with **at least 5 reviews**. First CTE: `product_id`, `avg_rating` and number of reviews `n` per product.
    Second CTE: the highest `avg_rating` among products with `n >= 5`. Return `product_id` and `avg_rating` of the product(s) that reach it.""",
             tip="The second CTE can read from the first."),
    # --- 8 CTE vs subquery
    md("""
    ## 8. CTE or subquery: which one?

    A CTE and a subquery in `FROM` give the **same result**. The difference is style:

    | | Subquery | CTE (`WITH`) |
    |---|---|---|
    | Where it is written | inside the query, where it is used | at the top, with a name |
    | Reuse in the same query | copy it each time | refer to its name again |
    | Readability | fine for short, one-off pieces | better for several steps |
    | Needs a name | only in `FROM` | always |

    A rule of thumb: use a **small subquery** for a quick one-off value or list; use a **CTE** when the inner query is long,
    is used twice, or the query has several steps. If you are unsure, write it as a CTE: readers (including future you) will thank you.

    **Example:** the same question answered both ways: customers with 8 or more orders.
    """),
    example("""
    SELECT customer_id, n
    FROM (SELECT customer_id, COUNT(*) AS n
          FROM orders
          GROUP BY customer_id)
    WHERE n >= 8
    ORDER BY customer_id
    """),
    example("""
    WITH order_counts AS (
        SELECT customer_id, COUNT(*) AS n
        FROM orders
        GROUP BY customer_id
    )
    SELECT customer_id, n
    FROM order_counts
    WHERE n >= 8
    ORDER BY customer_id
    """),
    md("""
    **What to notice:** identical output. The CTE version reads top to bottom: first *what is being counted*, then *what we do with it*.
    """),
    exercise("8.20", "Rewrite the first query above as a CTE: list `customer_id` and `n` for customers with **8 or more orders**, using `WITH`."),
    exercise("8.21", """
    Rewrite the correlated "above the average of its own category" idea (exercise 8.13) with a **CTE**: one CTE holds the average price per
    `category_id` (as `avg_price`); then list the `name` and `price` of products whose price is above their own category's `avg_price`.""",
             tip="The final query can still use a subquery that looks up the matching category in the CTE."),
    md("""
    ## Recap

    * A **subquery** is a `SELECT` in parentheses inside another query.
    * **Scalar** subquery: returns one value; use it in `WHERE price > (SELECT AVG(price) ...)` or in the `SELECT` list.
    * **`IN (subquery)`**: matches against a list of values the inner query produces.
    * **`EXISTS` / `NOT EXISTS`**: "is there at least one matching row?"; ideal for "has / has no ...".
    * **Subquery in `FROM`**: a temporary table you can aggregate again.
    * **Correlated** subquery: refers to the outer row, so it is evaluated per row.
    * **CTE** (`WITH name AS (...)`): a named, reusable step; use commas for several CTEs.
    * Joins (chapter 10) are an alternative for many of these questions; use whichever reads more clearly.

    **Common mistakes**
    * A scalar subquery that returns more than one row or column (you get a surprising value or an error). Use `IN` for lists.
    * `NOT IN` with a list containing `NULL`: no rows come back. Prefer `NOT EXISTS` or filter out the NULLs.
    * Forgetting the alias or the `AS` name for a calculated column in a `FROM` subquery, then not being able to refer to it.
    * Inside a correlated subquery, forgetting to link to the outer row (`o.customer_id = c.id`), which turns "per customer" into "anywhere".
    * Writing `WITH` twice or forgetting the comma between CTEs.

    Next up: **Chapter 9 · Normalization**: how to design tables so data is stored once and stays consistent.
    """),
]
