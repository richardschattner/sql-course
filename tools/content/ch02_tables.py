from nbspec import code, example, exercise, md

CELLS = [
    md("""
    # Chapter 2 · Tables

    In chapter 1 you only *read* from a database. Now you will **build** one. Tables are the foundation of
    everything else: before you can store, change or query data, you need a table to put it in.

    **In this chapter**
    1. Creating tables (`CREATE TABLE`, `DROP TABLE`)
    2. Data types
    3. Schema design basics (and `ALTER TABLE`)

    **Where you work.** Creating tables changes the database, and we do not want to break the course database.
    So in this chapter the examples run on a **sandbox**: a private, throw-away copy of the database that
    lives in memory. The cell below creates it as `sb`. Re-run that cell any time to start again from a clean copy.
    The exercises are graded on their own fresh copies, so you never have to worry about leftovers.

    In exercise cells you write **several statements** if you need them (end each with `;`).
    """),
    code("sb = Sandbox()"),
    # --- 1 ---------------------------------------------------------------------------
    md("""
    ## 1. Creating tables

    A **table** is a grid: each **column** is one kind of fact, and each **row** is one thing you store.
    Think of a blank spreadsheet sheet where you first write the column headings and then fill in rows.
    `CREATE TABLE` writes the headings: you give the table a name, and for each column a name and a data type.

    ```sql
    CREATE TABLE table_name (
        column1  TYPE,
        column2  TYPE,
        column3  TYPE
    );
    ```

    * Separate columns with commas (but no comma after the last one).
    * A new table is empty. Rows are added later with `INSERT INTO table_name VALUES (...)`
      (chapter 4 covers this properly).
    * `DROP TABLE table_name;` deletes a table and **all its rows**. There is no undo, so be careful.
    * Trying to create a table that already exists is an error. `CREATE TABLE IF NOT EXISTS ...` skips it
      quietly instead, and `DROP TABLE IF EXISTS ...` does not complain if the table is missing.

    **Example:** create a small `pets` table, add two rows, and look at it.
    """),
    code("""
    sb.run(\"\"\"
    CREATE TABLE pets (
        id      INTEGER,
        name    TEXT,
        species TEXT,
        age     INTEGER
    );
    INSERT INTO pets VALUES (1, 'Mimi', 'cat', 4), (2, 'Rex', 'dog', 7);
    \"\"\")
    sb.q("SELECT * FROM pets")
    """),
    md("""
    **What to notice:** the table did not exist a moment ago, and now it has exactly the columns we declared.
    The values you insert must come in the same order as the columns.
    """),
    exercise("2.1", """
        Create a table called `suppliers` with three columns: `id` (`INTEGER`), `name` (`TEXT`) and
        `country` (`TEXT`).
        """),
    exercise("2.2", """
        Create a table `coupons` with the columns `code` (`TEXT`), `discount` (`REAL`, a fraction such as `0.10`)
        and `active` (`INTEGER`). Then insert **one row**: code `'WELCOME10'`, discount `0.10`, active `1`.
        """),
    exercise("2.3", """
        A table called `scratch` was left over from an experiment (it already exists in this exercise).
        Delete it. Make sure the real tables such as `customers` stay untouched.
        """,
             tip="Use DROP TABLE. Only the scratch table should disappear."),
    # --- 2 ---------------------------------------------------------------------------
    md("""
    ## 2. Data types

    Every column has a **data type** that says what kind of value it holds. SQLite has five main ones:

    | Type | Holds | Example |
    |---|---|---|
    | `INTEGER` | whole numbers | `42`, `-7` |
    | `REAL` | numbers with decimals | `19.99` |
    | `TEXT` | text | `'Leeds'` |
    | `BLOB` | raw bytes (images, files) | rarely used by hand |
    | `NULL` | "no value" (not a type of column, but a value any column can hold) | `NULL` |

    SQLite has **no separate date or boolean type**. The convention is:

    * **Dates** are stored as `TEXT` in ISO format, `'2025-03-14'` (year first, so they also sort correctly).
    * **True/false** is stored as `INTEGER` `1` or `0` (our `products.discontinued` column does this).

    Pick the type that matches how you will use the value. Phone numbers and postcodes are `TEXT`,
    not numbers: you never add them up, and a leading zero must survive.

    > **SQLite quirk:** the declared type is more of a strong hint than a strict rule. SQLite will happily store
    > the text `'hello'` in an `INTEGER` column. Other databases are stricter. The function `typeof(value)`
    > tells you what SQLite really stored. If you insert a whole number into a `REAL` column, it is stored as a decimal.

    **Example:** the real type of each value in a few products.
    """),
    example("""
    SELECT name, typeof(name) AS name_type,
           price, typeof(price) AS price_type,
           stock, typeof(stock) AS stock_type,
           description, typeof(description) AS description_type
    FROM products
    LIMIT 5
    """),
    md("""
    **What to notice:** names are `text`, prices `real`, stock `integer`. Some descriptions are `null`: a missing
    value has its own type, and it is not the same as an empty string.
    """),
    exercise("2.4", """
        Create a table `payments` for money received. Columns: `id` (`INTEGER`), `order_id` (`INTEGER`),
        `amount` (`REAL`), `paid_on` (`TEXT`, it will hold a date) and `method` (`TEXT`).
        Use exactly these names and types.
        """),
    exercise("2.5", """
        For every product return its `id` and the **type SQLite stores** in its `description` column
        (`text` or `null`). Name the second column `description_type`.
        """,
             tip="typeof(column) gives the stored type; use AS to name it."),
    exercise("2.6", """
        Create a table `daily_sales` with `day` (`TEXT`) and `total` (`REAL`), and insert one row for
        the day `'2025-01-15'` with a total of `120` (write it as a whole number).
        Because `total` is declared with the right type, SQLite will store it as a decimal.
        """,
             tip="Pick the column types so that the day is text and the total is a decimal number."),
    # --- 3 ---------------------------------------------------------------------------
    md("""
    ## 3. Schema design basics

    The **schema** is the overall design: which tables exist, which columns they have, and how they relate.
    A few simple habits give a good schema:

    * **One table per kind of thing**: customers, products, orders. Not one giant sheet with everything.
    * **One fact per column**: store `city` and `country` separately, not `'Leeds, UK'` in one column.
    * **Don't repeat yourself**: an order refers to a customer by `customer_id` instead of copying the
      customer's name and address into every order. If the customer moves, you change one row.
    * **Plural table names, lowercase `snake_case` column names**: `order_items`, `signup_date`.
    * **Give each table an `id` column** that identifies each row (chapter 3 makes this a proper primary key).

    Plans change, so you can adjust a table afterwards with `ALTER TABLE`:

    ```sql
    ALTER TABLE pets ADD COLUMN owner_email TEXT;   -- new column; existing rows get NULL
    ALTER TABLE pets RENAME TO animals;             -- rename the table
    ```

    **Example:** add a column to the `pets` table from earlier. The existing rows have nothing to put in it yet.
    """),
    code("""
    sb.run("ALTER TABLE pets ADD COLUMN owner_email TEXT")
    sb.q("SELECT * FROM pets")
    """),
    md("""
    **What to notice:** the old rows are still there, and the new column is `NULL` (shown as `None`) for both.
    """),
    exercise("2.7", """
        Design a tiny library. Create two tables:

        * `authors` with `id` (`INTEGER`) and `name` (`TEXT`);
        * `books` with `id` (`INTEGER`), `title` (`TEXT`), `published_year` (`INTEGER`) and
          `author_id` (`INTEGER`), which will hold the `id` of the book's author.

        Do **not** store the author's name inside `books`.
        """),
    exercise("2.8", """
        The table `suppliers` already exists here with the columns `id` and `name`, and it holds two rows.
        Add a new column `email` (`TEXT`) to it without losing the rows.
        """,
             tip="ALTER TABLE ... ADD COLUMN ..."),
    exercise("2.9", """
        The table `suppliers` already exists here (as in the last exercise). The business now calls them
        vendors: rename the table to `vendors`. The rows must survive.
        """),
    md("""
    ## Recap

    * `CREATE TABLE name (column TYPE, ...)` builds a table; `DROP TABLE` deletes it with all its rows;
      `ALTER TABLE` changes an existing one (`ADD COLUMN`, `RENAME TO`).
    * The main types are `INTEGER`, `REAL`, `TEXT` and `BLOB`. Dates are ISO `TEXT`, booleans are `0`/`1`.
    * SQLite is relaxed about types; `typeof(x)` shows what is really stored.
    * Good schemas have one table per kind of thing, one fact per column, and no copied data (use ids instead).

    **Common mistakes**
    * A trailing comma after the last column, or a missing comma between two columns.
    * Creating a table that already exists (`table ... already exists`). Use `IF NOT EXISTS` or drop it first.
    * Storing phone numbers or postcodes as numbers: leading zeros disappear.
    * Squeezing several facts into one column (`'Leeds, UK'`), which makes searching painful later.
    * `DROP TABLE` on the wrong table: there is no undo.

    Next up: **Chapter 3 · Constraints**, the rules that stop bad data from getting into your tables.
    """),
]
