from nbspec import code, exercise, md

CELLS = [
    md("""
    # Chapter 3 · Constraints

    A table with only names and types will accept almost anything: two customers with the same id, an order
    for a customer who does not exist, a price of -50. **Constraints** are rules you attach to a table so the
    database itself refuses bad data. Rules enforced in one place, by the database, protect you no matter which
    program or person writes to it. Keeping data correct and consistent like this is called **data integrity**.

    **In this chapter**
    1. Primary keys
    2. `NOT NULL`, `DEFAULT` and `CHECK`
    3. `UNIQUE`
    4. Foreign keys (and what happens when you delete a referenced row)

    **Where you work.** As in chapter 2, everything runs on a **sandbox**: a throw-away in-memory copy of the
    database, created below as `sb`. We will often use `sb.try_run(...)`, which runs a statement and
    **prints the error instead of stopping**, so you can watch constraints say "no". Re-run the cell below to
    start from a clean copy. Exercises are graded on their own fresh copies.

    **How exercises are graded.** For this chapter the checker does not just read your SQL: it actually tries to
    insert good and bad rows into the tables you create, and expects the bad ones to be rejected.
    """),
    code("sb = Sandbox()"),
    md("""
    First, a look at constraints in the wild. This is the real definition of the `products` table; you can already
    read most of it after this chapter.
    """),
    code("""
    print(sb.q("SELECT sql FROM sqlite_master WHERE name = 'products'").iloc[0, 0])
    """),
    md("""
    **What to notice:** the rules sit right next to the columns they protect: `PRIMARY KEY`, `NOT NULL`,
    `DEFAULT 0`, `CHECK (price >= 0)` and `REFERENCES categories(id)`.
    """),
    # --- 1 ---------------------------------------------------------------------------
    md("""
    ## 1. Primary keys

    A **primary key** is the column that identifies each row, like a passport number or a student ID card.
    It must be **unique** (no two rows share it) and it can never be missing. Rows in other tables refer to
    a row through its primary key, which is what makes the links between tables possible.

    ```sql
    CREATE TABLE teams (
        id    INTEGER PRIMARY KEY,
        name  TEXT
    );
    ```

    * In SQLite, a column declared exactly as `INTEGER PRIMARY KEY` fills itself in: if you leave it out when
      inserting, SQLite picks the next free number (1, 2, 3, ...).
    * Sometimes no single column is enough. A **composite primary key** uses a *combination*: `PRIMARY KEY (a, b)`.
      The pair must be unique, though each value alone may repeat. This is typical for link tables such as `order_items`.
    * A table has **one** primary key (possibly made of several columns).

    > **SQLite quirk:** for primary keys that are not `INTEGER` (for example a `TEXT` code), SQLite
    > still allows `NULL` unless you also write `NOT NULL`. Other databases do not.

    **Example:** the second insert reuses id 1 and is refused. Inserting without an id works and gets the next number.
    """),
    code("""
    sb.run(\"\"\"
    CREATE TABLE teams (id INTEGER PRIMARY KEY, name TEXT);
    INSERT INTO teams (id, name) VALUES (1, 'Red');
    \"\"\")
    sb.try_run("INSERT INTO teams (id, name) VALUES (1, 'Blue')")     # same id again
    sb.run("INSERT INTO teams (name) VALUES ('Green')")                # id chosen for us
    sb.q("SELECT * FROM teams")
    """),
    md("""
    **What to notice:** the duplicate was rejected with `UNIQUE constraint failed: teams.id` (primary keys are unique
    by definition), and `Green` received id 2 automatically.
    """),
    exercise("3.1", """
        Create a table `warehouses` with `id` (the **primary key**, `INTEGER`) and `name` (`TEXT`).
        """),
    exercise("3.2", """
        Create a table `enrollments` that links students to courses: `student_id` (`INTEGER`) and
        `course_id` (`INTEGER`), with a **composite primary key** made of both columns. A student may sign up for
        many courses, but the same student must not sign up for the same course twice.
        """,
             tip="Put PRIMARY KEY (..., ...) as its own line at the end of the column list."),
    exercise("3.3", """
        The table `notes` already exists with the columns `id INTEGER PRIMARY KEY` and `body TEXT`, and holds
        two rows. Insert a new note with the body `'hello'`, **without** choosing an id yourself.
        """),
    # --- 2 ---------------------------------------------------------------------------
    md("""
    ## 2. `NOT NULL`, `DEFAULT` and `CHECK`

    By default any column may be `NULL`, meaning "no value / unknown". Three small rules tame that:

    * **`NOT NULL`**: the column must always have a value. Use it for facts every row needs (a customer's name).
      A column *without* it is **optional**, like the "middle name" line on a form.
    * **`DEFAULT x`**: the value used when an `INSERT` does not mention the column. This is the form's pre-filled field.
    * **`CHECK (condition)`**: the row is refused unless the condition is true. Use it for sanity rules such as
      "price is not negative" or "status is one of these four words".

    ```sql
    CREATE TABLE products_demo (
        id     INTEGER PRIMARY KEY,
        name   TEXT    NOT NULL,
        price  REAL    NOT NULL CHECK (price >= 0),
        stock  INTEGER NOT NULL DEFAULT 0,
        note   TEXT                              -- optional
    );
    ```

    A column can carry several rules; just write them one after another.

    **Example:** one good insert (using the default) and three bad ones.
    """),
    code("""
    sb.run(\"\"\"
    CREATE TABLE items (
        id     INTEGER PRIMARY KEY,
        name   TEXT    NOT NULL,
        price  REAL    NOT NULL CHECK (price >= 0),
        stock  INTEGER NOT NULL DEFAULT 0,
        note   TEXT
    );
    INSERT INTO items (name, price) VALUES ('Lamp', 19.5);
    \"\"\")
    sb.try_run("INSERT INTO items (name, price) VALUES (NULL, 5)")     # name is required
    sb.try_run("INSERT INTO items (name, price) VALUES ('Fan', -3)")   # fails the CHECK
    sb.try_run("INSERT INTO items (name) VALUES ('Desk')")             # price is required, no default
    sb.q("SELECT * FROM items")
    """),
    md("""
    **What to notice:** `Lamp` was stored with `stock = 0` (the default) and `note = None` (optional, so `NULL` is fine).
    Each bad row printed its own error naming the rule it broke, and none of them were stored.
    """),
    exercise("3.4", """
        Create a table `members` with `id` (`INTEGER PRIMARY KEY`), `name` (`TEXT`, **required**) and
        `nickname` (`TEXT`, optional).
        """),
    exercise("3.5", """
        Create a table `tasks` with `id` (`INTEGER PRIMARY KEY`), `title` (`TEXT`, required) and `status`
        (`TEXT`, required, and `'open'` when not given).
        """),
    exercise("3.6", """
        Create a table `seats` with `id` (`INTEGER PRIMARY KEY`) and `row_no` (`INTEGER`, required).
        Only rows **1 to 30** are valid: any other row number must be rejected.
        """,
             tip="CHECK (row_no BETWEEN ... AND ...)"),
    # --- 3 ---------------------------------------------------------------------------
    md("""
    ## 3. `UNIQUE`

    A primary key is unique, but you often have *other* columns that must not repeat: nobody should share an
    email address or a username. The `UNIQUE` constraint says "no two rows may have the same value here".
    Think of a car park where every bay number may be used by only one car.

    ```sql
    CREATE TABLE users (
        id     INTEGER PRIMARY KEY,
        email  TEXT UNIQUE
    );
    ```

    * A table has one primary key but can have **many** `UNIQUE` columns.
    * To make a *combination* unique, add a table-level rule: `UNIQUE (room, day)`. Each value may repeat on
      its own, but the pair may not.
    * `NULL` is "unknown", so two `NULL`s do not count as equal: a `UNIQUE` column may hold several `NULL`s.
      Add `NOT NULL` if every row must have a value.

    **Example:** a booking system where one room can be booked once per day.
    """),
    code("""
    sb.run(\"\"\"
    CREATE TABLE bookings (
        id     INTEGER PRIMARY KEY,
        room   INTEGER NOT NULL,
        day    TEXT    NOT NULL,
        guest  TEXT,
        UNIQUE (room, day)
    );
    INSERT INTO bookings (room, day, guest) VALUES (101, '2025-06-01', 'Ana');
    INSERT INTO bookings (room, day, guest) VALUES (101, '2025-06-02', 'Ben');   -- same room, other day: fine
    \"\"\")
    sb.try_run("INSERT INTO bookings (room, day, guest) VALUES (101, '2025-06-01', 'Cy')")   # room+day taken
    sb.q("SELECT * FROM bookings")
    """),
    md("""
    **What to notice:** room 101 appears twice and `'2025-06-01'` could appear again for another room. Only the
    exact same *pair* is blocked.
    """),
    exercise("3.7", """
        Create a table `accounts` with `id` (`INTEGER PRIMARY KEY`), `email` (`TEXT`, **required and unique**)
        and `display_name` (`TEXT`, optional and not unique).
        """),
    exercise("3.8", """
        Create a table `timetable` with `id` (`INTEGER PRIMARY KEY`), `teacher` (`TEXT`, required),
        `slot` (`TEXT`, required, e.g. `'Mon 09:00'`) and `subject` (`TEXT`). A teacher may not be in two places at
        once: the same `teacher` must not appear twice in the same `slot`. Different teachers may share a slot.
        """),
    exercise("3.9", """
        Create a table `vouchers` with `id` (`INTEGER PRIMARY KEY`) and `code` (`TEXT`). Every code that is given
        must be **unique**, but a voucher may exist without a code yet, so several vouchers may have no code at all.
        """,
             tip="Do not add NOT NULL here: UNIQUE alone already allows several NULLs."),
    # --- 4 ---------------------------------------------------------------------------
    md("""
    ## 4. Foreign keys

    A **foreign key** is a column whose values must match the primary key of a row in *another* table.
    It is the formal version of "see sheet Customers, row 17": the database checks that row 17 really exists.
    Without it, an order could point to a customer who was never created, or was deleted ("orphan" rows).

    ```sql
    CREATE TABLE orders_demo (
        id           INTEGER PRIMARY KEY,
        customer_id  INTEGER NOT NULL REFERENCES customers(id)
    );
    ```

    * The table holding the foreign key is the **child**; the table it points to is the **parent**.
    * `NULL` in a foreign key column is allowed unless you add `NOT NULL`: it means "no parent" (an employee
      without a manager).
    * You cannot insert a child row whose parent does not exist, and you cannot **delete a parent that still has
      children**. You can say what should happen instead with `ON DELETE`:
      * *(nothing)*: refuse the delete (the safe default),
      * `ON DELETE CASCADE`: delete the children as well,
      * `ON DELETE SET NULL`: keep the children and blank out their reference.

    > **SQLite quirk:** SQLite only enforces foreign keys when the connection runs `PRAGMA foreign_keys = ON;`.
    > The course sandbox turns it on for you. In your own programs you must do it yourself on every connection.

    **Example:** a `playlists` / `tracks` pair. Tracks must point at a real playlist, and deleting the playlist
    takes its tracks along.
    """),
    code("""
    sb.run(\"\"\"
    CREATE TABLE playlists (id INTEGER PRIMARY KEY, title TEXT NOT NULL);
    CREATE TABLE tracks (
        id           INTEGER PRIMARY KEY,
        title        TEXT NOT NULL,
        playlist_id  INTEGER NOT NULL REFERENCES playlists(id) ON DELETE CASCADE
    );
    INSERT INTO playlists VALUES (1, 'Road trip');
    INSERT INTO tracks (title, playlist_id) VALUES ('Song A', 1), ('Song B', 1);
    \"\"\")
    sb.try_run("INSERT INTO tracks (title, playlist_id) VALUES ('Orphan', 99)")   # playlist 99 does not exist
    sb.run("DELETE FROM playlists WHERE id = 1")                                    # cascades to tracks
    sb.q("SELECT COUNT(*) AS tracks_left FROM tracks")
    """),
    md("""
    **What to notice:** the orphan track was refused with `FOREIGN KEY constraint failed`. Deleting the playlist
    removed both of its tracks, so `tracks_left` is 0. Without `ON DELETE CASCADE`, the `DELETE` itself would have failed.
    """),
    exercise("3.10", """
        Create `authors` (`id INTEGER PRIMARY KEY`, `name TEXT NOT NULL`) and `books`
        (`id INTEGER PRIMARY KEY`, `title TEXT NOT NULL`, `author_id INTEGER NOT NULL`) where `books.author_id`
        is a **foreign key** to `authors(id)`. A book must not be allowed to point to an author who does not exist.
        """),
    exercise("3.11", """
        Create `forums` (`id INTEGER PRIMARY KEY`, `name TEXT NOT NULL`) and `posts`
        (`id INTEGER PRIMARY KEY`, `body TEXT NOT NULL`, `forum_id INTEGER NOT NULL`), with `posts.forum_id` a
        foreign key to `forums(id)`. When a forum is deleted, **all its posts must be deleted automatically**.
        """),
    exercise("3.12", """
        In the course database, customer **1** has placed orders and written reviews, so the database refuses
        to delete them directly. Delete customer 1 **and everything that depends on them**
        (their reviews, orders and the items of those orders), but leave all other customers' data alone.
        The `order_items` table is already set to clean up after its orders on its own.
        """,
             tip="Delete the children first (reviews, orders), then the customer."),
    md("""
    ## Recap

    * **Primary key**: unique, never missing, identifies a row. `INTEGER PRIMARY KEY` numbers itself. Use
      `PRIMARY KEY (a, b)` for a composite key.
    * **`NOT NULL`** makes a column required, **`DEFAULT`** pre-fills it, **`CHECK`** enforces any sanity rule.
    * **`UNIQUE`** forbids repeats (single column or a combination); several `NULL`s are still allowed.
    * **Foreign key** (`REFERENCES parent(id)`): the value must exist in the parent table. `ON DELETE CASCADE`
      deletes children together with the parent; the default is to refuse.
    * A rejected statement changes nothing: the database stays consistent.

    **Common mistakes**
    * Forgetting `NOT NULL` on a column that must always be filled, and ending up with surprise `NULL`s.
    * Assuming a `UNIQUE` column rejects several `NULL`s: it does not.
    * Writing `UNIQUE(a)` and `UNIQUE(b)` when you meant one rule for the pair `UNIQUE(a, b)` (or the other way round).
    * Inserting rows in the wrong order: parents first (the customer), then children (their orders). Deleting goes the
      other way round.
    * Expecting foreign keys to work in your own scripts without `PRAGMA foreign_keys = ON`.
    * Typing a value that is not the same type as the referenced key (`'7'` vs `7`).

    Next up: **Chapter 4 · CRUD**: creating, reading, updating and deleting rows.
    """),
]
