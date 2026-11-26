from nbspec import code, example, exercise, md

CELLS = [
    md("""
    # Chapter 11 · Performance

    A query that returns the right answer is only half the job. On a small table every query feels instant, but real
    systems have millions of rows, and a careless query can take seconds or minutes. This chapter is a practical,
    plain-language tour of why queries get slow and the handful of habits that keep them fast.

    **In this chapter**
    1. Reading a query plan: `SCAN` vs `SEARCH`
    2. Indexes: `CREATE INDEX`, before and after
    3. When indexes help, and what they cost
    4. Composite indexes
    5. Habits that keep queries cheap: name your columns, filter early, use `LIMIT`
    6. Don't hide indexed columns inside functions
    7. The N+1 query pattern vs one join

    **Safe to experiment.** This chapter changes the database structure (it adds indexes), so it works on a
    **Sandbox**: a throw-away copy of the database that lives in memory. Your real `playground.db` is never touched.
    Run `sb = Sandbox()` again any time to start from a clean copy.

    **About timings.** Time depends on your computer, so the numbers you see are for illustration only. The exercises
    never grade on speed; they check *what you built* (an index exists, the plan changed from SCAN to SEARCH).
    """),
    code("""
    sb = Sandbox()
    sb.q("SELECT COUNT(*) AS rows_in_big_events FROM big_events")
    """),
    md("""
    The table `big_events` holds **200,000** generated rows (`user_id`, `event_type`, `created_at`, `value`).
    It is our test bench for the rest of the chapter.
    """),
    # --- 1. Query plan -----------------------------------------------------------------
    md("""
    ## 1. Reading a query plan: `SCAN` vs `SEARCH`

    Before running a query, SQLite decides *how* it will find the rows. You can ask it to describe that decision:

    ```sql
    EXPLAIN QUERY PLAN
    SELECT * FROM big_events WHERE user_id = 42;
    ```

    The answer is a short sentence per table. Two words matter most:

    * **`SCAN table`**: SQLite reads **every row** and checks each one. Like finding a name by reading a whole phone book from page one.
    * **`SEARCH table USING ...`**: SQLite jumps **straight to the matching rows**. Like opening the phone book at the right letter.

    `SCAN` on a tiny table is fine. `SCAN` on a big table you query often is the classic reason for slowness.
    Note that `WHERE id = 42` already gives a `SEARCH`: the primary key is always looked up quickly.

    **Example:** the plan for a filter on `user_id` (no index yet), and for a filter on the primary key.
    """),
    code("""
    print("Filter on user_id:")
    sb.plan("SELECT * FROM big_events WHERE user_id = 42")
    print("Filter on the primary key id:")
    sb.plan("SELECT * FROM big_events WHERE id = 42")
    """),
    md("""
    **What to notice:** the first plan says `SCAN big_events` (every one of the 200,000 rows is looked at), the second
    says `SEARCH ... USING INTEGER PRIMARY KEY`.

    In the exercise below, the plan is just another query: put `EXPLAIN QUERY PLAN` in front of a `SELECT` and the result comes back as rows.
    """),
    exercise("11.1", """
    Ask SQLite for the query plan of `SELECT * FROM big_events WHERE user_id = 42`.
    (Start your statement with `EXPLAIN QUERY PLAN`.)
    """, tip="The result has a `detail` column that should say SCAN, because there is no index on user_id yet."),
    # --- 2. Indexes ------------------------------------------------------------------
    md("""
    ## 2. Indexes: `CREATE INDEX`

    An **index** is a separate, sorted lookup list that the database keeps for one or more columns. It works like
    the index at the back of a book: instead of reading every page to find "photosynthesis", you look it up in the
    sorted list and it tells you the pages.

    ```sql
    CREATE INDEX idx_events_user ON big_events (user_id);
    ```

    * The name is up to you (`idx_<table>_<column>` is a common habit).
    * After that, you do **not** change your queries. SQLite notices the index and uses it automatically when it helps.
    * `CREATE INDEX IF NOT EXISTS ...` avoids an error if it is already there, and `DROP INDEX name` removes it.

    **Example:** time the query, create the index, then look at the plan and time again.
    """),
    code("""
    query = "SELECT * FROM big_events WHERE user_id = 42"

    print("BEFORE the index")
    sb.plan(query)
    sb.time(query)

    sb.run("CREATE INDEX IF NOT EXISTS idx_events_user ON big_events (user_id)")

    print("AFTER the index")
    sb.plan(query)
    sb.time(query)
    """),
    md("""
    **What to notice:** the plan changed from `SCAN` to `SEARCH ... USING INDEX idx_events_user (user_id=?)`, and the time
    typically dropped from many milliseconds to a fraction of one. (The exact numbers vary by machine; the *shape* of the change is the point.)
    The query text did not change at all.
    """),
    exercise("11.2", """
    Make this query use an index instead of scanning the table:
    `SELECT * FROM big_events WHERE created_at = '2025-03-15'`.
    Write the statement that creates the right index (name it anything).
    """, tip="One CREATE INDEX statement on big_events. Which column is in the WHERE?"),
    exercise("11.3", """
    The `order_items` table has a primary key on `(order_id, product_id)`, which speeds up searches by order, but
    **not** searches by product alone. Create an index so that
    `SELECT * FROM order_items WHERE product_id = 5` uses a `SEARCH ... USING INDEX` instead of a `SCAN`.
    """, tip="Foreign key columns are not indexed automatically. This is a very common fix in real databases."),
    # --- 3. Costs --------------------------------------------------------------------
    md("""
    ## 3. When indexes help, and what they cost

    Indexes are not free, so you do not add one to every column.

    **They help when** a query looks up or filters a *small part* of a big table: a `WHERE` on a column, a join on a
    foreign key (`ON o.customer_id = c.id`), or an `ORDER BY` on a column.

    **They cost:**
    * **Slower writes.** Every `INSERT`, `UPDATE` or `DELETE` must also update every index on the table. Ten indexes means ten extra lists to keep tidy.
    * **Extra space.** An index is a second copy of some of your data.

    **They do not help much when:**
    * the table is small (reading it all is already quick),
    * the filter matches most rows anyway (e.g. `event_type` has only 6 different values, so each value matches about a sixth of the table),
    * the column is hardly ever used in `WHERE`, `JOIN` or `ORDER BY`.

    A good rule of thumb: add indexes for the columns your **frequent, selective** queries use, and leave the rest alone.
    Tables that are mostly read (like a product catalogue) can afford more indexes than tables that take constant writes (like an event log).

    **Example:** list the indexes that exist on `big_events` in the sandbox now, and see how many rows each value of a column matches.
    """),
    code("""
    sb.q("SELECT name, tbl_name FROM sqlite_master WHERE type = 'index' AND tbl_name = 'big_events'")
    """),
    code("""
    sb.q('''
    SELECT 'user_id' AS column_name, COUNT(DISTINCT user_id) AS distinct_values, COUNT(*) / COUNT(DISTINCT user_id) AS avg_rows_per_value FROM big_events
    UNION ALL
    SELECT 'event_type', COUNT(DISTINCT event_type), COUNT(*) / COUNT(DISTINCT event_type) FROM big_events
    ''')
    """),
    md("""
    **What to notice:** a lookup on `user_id` returns around 40 rows out of 200,000, so an index pays off hugely.
    A lookup on `event_type` returns tens of thousands of rows per value, so an index there would help far less.
    The fewer rows a filter keeps, the more an index is worth.
    """),
    # --- 4. Composite ----------------------------------------------------------------
    md("""
    ## 4. Composite indexes

    A **composite index** covers two or more columns in one go:

    ```sql
    CREATE INDEX idx_events_type_date ON big_events (event_type, created_at);
    ```

    Think of a phone book sorted by *surname, then first name*. It is perfect for "Smith, Anna" and for "all the Smiths",
    but useless for "everyone called Anna", because the first sort key is the surname. So **column order matters**:
    the index helps queries that filter on the *leading* column(s). Put the column you filter on with `=` most
    often first.

    A composite index is the right tool for a query that filters on two columns at once, like
    `WHERE event_type = 'purchase' AND created_at = '2025-01-15'`.

    **Example:** the plan before and after a composite index.
    """),
    code("""
    two_cols = "SELECT * FROM big_events WHERE event_type = 'purchase' AND created_at = '2025-01-15'"
    print("BEFORE"); sb.plan(two_cols); sb.time(two_cols)
    sb.run("CREATE INDEX IF NOT EXISTS idx_events_type_date ON big_events (event_type, created_at)")
    print("AFTER");  sb.plan(two_cols); sb.time(two_cols)
    """),
    md("""
    **What to notice:** the plan now mentions both columns, `(event_type=? AND created_at=?)`, so the index narrowed down
    the rows using both conditions.
    """),
    exercise("11.4", """
    Create **one composite index** on `big_events` over `user_id` and `event_type` (in that order), so that
    `SELECT * FROM big_events WHERE user_id = 42 AND event_type = 'purchase'` is answered with a `SEARCH` that uses both columns.
    """, tip="One CREATE INDEX with two columns in the parentheses."),
    # --- 5. Habits -------------------------------------------------------------------
    md("""
    ## 5. Habits that keep queries cheap

    Some of the best performance wins need no index at all, just a few good habits.

    * **Name the columns you need instead of `SELECT *`.** `*` fetches every column, including big text ones, even
      if your program ignores them. Naming columns moves less data and also makes the query robust when the table later gets new columns.
    * **Filter early.** Put conditions in `WHERE` so the database throws rows away as soon as possible, rather than
      fetching everything and filtering in your program.
    * **Use `LIMIT` when you only need a few rows.** "Show the 10 most expensive products" should not send all 60 products over the wire.
    * **Do the work in SQL.** Counting, summing and sorting are things the database is excellent at. Fetching 200,000 rows to count them in Python is wasteful when `COUNT(*)` returns one number.

    **Example:** two ways to get the five largest event values. Both are correct, but the second moves far less data.
    """),
    code("""
    heavy = "SELECT * FROM big_events"                       # everything, then sort in Python
    light = "SELECT id, user_id, value FROM big_events ORDER BY value DESC, id LIMIT 5"
    print("everything:", len(sb.q(heavy)), "rows,", len(sb.q(heavy).columns), "columns")
    print("light     :", len(sb.q(light)), "rows,", len(sb.q(light).columns), "columns")
    sb.q(light)
    """),
    md("""
    **What to notice:** the first version brings back 200,000 rows by 5 columns, the second just 5 rows by 3 columns, and the
    answer you wanted is right there.
    """),
    exercise("11.5", """
    Return the **5 events with the highest `value`**, with just the columns `id`, `user_id` and `value`.
    Sort by `value` descending, and break ties by `id` ascending. Use `LIMIT`.
    """, tip="Order matters here, so the ORDER BY needs two keys."),
    # --- 6. Functions ----------------------------------------------------------------
    md("""
    ## 6. Don't hide an indexed column inside a function

    An index stores the **raw column values**. If your `WHERE` wraps the column in a function, SQLite can no longer
    look the value up in the index, and it falls back to reading every row.

    ```sql
    -- slow: the index on created_at cannot be used, the function must run on every row
    WHERE substr(created_at, 1, 7) = '2025-03'

    -- fast: compare the bare column with a range
    WHERE created_at >= '2025-03-01' AND created_at < '2025-04-01'
    ```

    The analogy: a phone book sorted by surname does not help if you ask "everyone whose surname has 5 letters".
    The same applies to `UPPER(email) = ...`, `strftime(...)` on a date, or `price * 2 > 100` (write `price > 50` instead).
    Rule: **keep the column bare on one side of the comparison and do the calculation on the other side.**

    (Dates in this database are text like `'2025-03-15'`, so a range of text values works exactly like a range of dates.)

    **Example:** with an index on `created_at`, compare the two ways of asking for March 2025.
    """),
    code("""
    sb.run("CREATE INDEX IF NOT EXISTS idx_events_created ON big_events (created_at)")

    wrapped = "SELECT COUNT(*) FROM big_events WHERE substr(created_at, 1, 7) = '2025-03'"
    ranged  = "SELECT COUNT(*) FROM big_events WHERE created_at >= '2025-03-01' AND created_at < '2025-04-01'"

    print("function on the column:"); sb.plan(wrapped)
    print("bare column + range    :"); sb.plan(ranged)
    sb.q(ranged)
    """),
    md("""
    **What to notice:** the function version still `SCAN`s (the index is ignored even though it exists), the range version
    `SEARCH`es using the index. Both return the same count.
    """),
    exercise("11.6", """
    Count the events from **March 2025** (`created_at` from `'2025-03-01'` up to but not including `'2025-04-01'`)
    as a single number, **without calling any function on `created_at`** (no `substr`, `strftime`, `date`, `LIKE`).
    """, tip="Compare the bare column with >= and <."),
    # --- 7. N+1 ----------------------------------------------------------------------
    md("""
    ## 7. The N+1 query pattern vs one join

    A very common mistake in application code: first run **1** query to get a list, then run **N more queries**,
    one per item, to fetch related data. With 100 customers that is 101 round trips to the database.

    ```
    1 query : SELECT id, name FROM customers LIMIT 5
    N queries: for each customer -> SELECT ... FROM orders WHERE customer_id = ?
    ```

    It is like phoning a shop once to ask for the list of customers and then phoning again for each customer's orders,
    when you could ask for it all in one call. Every query has a fixed cost (parsing, sending, waiting), and N+1 pays it N+1 times.
    ORMs (chapter 4) can produce this pattern without you noticing, so it is worth recognising.

    The fix is **one join** (chapter 10) that returns everything at once.

    **Example:** the same result, first the N+1 way (5 customers means 6 queries), then with one join (1 query).
    """),
    code("""
    # N+1: one query for the customers, then one more query for each of them
    customers = q("SELECT id, name FROM customers WHERE id <= 5 ORDER BY id")
    queries_run = 1
    rows = []
    for cid, name in zip(customers["id"], customers["name"]):
        orders = q("SELECT id FROM orders WHERE customer_id = ?", (cid,))
        queries_run += 1
        rows += [(name, oid) for oid in orders["id"]]
    print("N+1 way ran", queries_run, "queries and found", len(rows), "orders")
    """),
    example("""
    SELECT c.name, o.id AS order_id
    FROM customers AS c
    JOIN orders AS o ON o.customer_id = c.id
    WHERE c.id <= 5
    ORDER BY c.id, o.id
    """),
    md("""
    **What to notice:** the join answers the same question in a single query. The gap is small with 5 customers and
    huge with 5,000. And the join benefits from an index on `orders.customer_id`, the foreign key.
    """),
    exercise("11.7", """
    Replace the N+1 loop above with **one query**: for customers with `id <= 5`, return the customer's `name`
    and the order's `id` and `order_date`, one row per order. Use a join.
    """),
    exercise("11.8", """
    Orders are often looked up by customer, and `orders.customer_id` has no index. Create one, so that
    `SELECT * FROM orders WHERE customer_id = 10` is answered with a `SEARCH ... USING INDEX`.
    """, tip="This is the same pattern as exercise 11.3, on a foreign key of another table."),
    md("""
    ## Recap

    * `EXPLAIN QUERY PLAN` shows how SQLite will run a query. **`SCAN`** reads every row; **`SEARCH ... USING INDEX`** jumps to the matching rows.
    * `CREATE INDEX name ON table (column)` builds a lookup list. Queries need no change to benefit.
    * Indexes **cost** extra space and make every write slower, so index the columns that frequent, selective queries use (WHERE, JOIN on foreign keys, ORDER BY), not everything.
    * A **composite index** `(a, b)` helps queries that filter on `a` (and on `a` and `b`); the column order matters.
    * Name your columns instead of `SELECT *`, filter in `WHERE`, and `LIMIT` when you only need a few rows.
    * Do not wrap an indexed column in a function inside `WHERE`; compare the bare column and move the calculation to the other side.
    * Avoid **N+1**: fetch related rows with one join instead of one query per row.

    **Common mistakes**
    * Indexing every column "just in case": writes slow down and space grows, for little gain.
    * Expecting an index to help a filter that matches most of the table (low-variety columns like a status flag).
    * Forgetting that foreign key columns are not indexed automatically.
    * `WHERE LOWER(email) = ...` or `WHERE strftime(...) = ...` on an indexed column, which switches the index off.
    * Leading wildcards: `LIKE '%son'` cannot use an index the way `LIKE 'Smi%'` can.
    * Judging performance on a tiny table. Everything is fast with 60 rows; test with realistic amounts of data.
    * Trusting a single timing. Look at the query plan first; timings are noisy.

    ---

    ### 🎉 You finished the course!

    You started with "what is a table?" and have worked your way through creating tables and constraints, changing data,
    filtering, sorting, aggregating, subqueries and CTEs, normalising a messy design, joining tables together, and
    making queries fast. That is a solid, practical foundation in SQL.

    Where to go next: build a small project of your own (a library, a budget tracker, a gym log), design its tables on paper first,
    and write the queries you actually need. Revisit any chapter whenever a concept feels fuzzy, since the sandbox and the
    playground database are yours to break and rebuild. Well done!
    """),
]
