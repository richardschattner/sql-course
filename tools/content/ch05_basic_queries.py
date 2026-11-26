from nbspec import example, exercise, md

CELLS = [
    md("""
    # Chapter 5 · Basic Queries

    A table can hold thousands of rows, and you rarely want all of them. In this chapter you learn to **filter**: to ask
    for just the rows that match a condition, and to remove repeated values from a result.

    **In this chapter**
    1. Filtering with `WHERE` and comparison operators
    2. Combining conditions: `AND`, `OR`, `NOT`
    3. `IN`: matching a list of values
    4. `BETWEEN`: matching a range
    5. `LIKE`: matching text patterns
    6. `NULL`: the "no value" marker, and `IS NULL`
    7. `DISTINCT`: removing duplicates

    Everything here only *reads* data, so the examples run directly against `playground.db`.
    """),
    # --- 1. WHERE ----------------------------------------------------------------
    md("""
    ## 1. Filtering with WHERE

    `WHERE` keeps only the rows for which a condition is true. It is like the filter button on a spreadsheet column.

    ```sql
    SELECT columns
    FROM   table_name
    WHERE  condition;
    ```

    A condition compares a column with a value using one of these operators:

    | Operator | Meaning |
    |----------|---------|
    | `=`      | equal to (a **single** `=`, unlike most programming languages) |
    | `<>` or `!=` | not equal to |
    | `<`, `<=`, `>`, `>=` | less / greater than (or equal) |

    Text values go in single quotes (`'UK'`), numbers do not. Comparing text is case-sensitive with `=`: `'uk'` is not `'UK'`.
    Dates in this database are stored as text like `'2024-06-30'`, which happens to sort in date order, so `<` and `>` work on them.

    **Example:** products that cost less than 10.
    """),
    example("SELECT name, price FROM products WHERE price < 10"),
    md("""
    **What to notice:** every row in the result satisfies `price < 10`, and rows that do not were left out, so the result is much shorter than the table.
    """),
    exercise("5.1", "Select the `name` and `city` of every customer whose `country` is `'Germany'`."),
    exercise("5.2", "Select the `id`, `order_date` and `status` of every order that is **not** `'delivered'` (use `<>`)."),
    exercise("5.3", "Select the `name` and `price` of all products that cost **at least 49** and are **not discontinued** (`discontinued = 0`).",
             tip="Two conditions: the next section shows how to combine them. Try it now with AND."),
    # --- 2. AND OR NOT -----------------------------------------------------------
    md("""
    ## 2. Combining conditions: AND, OR, NOT

    Conditions can be combined:

    * `a AND b`: both must be true. (Narrows the result.)
    * `a OR b`: at least one must be true. (Widens the result.)
    * `NOT a`: flips true and false.

    ```sql
    WHERE country = 'UK' AND city <> 'London'
    ```

    **Careful with mixing `AND` and `OR`.** `AND` is applied *before* `OR`, like multiplication before addition in maths.
    `a OR b AND c` means `a OR (b AND c)`. When in doubt, use **parentheses** to say what you mean:

    ```sql
    WHERE (city = 'Paris' OR city = 'Lyon') AND phone IS NOT NULL
    ```

    **Example:** electronics (category 1) or home (category 3) products that cost under 20. The parentheses matter.
    """),
    example("""
    SELECT name, category_id, price
    FROM   products
    WHERE  (category_id = 1 OR category_id = 3) AND price < 20
    """),
    md("""
    **What to notice:** all rows are under 20 *and* from category 1 or 3. Without the parentheses, `category_id = 1` would match
    expensive electronics too, because the `AND` would only bind to `category_id = 3 AND price < 20`.
    """),
    exercise("5.4", "Select the `name` of every customer from `'UK'` **and** the city `'Leeds'`."),
    exercise("5.5", "Select the `id` and `status` of orders that are `'pending'` **or** `'shipped'`."),
    exercise("5.6", """
    Select the `name`, `price` and `discontinued` of products that are in category 2 **or** 5, **and** that cost more than 15.
    """, tip="Use parentheses around the OR part."),
    exercise("5.7", "Select the `name` and `country` of every customer **not** from `'UK'` and **not** from `'USA'` (use `NOT`, or two `<>`)."),
    # --- 3. IN -------------------------------------------------------------------
    md("""
    ## 3. IN: matching a list

    `IN` is a shorthand for a chain of `OR`s on the same column.

    ```sql
    WHERE city IN ('Paris', 'Lyon', 'Madrid')
    -- same as: city = 'Paris' OR city = 'Lyon' OR city = 'Madrid'
    ```

    Add `NOT` to get the opposite: `city NOT IN ('Paris', 'Lyon')`. The list reads more clearly than many `OR`s, and is easy to extend.

    **Example:** customers in French or Spanish cities.
    """),
    example("SELECT name, city, country FROM customers WHERE city IN ('Paris', 'Lyon', 'Madrid')"),
    md("""
    **What to notice:** several cities appear in the result from one short condition.
    """),
    exercise("5.8", "Select the `name` and `city` of customers living in `'Dublin'`, `'Berlin'` or `'Boston'`."),
    exercise("5.9", "Select the `id`, `name` and `category_id` of products whose category is **not** one of 1, 2 or 3."),
    # --- 4. BETWEEN --------------------------------------------------------------
    md("""
    ## 4. BETWEEN: matching a range

    `x BETWEEN low AND high` is a shorter way to write `x >= low AND x <= high`. **Both ends are included.**

    ```sql
    WHERE price BETWEEN 10 AND 30
    ```

    It works for numbers, and also for dates stored as ISO text (`'YYYY-MM-DD'`).

    **Example:** orders placed in June 2024.
    """),
    example("SELECT id, customer_id, order_date FROM orders WHERE order_date BETWEEN '2024-06-01' AND '2024-06-30'"),
    md("""
    **What to notice:** the first and last day of the range are included. A `BETWEEN` on a date with a time part would
    be trickier, but plain dates behave nicely.
    """),
    exercise("5.10", "Select the `name` and `price` of products priced between 14 and 29.99 (both ends included)."),
    exercise("5.11", "Select the `id`, `product_id` and `rating` of reviews created in **2025** (`created_at` between `'2025-01-01'` and `'2025-12-31'`)."),
    # --- 5. LIKE -----------------------------------------------------------------
    md("""
    ## 5. LIKE: matching text patterns

    `=` needs the exact text. `LIKE` matches a **pattern** with two wildcards:

    * `%` stands for any number of characters (including none)
    * `_` stands for exactly one character

    | Pattern | Matches |
    |---------|---------|
    | `'A%'`  | starts with A |
    | `'%son'`| ends with son |
    | `'%mug%'` | contains mug anywhere |
    | `'_a%'` | second letter is a |

    In SQLite `LIKE` ignores upper/lower case for ordinary English letters, so `'a%'` also matches `Ava`.
    Use `NOT LIKE` for the opposite.

    **Example:** customers whose email starts with `ava`.
    """),
    example("SELECT name, email FROM customers WHERE email LIKE 'ava%'"),
    md("""
    **What to notice:** the pattern fixes only the start; whatever follows is free. Compare with `LIKE '%wilson%'`, which matches anywhere:
    """),
    example("SELECT name, email FROM customers WHERE email LIKE '%wilson%'"),
    exercise("5.12", "Select the `name` of every customer whose name **starts with** `'M'`."),
    exercise("5.13", "Select the `name` of every product whose name **contains** the letters `'ro'` (anywhere, any case)."),
    exercise("5.14", "Select the `name` of every customer whose name **ends with** `'Smith'` but whose `country` is **not** `'UK'`."),
    # --- 6. NULL -----------------------------------------------------------------
    md("""
    ## 6. NULL and IS NULL

    `NULL` means **"no value / unknown"**. It is not zero and not an empty string. Some customers have no phone number on file,
    and some products have no description: those cells hold `NULL`.

    Because `NULL` means "unknown", **any comparison with it is unknown too**, and `WHERE` only keeps rows where the condition is *true*:

    * `phone = NULL` is never true (not even for rows where phone is NULL).
    * `phone <> '+44 7000'` also skips rows where phone is NULL, since the database cannot tell whether an unknown value differs.

    To test for it, use the special operators:

    ```sql
    WHERE phone IS NULL        -- no phone number
    WHERE phone IS NOT NULL    -- has a phone number
    ```

    **Example:** first the trap, then the right way.
    """),
    example("SELECT COUNT(*) AS wrong_with_equals FROM customers WHERE phone = NULL"),
    example("SELECT name, city, phone FROM customers WHERE phone IS NULL"),
    md("""
    **What to notice:** `= NULL` finds nothing, while `IS NULL` finds all customers without a phone number.
    A related surprise: `WHERE country <> 'UK'` silently drops rows where `country` is NULL (none here, but `phone <> 'x'` would drop the NULL phones).
    """),
    exercise("5.15", "Select the `name` of every product that has **no description** (`description` is NULL)."),
    exercise("5.16", "Select the `name`, `city` and `phone` of customers from `'UK'` who **do have** a phone number."),
    exercise("5.17", "Select the `id` and `product_id` of reviews that **have a comment** (not NULL) **and** a `rating` of 1 or 2."),
    # --- 7. DISTINCT -------------------------------------------------------------
    md("""
    ## 7. DISTINCT: removing duplicates

    Many rows share the same value: lots of customers live in the same city. If you only want to know *which* cities exist, you do
    not want each repeated a dozen times. `SELECT DISTINCT` returns each different result row once.

    ```sql
    SELECT DISTINCT column1, column2
    FROM   table_name;
    ```

    * With several columns, `DISTINCT` looks at the **combination**. `DISTINCT city, country` keeps each different pair once.
    * `DISTINCT` applies to the whole row selected, not to just the first column.
    * It combines with `WHERE`: the filter runs first, then duplicates are removed.
    * `NULL` counts as one value, so NULLs are collapsed into a single row too.

    **Example:** without and with `DISTINCT` (watch the row counts).
    """),
    example("SELECT city FROM customers"),
    example("SELECT DISTINCT city FROM customers"),
    md("""
    **What to notice:** 100 customers, but only a dozen different cities. Now a combination of columns:
    """),
    example("SELECT DISTINCT country, city FROM customers ORDER BY country, city"),
    exercise("5.18", "List every **different `country`** that customers live in, each once."),
    exercise("5.19", "List the different `status` values used in the `orders` table, each once."),
    exercise("5.20", "List the different `city` values of customers from `'UK'` or `'Ireland'`, each once."),
    exercise("5.21", """
    List the different `rating` values that **have a comment** in `reviews` (comment is not NULL), each once.
    """, tip="Filter first with WHERE, DISTINCT then removes duplicates."),
    md("""
    ## Recap

    * `WHERE` keeps rows whose condition is true. Operators: `=`, `<>`, `<`, `<=`, `>`, `>=`.
    * `AND` narrows, `OR` widens, `NOT` flips. `AND` is evaluated before `OR`, so use parentheses.
    * `IN (...)` matches a list, `BETWEEN a AND b` matches a range (ends included), `LIKE` matches patterns with `%` and `_`.
    * `NULL` means "unknown". Test it with `IS NULL` / `IS NOT NULL`, never with `=`.
    * `SELECT DISTINCT` removes duplicate result rows (judged across all selected columns).

    **Common mistakes**
    * Writing `== ` instead of `=`, or `= NULL` instead of `IS NULL`.
    * Mixing `AND` and `OR` without parentheses.
    * Using double quotes around text: use single quotes.
    * Forgetting that `<>` and `NOT IN` skip rows where the column is NULL.
    * Expecting `LIKE 'M'` to match "starts with M": without `%` it only matches exactly `M`.
    * Thinking `DISTINCT city, country` is distinct per column. It is distinct per *pair*.

    Next up: **Chapter 6 · Structuring**: sorting results with `ORDER BY` and paging through them with `LIMIT`.
    """),
]
