from nbspec import example, exercise, md

CELLS = [
    md("""
    # Chapter 6 · Structuring

    A query without instructions about order returns rows in whatever order the database finds them.
    In this chapter you learn to **sort** results, to **cut them down** to the first few rows, and to **page**
    through long results. You also learn to give result columns friendlier names.

    **In this chapter**
    1. `ORDER BY`: sorting, ascending and descending
    2. Sorting by several columns
    3. Sorting and `NULL`
    4. `LIMIT`: top-N queries
    5. `OFFSET` and pagination
    6. Organizing a result set: column aliases with `AS`

    Everything here only reads data, so you can experiment freely.
    """),
    # --- 1 ---
    md("""
    ## 1. ORDER BY: ascending and descending

    Think of a list of names on a sheet of paper. `ORDER BY` is you re-writing that list in a sensible order.
    Without it, the order of rows is **not guaranteed**: it may look sorted today and different tomorrow.
    If order matters to you, always say so.

    ```sql
    SELECT column1, column2
    FROM   table_name
    ORDER BY column1 ASC;     -- ASC = smallest first (the default)
    ORDER BY column1 DESC;    -- DESC = biggest first
    ```

    * Numbers sort by value, text sorts alphabetically, and dates stored as `'YYYY-MM-DD'` text sort by time.
    * `ORDER BY` comes **after** `FROM` and `WHERE`, and is nearly always the last clause (apart from `LIMIT`).

    **Example:** products from most to least expensive.
    """),
    example("SELECT name, price FROM products ORDER BY price DESC"),
    md("""
    **What to notice:** the prices go down the page. Many products share a price, and within a tie the order
    is arbitrary. The next section fixes that.
    """),
    exercise("6.1", "List the `name` and `price` of every product, **sorted alphabetically by name**."),
    exercise("6.2", "List `id`, `name` and `price` of every product, **most expensive first**. Products with the same price should come in order of `id`."),
    # --- 2 ---
    md("""
    ## 2. Sorting by several columns

    When two rows tie on the first column, you can name a second column to decide between them, then a third, and so on.
    It works like a phone book: sort by last name, and for the same last name, by first name.

    ```sql
    ORDER BY column1 ASC, column2 DESC, column3
    ```

    Each column gets its **own** direction. A column without `ASC` or `DESC` is ascending.

    A good habit: end your `ORDER BY` with a unique column such as `id`. Then the order is always fully determined
    (a **tie-breaker**).

    **Example:** products grouped by category, and the priciest first inside each category.
    """),
    example("SELECT category_id, name, price FROM products ORDER BY category_id, price DESC, name"),
    md("""
    **What to notice:** `category_id` goes 1, 1, 1, ... then 2, ... and within each category the price falls.
    Rows with the same category *and* price are put in order by `name`.
    """),
    exercise("6.3", "List `name`, `city` and `country` of every customer, sorted by `country`, then `city`, then `name` (all ascending)."),
    exercise("6.4", "List `id`, `name`, `category_id` and `price` of every product. Sort by `category_id` (ascending), then **price descending**, then `id`."),
    # --- 3 ---
    md("""
    ## 3. Sorting and NULL

    `NULL` means "no value". When you sort, SQL has to put those rows *somewhere*. **SQLite treats NULL as smaller than every
    other value**, so NULLs come **first** in `ASC` order and **last** in `DESC` order. (Other databases may do the opposite.)

    If you want NULLs at the end of an ascending list, sort first by whether the value is missing:

    ```sql
    ORDER BY salary IS NULL, salary
    ```

    `salary IS NULL` is `0` (false) for real salaries and `1` (true) for NULL, so rows with a salary come first,
    and then `salary` sorts them normally.

    **Example:** employees by salary, plain ascending. Look at the very top.
    """),
    example("SELECT id, name, salary FROM employees ORDER BY salary, id LIMIT 5"),
    md("""
    **What to notice:** the intern without a salary (`None`/NULL) is first, which is rarely what a human wants.
    Here is the version that pushes NULLs to the end:
    """),
    example("SELECT id, name, salary FROM employees ORDER BY salary IS NULL, salary, id LIMIT 5"),
    exercise("6.5", "List `id`, `name` and `salary` of every employee, **lowest salary first, with employees that have no salary at the very end**. Break ties by `id`."),
    exercise("6.6", "List `id`, `name` and `phone` of every customer, sorted by `phone` **descending**, then by `id`.",
             tip="Where do the customers without a phone end up in descending order?"),
    # --- 4 ---
    md("""
    ## 4. LIMIT: top-N queries

    `LIMIT n` keeps only the first `n` rows of the result. Combined with `ORDER BY` it answers questions such as
    "the 5 cheapest products" or "the newest order": sort so the rows you want come first, then cut.

    ```sql
    SELECT ...
    FROM   ...
    ORDER BY ...
    LIMIT 5;
    ```

    `LIMIT` is always the **last** clause. Without `ORDER BY` it just returns *some* rows, so use them together.

    **Example:** the three most expensive products (ties broken by `id`).
    """),
    example("SELECT id, name, price FROM products ORDER BY price DESC, id LIMIT 3"),
    md("""
    **What to notice:** exactly three rows. Without the `id` tie-breaker, several products share the top price
    and it would be arbitrary which ones are shown.
    """),
    exercise("6.7", "Show the **5 cheapest products** (`id`, `name`, `price`). Break price ties by `id`."),
    exercise("6.8", "Show the **3 products with the most stock** (`id`, `name`, `stock`), ignoring discontinued products (`discontinued = 1`). Break ties by `id`."),
    exercise("6.9", "Show the **most recent order** (`id`, `order_date`). If several orders share the latest date, take the one with the highest `id`."),
    # --- 5 ---
    md("""
    ## 5. OFFSET and pagination

    Websites show long lists a page at a time. `OFFSET k` **skips** the first `k` rows, and `LIMIT n` then takes `n`:

    ```sql
    ... ORDER BY ... LIMIT page_size OFFSET (page_number - 1) * page_size;
    ```

    Page 1 of 10 rows: `LIMIT 10 OFFSET 0`. Page 2: `LIMIT 10 OFFSET 10`. Page 3: `LIMIT 10 OFFSET 20`.
    Like turning pages in a book, you skip the pages before.

    Pagination only works if the order is **stable**, so always include a unique tie-breaker in `ORDER BY`. Otherwise
    a row could appear on two pages or on none.

    **Example:** page 2 of the customer list, 10 customers per page.
    """),
    example("SELECT id, name FROM customers ORDER BY name, id LIMIT 10 OFFSET 10"),
    md("""
    **What to notice:** these are customers number 11 to 20 of the alphabetical list.
    """),
    exercise("6.10", "Customers, sorted by `name`, 10 per page. Show **page 3** (`id`, `name`)."),
    exercise("6.11", "Orders, newest first (`order_date` descending, then `id` descending), 15 per page. Show **page 2** with `id`, `order_date`, `status`."),
    # --- 6 ---
    md("""
    ## 6. Organizing a result set: column aliases

    You can rename a column in the *output* with `AS`. This is called an **alias**. It is handy for calculated
    columns (which otherwise get ugly names like `price * stock`) and for clearer headings.

    ```sql
    SELECT price * stock AS stock_value
    FROM   products
    ORDER BY stock_value DESC;
    ```

    An alias lives only in the result; the table is unchanged. You can use an alias in `ORDER BY`. (In `WHERE` you cannot, because
    filtering happens before the names are given.) If the alias has a space, put it in double quotes.

    **Example:** the five products with the most money tied up in stock.
    """),
    example("""
    SELECT name, price * stock AS stock_value
    FROM products
    ORDER BY stock_value DESC, id
    LIMIT 5
    """),
    md("""
    **What to notice:** the heading is `stock_value`, and the sort uses that new name.
    """),
    exercise("6.12", "Show each product's `name` and `price * stock` renamed `stock_value`. Keep the **5 highest** `stock_value`, ties by `id`."),
    exercise("6.13", "For customers from the **UK** (`country = 'UK'`), show `name` as `customer` and `city` as `town`, sorted by `town` then `customer`."),
    md("""
    ## Recap

    * `ORDER BY col [ASC|DESC], col2 ...` sorts; without it the order is not guaranteed.
    * SQLite sorts `NULL` **first** in ascending order. Use `ORDER BY col IS NULL, col` to move them last.
    * `LIMIT n` keeps the first `n` rows; with `ORDER BY` it gives top-N results.
    * `LIMIT n OFFSET k` skips `k` rows; page `p` uses `OFFSET (p - 1) * n`.
    * `AS` gives output columns a clear name, and you can sort by it.

    **Common mistakes**
    * Using `LIMIT` without `ORDER BY` and expecting "the top" rows.
    * Forgetting a tie-breaker, so pages overlap or the result changes between runs.
    * Writing `ORDER BY` before `WHERE`, or putting `LIMIT` before `ORDER BY`. The order is `WHERE`, `ORDER BY`, `LIMIT`.
    * Forgetting that `DESC` only applies to the column right before it: `ORDER BY a, b DESC` sorts `a` ascending.

    Next up: **Chapter 7 · Aggregations**, where many rows collapse into totals and averages.
    """),
]
