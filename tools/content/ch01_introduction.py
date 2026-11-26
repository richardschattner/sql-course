from nbspec import example, exercise, md

CELLS = [
    md("""
    # Chapter 1 · Introduction

    Welcome! In this chapter you will learn **what SQL is**, what a **relational database** looks like,
    and how to find your way around one. Nothing here is hard, and every later chapter builds on it.

    **In this chapter**
    1. What SQL is
    2. Relational databases
    3. Database fundamentals: finding out what is inside a database

    **How the notebooks work.** Each concept has a short explanation, one worked example that runs
    against the course database (`playground.db`), and a few exercises. Write your answer in the exercise
    cell, then run the cell below it: it tells you ✅ if you got it right, or ❌ with a hint if not.
    You can run **Run All** at any time; unsolved exercises just show ⬜.

    The database is a small **online store**: customers, products, orders, reviews, and company staff.
    It is created for you the first time you run a notebook.
    """),
    # --- 1. What SQL is --------------------------------------------------------------
    md("""
    ## 1. What is SQL?

    **SQL** (Structured Query Language, often said "sequel") is the language you use to talk to a database.
    You do not tell the database *how* to find your data. You describe *what* you want, and the database
    works out the rest.

    Think of a database as a very organised spreadsheet workbook, and SQL as the way you ask it questions:
    "Show me all products under 10 pounds", "How many orders did we get last month?"

    Every SQL statement is a **query** (a question) or a **command** (a change). The most common one is `SELECT`,
    which reads data:

    ```sql
    SELECT column1, column2
    FROM   table_name;
    ```

    * `SELECT` says *which columns* you want. `*` means "all of them".
    * `FROM` says *which table* to read.
    * Keywords such as `SELECT` are not case-sensitive, but writing them in capitals makes queries easier to read.

    > SQL is a standard, but each database adds its own small differences ("dialects"). Here we use **SQLite**,
    > a lightweight database that lives in a single file. Almost everything you learn works in other databases too.

    **Example:** every column of the `categories` table.
    """),
    example("SELECT * FROM categories"),
    md("""
    **What to notice:** the result is a table. Each row is one category and each column is one fact about it.

    A second form picks only the columns you name, in the order you write them:
    """),
    example("SELECT name, price FROM products LIMIT 5"),
    md("""
    `LIMIT 5` just stops after five rows so the output stays short (more on that in chapter 6).
    """),
    exercise("1.1", "Select **all columns** of the `categories` table."),
    exercise("1.2", "Select only the `name` and `price` of **every product**."),
    # --- 2. Relational databases -----------------------------------------------------
    md("""
    ## 2. Relational databases

    A **relational database** stores data in **tables**. A table has:

    * **columns**: the kinds of facts you store (`name`, `email`, `city`). Every row has the same columns.
    * **rows**: one item per row (one customer, one order, one product).

    The word *relational* means tables are **linked to each other**. Instead of repeating a customer's details
    on every order they place, each order stores just the customer's `id`. That id points to a row in the
    `customers` table. It is like writing "see sheet *Customers*, row 17" instead of copying the whole row.

    ```
    customers                    orders
    id | name  | city            id | customer_id | order_date
    ---+-------+--------         ---+-------------+-----------
    17 | Ava S | Leeds           91 |     17      | 2024-03-02   <- belongs to Ava
                                  92 |     17      | 2024-04-11   <- belongs to Ava
    ```

    Linking tables this way avoids copying data and keeps it consistent. You will build and query these links in the
    chapters on constraints, normalization and joins.

    **Example:** the first few rows of the `orders` table. Look at the `customer_id` column: it is a reference
    to a customer.
    """),
    example("SELECT id, customer_id, order_date, status FROM orders LIMIT 5"),
    md("""
    **What to notice:** you see a `customer_id` number, not a name. To get the name you would look the customer up in the
    `customers` table. Chapter 10 (Joins) shows how SQL does that for you.

    *Counting rows* is a handy way to get a feel for a table. `COUNT(*)` returns how many rows there are
    (we cover it properly in chapter 7):

    ```sql
    SELECT COUNT(*) FROM customers;
    ```
    """),
    exercise("1.3", "How many rows are in the `orders` table? Return a single number.",
             tip="Use COUNT(*), as in the example just above."),
    exercise("1.4", "Select the `id`, `customer_id` and `order_date` of **every order**."),
    # --- 3. Database fundamentals ----------------------------------------------------
    md("""
    ## 3. Database fundamentals: what is in this database?

    Before you query an unfamiliar database you need a map: which tables exist, and which columns do they have?
    A database describes itself, and you can ask it with SQL too.

    * In SQLite, a special table called **`sqlite_master`** lists every table, view and index.
    * The function **`pragma_table_info('table_name')`** lists the columns of one table, with their **data type**
      (what kind of value the column holds: whole number, text, ...) and whether the column is the **primary key**
      (`pk = 1`), the column that uniquely identifies each row.

    **Example:** the tables in our database.
    """),
    example("SELECT name, type FROM sqlite_master WHERE type = 'table' ORDER BY name"),
    md("""
    And the columns of the `products` table:
    """),
    example("SELECT name, type, \"notnull\", pk FROM pragma_table_info('products')"),
    md("""
    **What to notice:** every table has an `id` column marked `pk = 1`. That is the table's primary key,
    which gives each row a unique identity (more in chapter 3). `notnull = 1` means the column must always have a value.

    `WHERE type = 'table'` keeps only some rows. It is the first taste of filtering, which is the whole topic of chapter 5.
    """),
    exercise("1.5", "List the **names of all tables** in the database, using `sqlite_master`. Only rows whose `type` is `'table'`.",
             tip="Only the name column is wanted."),
    exercise("1.6", "List the **column names** of the `customers` table using `pragma_table_info`."),
    md("""
    ## Recap

    * **SQL** is the language for asking a database for data (`SELECT ... FROM ...`) and for changing it.
    * A **relational database** keeps data in **tables** (rows and columns) that point to each other through ids.
    * A database can describe itself: `sqlite_master` lists the tables and `pragma_table_info(...)` lists a table's columns.

    **Common mistakes**
    * Forgetting `FROM`: `SELECT name` alone does not say where `name` lives.
    * Misspelling a table or column name: SQLite then reports `no such table` or `no such column`.

    Next up: **Chapter 2 · Tables**, where you build your own.
    """),
]
