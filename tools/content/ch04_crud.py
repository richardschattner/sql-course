from nbspec import code, example, exercise, md, sandbox

CELLS = [
    md("""
    # Chapter 4 · CRUD

    So far you have mostly *read* data. Real applications also **create**, **change** and **remove** it.
    Those four jobs are known as **CRUD**: **C**reate, **R**ead, **U**pdate, **D**elete. Each has one SQL statement:

    | CRUD   | SQL statement |
    |--------|---------------|
    | Create | `INSERT`      |
    | Read   | `SELECT`      |
    | Update | `UPDATE`      |
    | Delete | `DELETE`      |

    **In this chapter**
    1. `INSERT`: adding rows
    2. `SELECT`: reading rows (columns, expressions, aliases)
    3. `UPDATE`: changing rows
    4. `DELETE`: removing rows
    5. A first look at ORMs (doing CRUD from Python without writing SQL by hand)

    **Safe to experiment.** Statements that change data run in a **Sandbox**: a throw-away copy of the database kept
    in memory. Your real `playground.db` is never modified, and you can start over at any time with `sb.reset()`.
    The exercises are checked on their own fresh copy, so earlier experiments never affect them.
    """),
    sandbox("sb = Sandbox()   # a private, writable copy of the database"),
    # --- 1. INSERT ---------------------------------------------------------------
    md("""
    ## 1. INSERT: adding rows

    `INSERT` adds one or more new rows to a table. Think of it as writing a new line at the bottom of a spreadsheet.

    ```sql
    INSERT INTO table_name (column1, column2)
    VALUES (value1, value2);
    ```

    * List the **columns** you are filling in, then the **values** in the same order.
    * Text goes in single quotes (`'Garden'`), numbers do not. `NULL` means "no value".
    * Columns you leave out get their **default** (or `NULL` if they have none). In `products`, `stock` defaults to
      `0` and `description` to `NULL`.
    * You can add several rows at once by separating value lists with commas.
    * You do not have to supply an `id`: SQLite hands out the next free number for you.
    * Adding `RETURNING *` at the end gives back the rows that were just created, including their new `id`.

    **Example:** add a new category and ask for the row back.
    """),
    sandbox("""
    sb.q(\"\"\"
    INSERT INTO categories (name)
    VALUES ('Garden')
    RETURNING *
    \"\"\")
    """),
    md("""
    **What to notice:** we never gave an `id`, yet the new row has one (the next free number). `RETURNING` is a handy way to learn it.

    Several rows in one statement, then a look at the result:
    """),
    sandbox("""
    sb.run("INSERT INTO tags (name) VALUES ('handmade'), ('vegan'), ('limited')")
    sb.q("SELECT * FROM tags")
    """),
    exercise("4.1", "Insert a new category named `Garden` into `categories`."),
    exercise("4.2", "Insert **two** tags in a single statement: `handmade` and `vegan`."),
    exercise("4.3", """
    Insert a new product into `products`: name `Desk Organiser`, `category_id` 3 (Home), `price` 12.5 and `stock` 40.
    Leave `description` and `discontinued` out so they take their defaults.
    """, tip="products.category_id, price and name are required (NOT NULL); the rest have defaults."),
    # --- 2. SELECT ---------------------------------------------------------------
    md("""
    ## 2. SELECT: reading rows

    You met `SELECT` in chapter 1. Here are two more tricks before we change data.

    **Expressions.** A selected column does not have to be a stored value. You can calculate with columns,
    just like in a spreadsheet formula: `price * 1.2`, `price * stock`, `first || ' ' || last` (`||` joins text).

    **Aliases.** A calculated column gets an ugly header. `AS` gives any column a better name:

    ```sql
    SELECT name, price * 1.2 AS price_with_vat
    FROM   products;
    ```

    The alias only exists in the result; the table is not changed. `SELECT DISTINCT` and `WHERE` come in chapter 5.

    **Example:** the value of the stock we hold of each product.
    """),
    example("SELECT name, price, stock, price * stock AS stock_value FROM products LIMIT 8"),
    md("""
    **What to notice:** `stock_value` is computed on the fly for every row, and it carries the name we chose with `AS`.
    """),
    exercise("4.4", "Select the `name`, `city` and `country` of every customer."),
    exercise("4.5", """
    Select the `name` of every product and its price **with 20% added**, named `price_with_vat`.
    (Multiply `price` by 1.2.)
    """, tip="The column names matter here: use AS."),
    # --- 3. UPDATE ---------------------------------------------------------------
    md("""
    ## 3. UPDATE: changing rows

    `UPDATE` changes values in rows that already exist.

    ```sql
    UPDATE table_name
    SET    column1 = value1, column2 = value2
    WHERE  condition;
    ```

    * `SET` lists the columns to change. The new value can be a calculation that uses the old one: `stock = stock - 1`.
    * `WHERE` decides **which rows** are changed (chapter 5 covers conditions in depth; for now, `id = 5` means "the row with id 5").
    * **Leave out `WHERE` and every row in the table is changed.** It is like "Replace all" in a text editor: powerful and
      easy to regret. Get into the habit of writing the `WHERE` first.

    **Example:** reduce the price of product 1 by 10%, then look at it.
    """),
    sandbox("""
    sb.run("UPDATE products SET price = price * 0.9 WHERE id = 1")
    sb.q("SELECT id, name, price FROM products WHERE id = 1")
    """),
    md("""
    **What to notice:** only one row changed (`OK - 1 row(s) changed.`). Compare with the original price in the real database:
    """),
    example("SELECT id, name, price FROM products WHERE id = 1"),
    exercise("4.6", "Set the `price` of the product with `id` 2 to exactly `99.0`. No other product may change."),
    exercise("4.7", "Increase the `price` of **every product in category 4** (Sports) by 10% (multiply by 1.1). Other categories stay as they are."),
    exercise("4.8", """
    Products 53 to 60 have never been ordered. Mark all of them (`id` between 53 and 60, i.e. `id >= 53`)
    as discontinued (`discontinued = 1`) **and** set their `stock` to 0, in one statement.
    """, tip="One UPDATE can set several columns, separated by commas."),
    # --- 4. DELETE ---------------------------------------------------------------
    md("""
    ## 4. DELETE: removing rows

    `DELETE` removes whole rows.

    ```sql
    DELETE FROM table_name
    WHERE  condition;
    ```

    * It deletes **entire rows**, not single values. To blank out one value, use `UPDATE ... SET column = NULL`.
    * As with `UPDATE`, **no `WHERE` means every row is deleted** (the table itself stays, just empty).
    * There is no undo. A safe habit: first run a `SELECT` with the same `WHERE` and check that it returns exactly the
      rows you expect to lose.
    * Tables that point at each other protect each other. SQLite will refuse to delete a customer who still has
      orders (the orders would point at nothing). Chapter 3 covered these *foreign keys*. A table can also be set up to
      **cascade**, which means deleting a parent row automatically deletes its children. `order_items` is set up this
      way for orders.

    **Example:** first the `SELECT` check, then the delete.
    """),
    sandbox("""
    print(sb.q("SELECT COUNT(*) AS one_star_reviews FROM reviews WHERE rating = 1").iloc[0, 0], "one-star reviews before")
    sb.run("DELETE FROM reviews WHERE rating = 1")
    sb.q("SELECT COUNT(*) AS one_star_reviews FROM reviews WHERE rating = 1")
    """),
    md("""
    **What to notice:** the number of removed rows matches what the `SELECT` promised. Now the protection in action:
    customer 1 has orders, so deleting them is refused.
    """),
    sandbox("sb.try_run(\"DELETE FROM customers WHERE id = 1\")"),
    exercise("4.9", "Delete every review with a `rating` of 2 or lower. Higher-rated reviews must stay."),
    exercise("4.10", """
    Delete every **cancelled** order (`status = 'cancelled'`). Deleting an order also removes its rows in `order_items`
    automatically, so you only need one statement.
    """, tip="Orders that are not cancelled, and their items, must stay."),
    # --- 5. ORMs -----------------------------------------------------------------
    md("""
    ## 5. A first look at ORMs

    Application code is usually written in an object-oriented language such as Python, while data lives in tables.
    An **ORM** (Object-Relational Mapper) bridges the two: you describe a table as a **class**, a row becomes an **object**,
    and a column becomes an **attribute**. The ORM writes the SQL for you.

    Why use one?

    * You work with normal Python objects (`product.price = 5`) instead of building SQL strings.
    * It cannot forget to quote a value, which protects against **SQL injection** (attackers sneaking SQL into input).
    * The same code can run on different databases.

    The price is that the SQL is hidden. You still need SQL to understand what is happening and to fix slow queries,
    which is why this course teaches SQL first. In Python, the standard ORM is **SQLAlchemy**. Below is a tiny example
    (SQLAlchemy 2.x). It uses its own fresh, in-memory database, so nothing here touches the sandbox or `playground.db`.

    The CRUD operations map like this:

    | CRUD   | ORM (Session)                    | SQL generated |
    |--------|----------------------------------|---------------|
    | Create | `session.add(obj)`               | `INSERT`      |
    | Read   | `session.scalars(select(Class))` | `SELECT`      |
    | Update | change an attribute              | `UPDATE`      |
    | Delete | `session.delete(obj)`            | `DELETE`      |

    First we describe two tables as classes and attach a small listener that **prints every SQL statement** SQLAlchemy sends.
    """),
    code('''
from sqlalchemy import ForeignKey, create_engine, event, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column


class Base(DeclarativeBase):
    pass


class Category(Base):                     # one class = one table
    __tablename__ = "categories"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]


class Product(Base):
    __tablename__ = "products"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"))
    price: Mapped[float]
    stock: Mapped[int] = mapped_column(default=0)


engine = create_engine("sqlite://")       # brand-new empty in-memory database


@event.listens_for(engine, "before_cursor_execute")
def show_sql(conn, cursor, statement, parameters, context, executemany):
    print("SQL ->", " ".join(statement.split()), "  ", parameters)


Base.metadata.create_all(engine)          # CREATE TABLE statements, derived from the classes
    '''),
    md("""
    Now Create, Read, Update and Delete using objects. Watch the `SQL ->` lines: they are what the ORM wrote for you.
    The `?` marks are **placeholders**; the values travel separately, which is what makes this safe.
    """),
    code('''
with Session(engine) as session:
    # Create
    books = Category(name="Books")
    session.add(books)
    session.flush()                                    # send the INSERT now so books.id is known
    session.add(Product(name="SQL Basics", category_id=books.id, price=29.99, stock=10))
    session.commit()

    # Read
    product = session.scalars(select(Product).where(Product.name == "SQL Basics")).one()
    print("Python object:", product.name, product.price)

    # Update: just change the attribute, the ORM notices
    product.price = 24.99
    session.commit()

    # Delete
    session.delete(product)
    session.commit()
    '''),
    md("""
    **What to notice:** every Python line turned into plain SQL you already know (`INSERT`, `SELECT`, `UPDATE`, `DELETE`).
    The ORM does not replace SQL: it generates it. You can also look at a query *without* running it:
    """),
    code('print(select(Product.name, Product.price).where(Product.price < 10))'),
    md("""
    The exercise below is the "reverse" skill: read ORM code and know which SQL it stands for. Only the SQL is graded.

    ```python
    with Session(engine) as session:
        product = session.get(Product, 7)
        product.stock = product.stock + 10        # (a)
        session.delete(session.scalars(select(Tag).where(Tag.name == "sale")).one())   # (b)
        session.commit()
    ```
    """),
    exercise("4.11", """
    Write the SQL that the code above produces, in the database of this course. (a) raise the `stock` of product 7 by 10,
    and (b) delete the tag named `sale` from `tags`. The links between that tag and products (`product_tags`) disappear
    automatically.
    """, tip="Two statements, separated by semicolons."),
    md("""
    ## Recap

    * **CRUD** = Create, Read, Update, Delete = `INSERT`, `SELECT`, `UPDATE`, `DELETE`.
    * `INSERT INTO t (cols) VALUES (...)` adds rows (several at once with commas). `RETURNING *` shows the new rows.
    * `SELECT` can calculate (`price * stock`) and rename (`AS`) without changing any data.
    * `UPDATE t SET col = value WHERE ...` changes rows; `DELETE FROM t WHERE ...` removes them.
    * An **ORM** such as SQLAlchemy maps tables to classes and rows to objects, and writes the SQL for you.

    **Common mistakes**
    * Forgetting `WHERE` on `UPDATE` or `DELETE`: it then hits **every** row. Write a `SELECT` with the same `WHERE` first.
    * Putting values in a different order from the column list in `INSERT`.
    * Using double quotes for text (`"Garden"`). Use single quotes: `'Garden'`.
    * Leaving out a required (`NOT NULL`) column on insert.
    * Expecting `DELETE` to blank a single value: it removes the whole row. Use `UPDATE ... SET col = NULL` instead.
    * Believing an ORM makes SQL knowledge unnecessary.

    Next up: **Chapter 5 · Basic Queries**, where you learn to pick exactly the rows you want with `WHERE`.
    """),
]
