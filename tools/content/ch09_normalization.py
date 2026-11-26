from nbspec import code, example, exercise, md

CELLS = [
    md("""
    # Chapter 9 · Normalization

    Until now we only *used* tables someone else designed. This chapter is about **designing** them well.
    The big idea: **store each fact exactly once**. When the same fact is copied into many rows, the copies
    drift apart, and your data starts to contradict itself. **Normalization** is the set of habits that prevents this.

    **In this chapter**
    1. Why duplication hurts: the anomalies in a flat table
    2. First normal form (1NF): one value per cell
    3. Second normal form (2NF): facts must depend on the whole key
    4. Third normal form (3NF): facts must depend on the key and nothing else
    5. Migrating the flat table into normalized tables

    We change data and tables here, so everything runs in a **Sandbox**: a private in-memory copy of the database.
    Your real `playground.db` is never touched, and you can start over any time with `sb.reset()`.
    """),
    code("sb = Sandbox()"),
    # --- 1
    md("""
    ## 1. Why duplication hurts: anomalies

    The database contains a deliberately badly designed table, `legacy_sales_flat`. It is one big spreadsheet where every sale
    row repeats the customer's name, email and city, and the product's name, category and price.
    """),
    example("SELECT * FROM legacy_sales_flat LIMIT 8"),
    md("""
    Alice Ray appears on many rows, each with her own copy of her email and city. This causes three kinds of trouble, called **anomalies**:

    * **Update anomaly**: one fact has many copies, so changing it means changing *every* copy. Miss one and the data disagrees with itself.
    * **Insert anomaly**: you cannot record a fact without an unrelated one. A new product nobody has bought yet has no sale row, so it cannot be stored at all.
    * **Delete anomaly**: deleting one thing silently destroys another. Delete a customer's only sale and you also lose the fact that the customer exists.

    Analogy: imagine your phone number written on 40 sticky notes around the house. When it changes you must find all 40; miss one and
    somebody calls the wrong number. A single address book entry would have been safer.

    **Example:** the inconsistencies already hiding in this table. Customers with more than one email, and products with more than one price.
    """),
    example("""
    SELECT customer_name AS name, 'email' AS problem, COUNT(DISTINCT customer_email) AS different_values
    FROM legacy_sales_flat GROUP BY customer_name HAVING COUNT(DISTINCT customer_email) > 1
    UNION ALL
    SELECT product_name, 'price', COUNT(DISTINCT product_price)
    FROM legacy_sales_flat GROUP BY product_name HAVING COUNT(DISTINCT product_price) > 1
    """),
    md("""
    **What to notice:** one customer has two emails and one product has two prices. Nobody can say which is right. There are two more slips:
    a city typo and a category written in lower case. Let us look at that:
    """),
    example("""
    SELECT 'city' AS column_name, customer_city AS value, COUNT(*) AS rows_ FROM legacy_sales_flat GROUP BY customer_city
    UNION ALL
    SELECT 'category', product_category, COUNT(*) FROM legacy_sales_flat GROUP BY product_category
    ORDER BY 1, 2
    """),
    md("""
    `Austi` next to `Austin`, and `books` next to `Books`: to the database, these are different cities and categories.
    A `GROUP BY` on this table would count them separately and report wrong totals.

    Now an update anomaly in action. Suppose Alice Ray moves to Paris. The "obvious" statement fixes only one row:
    """),
    code("""
    sb.run("UPDATE legacy_sales_flat SET customer_city = 'Paris' WHERE sale_id = 1")
    sb.q("SELECT customer_name, customer_city, COUNT(*) AS rows_ FROM legacy_sales_flat WHERE customer_name = 'Alice Ray' GROUP BY customer_city")"""),
    md("""
    **What to notice:** Alice now lives in two cities at once. And the insert and delete anomalies? Try to store a **new product** that nobody
    has bought yet. The table needs a customer, a quantity and a date for it, which we do not have:
    """),
    code("""sb.try_run("INSERT INTO legacy_sales_flat (product_name, product_category, product_price) VALUES ('Garden Gnome', 'Home', 12.0)")
sb.q("SELECT sale_id, customer_name, product_name, quantity FROM legacy_sales_flat WHERE product_name = 'Garden Gnome'")"""),
    md("""
    It was accepted, but the row is a nonsense sale with no customer and no quantity (and a `sale_id` we did not choose). That is the insert anomaly:
    the table has nowhere to record "a product exists" without pretending a sale happened. Delete is the mirror image:
    removing Dev Patel's sales to "clean up" would also erase the only record that Dev Patel exists.

    The next three exercises measure the damage. Run `sb.reset()` any time to undo the experiments above; the exercises
    below always use a fresh copy anyway.
    """),
    exercise("9.1", """
    How many **excess rows** are there? Return one number: the number of rows in `legacy_sales_flat` minus the number of **distinct** customers
    (by `customer_name`). It shows how many times customer details are repeated beyond the first.""",
             tip="COUNT(*) - COUNT(DISTINCT customer_name)"),
    exercise("9.2", "Find the `customer_name` of every customer who appears with **more than one email address** in `legacy_sales_flat`."),
    exercise("9.3", "Find the `product_name` of every product that appears with **more than one price**."),
    md("""
    Let us repair the duplicates in this table first, so the migration at the end copies clean data. Normally you decide the truth by asking someone;
    here we take the value most rows already use.

    The exercises 9.4 and 9.5 are classic update-anomaly repairs: each fact lives in many rows, so each repair is an `UPDATE ... WHERE`.
    Later exercises (9.7 and on) start from the table **after** these four repairs, so you do not have to redo them.
    """),
    exercise("9.4", """
    Fix the two conflicting values with two `UPDATE` statements, separated by semicolons:
    set `customer_email` to `'cara@example.com'` for Cara Lund, and set `product_price` to `19.99` for the Yoga Mat.""",
             tip="UPDATE legacy_sales_flat SET ... WHERE ...; one statement per fix."),
    exercise("9.5", """
    Fix the other two slips with two more `UPDATE` statements: the city typo (Dev Patel lives in `'Austin'`)
    and the category capitalisation (SQL Basics belongs to `'Books'`).""",
             tip="Use WHERE customer_name = ... and WHERE product_name = ..."),
    # --- 2 1NF
    md("""
    ## 2. First normal form (1NF): one value per cell

    **Rule:** every cell holds a **single value**, and there are no repeating groups of columns.
    You must not squeeze a list into one cell (`'555-0101, 555-0102'`) or number your columns (`phone1`, `phone2`, `phone3`).

    ```text
    NOT 1NF:  id | name | phones                 1NF:  contacts: id | name
              1  | Ann  | 555-0101, 555-0102            1  | Ann
                                                     contact_phones: contact_id | phone
                                                       1 | 555-0101
                                                       1 | 555-0102
    ```

    Analogy: a shopping list written as **one line per item** can be sorted, counted and ticked off. The same list crammed into a single
    line like "milk, eggs, bread" cannot be searched reliably. If someone asks "who has the number 555-0102?", a list in one cell makes you hunt through text.

    The fix is a **second table** with one row per value, pointing back to the owner by id.

    **Example:** a contact with a crammed `phones` cell, and what searching it looks like. Searching needs a fuzzy `LIKE`.
    """),
    code("""
    sb.run('''
    CREATE TABLE contacts_bad (id INTEGER PRIMARY KEY, name TEXT, phones TEXT);
    INSERT INTO contacts_bad VALUES (1, 'Ann', '555-0101, 555-0102'), (2, 'Ben', '555-0201');
    ''')
    sb.q("SELECT * FROM contacts_bad WHERE phones LIKE '%555-0102%'")"""),
    md("""
    Now the 1NF version: one row per phone number. The search becomes an exact match, and you can count a person's numbers with `COUNT(*)`.
    """),
    code("""
    sb.run('''
    CREATE TABLE contact_phones (contact_id INTEGER, phone TEXT);
    INSERT INTO contact_phones VALUES (1, '555-0101'), (1, '555-0102'), (2, '555-0201');
    ''')
    sb.q("SELECT contact_id, COUNT(*) AS numbers FROM contact_phones GROUP BY contact_id")"""),
    md("""
    **What to notice:** with one value per row, ordinary SQL (`=`, `COUNT`, `GROUP BY`) just works. The good news: our flat table is
    already in 1NF (every cell holds a single value). Its problems start with the next rules.
    """),
    exercise("9.6", """
    In the exercise sandbox a table `contacts_bad (id, name, phones)` exists with Ann (id 1, phones `'555-0101, 555-0102'`) and Ben (id 2, phone `'555-0201'`).
    Create a 1NF table `contact_phones` with columns `contact_id` and `phone`, and insert **one row per phone number** (3 rows).""",
             tip="CREATE TABLE ... then one INSERT with three value tuples."),
    # --- 3 2NF
    md("""
    ## 3. Second normal form (2NF): facts depend on the whole key

    A table's **key** is the column (or columns) that identify a row. A key made of several columns is a **composite key**.
    **Rule:** the table must already be in 1NF, and every other column must depend on the **whole** key, not just a part of it.

    In `legacy_sales_flat`, one sale is really about *(this customer, buys this product)*. But `customer_email` and `customer_city` are facts about the **customer** alone,
    and `product_price` is a fact about the **product** alone. They depend on only a *part* of what the row is about, so they get repeated on every sale.

    Analogy: a restaurant receipt lists the dishes you ordered. It does not repeat the restaurant's address next to every dish. The address belongs to the
    restaurant, not to the dish line, so it is written once at the top.

    The cure is to split by "what is each fact about?":

    ```text
    customers (id, name, email, city)       products (id, name, category, price)
    sales (id, customer_id, product_id, quantity, sale_date)   <- only facts about the sale itself
    ```

    **Example:** how much repetition do we have? Rows in the flat table compared with the number of distinct customer and product combinations.
    """),
    example("""
    SELECT COUNT(*) AS sale_rows,
           COUNT(DISTINCT customer_name) AS customers,
           COUNT(DISTINCT product_name) AS products
    FROM legacy_sales_flat
    """),
    md("""
    **What to notice:** 40 rows, but only 5 customers and 5 products. In a split design, each email is stored once instead of about eight times. More important: it lives in
    **one place**, so there is nothing to disagree with.

    Pause and think: a column whose value is the same for every row of one customer is a fact about the *customer*, not about the sale.
    """),
    # --- 4 3NF
    md("""
    ## 4. Third normal form (3NF): facts depend on the key and nothing else

    **Rule:** the table must be in 2NF, and no non-key column may depend on **another non-key column**. In short: "the key, the whole key, and nothing but the key."

    In our flat table, `product_category` is a fact about the *product*. If you split off a `products` table you still have a trap:
    the category's **name** would be repeated for every product in that category, and one `'Books'` could be typed `'books'` (exactly what happened!).
    The category deserves its own small table, and products refer to it by id.

    ```text
    categories (id, name)  <--  products (id, name, category_id, price)
    ```

    Analogy: on a library card you write the shelf *number*, not the shelf's long name and location. If the shelf is renamed, one place changes.

    Another everyday 3NF case: an `employees` table that stores both `department` and `department_head`. The head depends on the department, not on the employee.
    Move departments to their own table.

    **Example:** how often is each category spelled out on its own in the flat table? With a lookup table each spelling would exist exactly once.
    """),
    example("""
    SELECT product_category, COUNT(*) AS times_repeated
    FROM legacy_sales_flat
    GROUP BY product_category
    ORDER BY product_category
    """),
    md("""
    **What to notice:** the same category text is copied on many rows (and `books` is a typo-twin of `Books`). A table of categories with ids removes both problems.

    **Summary of the three forms**

    | Form | Rule in one line | Typical fix |
    |---|---|---|
    | 1NF | one value per cell, no repeating columns | move lists into their own table, one row per value |
    | 2NF | every column depends on the *whole* key | split facts about different things into different tables |
    | 3NF | no column depends on a non-key column | move such facts to their own lookup table |

    (Higher normal forms exist but 3NF is the practical target for most designs. Occasionally people *denormalize* on purpose, for example for speed in reports. It is a conscious trade-off, not a starting point.)
    """),
    # --- 5 Migration
    md("""
    ## 5. Migrating the flat table into normalized tables

    We now build the clean design with `CREATE TABLE` and fill it from the flat table with **`INSERT ... SELECT`**.
    Instead of `VALUES (...)`, the rows come from a query, and `DISTINCT` makes each fact appear **once**.

    ```sql
    INSERT INTO sale_categories (name)
    SELECT DISTINCT product_category FROM legacy_sales_flat;
    ```

    The order matters: create the tables that others *point to* first (categories, customers), then the ones that point to them (products), and the sale rows last.
    To turn a name into an id, use a small **subquery** (chapter 8):
    `(SELECT id FROM sale_categories WHERE name = product_category)`.

    A **foreign key** (`REFERENCES other_table(id)`) makes the database refuse a row that points to something that does not exist.

    We use the prefix `sale_` for the new tables so they do not clash with the store's own `customers` and `products`.

    Start from a fresh sandbox, apply the four repairs from exercises 9.4 and 9.5 (the notebook does it for you here), and create the lookup table for categories:
    """),
    code("""
    sb.reset()
    sb.run('''
    UPDATE legacy_sales_flat SET customer_email = 'cara@example.com' WHERE customer_name = 'Cara Lund';
    UPDATE legacy_sales_flat SET product_price = 19.99 WHERE product_name = 'Yoga Mat';
    UPDATE legacy_sales_flat SET customer_city = 'Austin' WHERE customer_name = 'Dev Patel';
    UPDATE legacy_sales_flat SET product_category = 'Books' WHERE product_name = 'SQL Basics';

    CREATE TABLE sale_categories (
        id    INTEGER PRIMARY KEY,
        name  TEXT NOT NULL UNIQUE
    );
    INSERT INTO sale_categories (name) SELECT DISTINCT product_category FROM legacy_sales_flat;
    ''')
    sb.q("SELECT * FROM sale_categories")"""),
    md("""
    **What to notice:** forty rows became five, each category stored once with an id that SQLite handed out itself (`INTEGER PRIMARY KEY` numbers rows automatically
    when you leave the id out). `UNIQUE` on `name` rejects exact duplicates, but it treats `books` and `Books` as different, which is why we repaired the data first.

    Next the customers, then the products. The products table stores `category_id`, found by a subquery:
    """),
    code("""
    sb.run('''
    CREATE TABLE sale_customers (
        id     INTEGER PRIMARY KEY,
        name   TEXT NOT NULL,
        email  TEXT NOT NULL UNIQUE,
        city   TEXT NOT NULL
    );
    INSERT INTO sale_customers (name, email, city)
    SELECT DISTINCT customer_name, customer_email, customer_city FROM legacy_sales_flat;

    CREATE TABLE sale_products (
        id           INTEGER PRIMARY KEY,
        name         TEXT NOT NULL,
        category_id  INTEGER NOT NULL REFERENCES sale_categories(id),
        price        REAL NOT NULL
    );
    INSERT INTO sale_products (name, category_id, price)
    SELECT DISTINCT product_name,
           (SELECT id FROM sale_categories WHERE name = product_category),
           product_price
    FROM legacy_sales_flat;
    ''')
    sb.q("SELECT p.id, p.name, p.category_id, p.price FROM sale_products p")"""),
    md("""
    Finally the sales themselves, which keep only facts about the sale (`quantity`, `sale_date`) plus the two ids:
    """),
    code("""
    sb.run('''
    CREATE TABLE sales (
        id           INTEGER PRIMARY KEY,
        customer_id  INTEGER NOT NULL REFERENCES sale_customers(id),
        product_id   INTEGER NOT NULL REFERENCES sale_products(id),
        quantity     INTEGER NOT NULL,
        sale_date    TEXT NOT NULL
    );
    INSERT INTO sales (id, customer_id, product_id, quantity, sale_date)
    SELECT sale_id,
           (SELECT id FROM sale_customers WHERE name = customer_name),
           (SELECT id FROM sale_products WHERE name = product_name),
           quantity, sale_date
    FROM legacy_sales_flat;
    ''')
    sb.q("SELECT * FROM sales LIMIT 5")"""),
    md("""
    The data is now normalized. Let us see it doing its job: the anomalies from the start are gone. Changing a price is **one row**, and
    every sale sees it, because sales only store the product's id. Also, the foreign key rejects a sale for a customer that does not exist:
    """),
    code("""
    sb.run("UPDATE sale_products SET price = 99.0 WHERE name = 'Desk Lamp'")
    sb.try_run("INSERT INTO sales (customer_id, product_id, quantity, sale_date) VALUES (999, 1, 1, '2025-01-01')")
    sb.q("SELECT name, price FROM sale_products WHERE name = 'Desk Lamp'")"""),
    md("""
    **What to notice:** one `UPDATE`, one row changed, no chance of two prices. The bad insert failed with a `FOREIGN KEY constraint failed` message.
    (Reading sales together with names again needs a **join**, the topic of chapter 10.)

    Now you build the same pieces yourself. Each exercise starts from the repaired flat table, plus the tables from the previous steps, so you can solve them in any order.
    """),
    exercise("9.7", """
    Create a table `sale_categories` with columns `id` (`INTEGER PRIMARY KEY`) and `name` (`TEXT NOT NULL UNIQUE`). Fill it with one row per distinct
    `product_category` from `legacy_sales_flat` using `INSERT ... SELECT DISTINCT`.""",
             tip="Leave the id out of the INSERT column list."),
    exercise("9.8", """
    Create `sale_customers` with columns `id` (primary key), `name`, `email` and `city`, and fill it with **one row per customer** from `legacy_sales_flat`
    (5 rows).""", tip="SELECT DISTINCT over customer_name, customer_email, customer_city."),
    exercise("9.9", """
    The table `sale_categories` already exists (filled). Create `sale_products` with `id` (primary key), `name`, `category_id` (a **foreign key** to `sale_categories(id)`) and
    `price`. Fill it with one row per product, looking up `category_id` with a subquery.""",
             tip="category_id INTEGER NOT NULL REFERENCES sale_categories(id)"),
    exercise("9.10", """
    The tables `sale_customers` and `sale_products` already exist. Create `sales` with `id`, `customer_id`, `product_id`, `quantity` and `sale_date`
    (both ids as foreign keys). Copy **all 40 sales** from `legacy_sales_flat`, keeping `sale_id` as `id`, and look up both ids by name with subqueries."""),
    exercise("9.11", """
    The complete normalized design is in place. The Yoga Mat gets a price rise to **20.99**. Change it in **the one place** where the price lives.""",
             tip="One UPDATE on sale_products."),
    exercise("9.12", "Dev Patel asks to have their purchases erased. Delete **all of Dev Patel's rows in `sales`**, but keep the `sale_customers` row. (Hint: you need Dev's id: use a subquery.)"),
    md("""
    ## Recap

    * **Store each fact once.** Duplicated facts lead to update, insert and delete **anomalies**: contradicting copies, facts you cannot record alone, facts lost by accident.
    * **1NF**: one value per cell; move lists into their own table with one row per value.
    * **2NF**: each column must depend on the whole key; split facts about different things into different tables.
    * **3NF**: no column should depend on another non-key column; give lookup facts (like categories) their own table.
    * To migrate: `CREATE TABLE` the new tables (referenced ones first), then `INSERT INTO ... SELECT DISTINCT ...`, using subqueries to turn names into ids.
    * **Foreign keys** make the database enforce that references are valid.

    **Common mistakes**
    * Copying data **before** cleaning it: the inconsistent spellings (`Austi`, `books`) become different rows in the new tables.
    * Forgetting `DISTINCT`, so the lookup tables get as many rows as the flat table.
    * Creating the table that points to another one before the table it points to exists.
    * Normalizing too far: splitting things that never change independently only adds work. Stop when each fact lives in one natural place.
    * Letting a subquery return no row (a name that does not match): the id becomes `NULL` and a `NOT NULL` column refuses it. Check spelling and capitals.

    Next up: **Chapter 10 · Joins**, where you put the split tables back together in a query.
    """),
]
