from ..exercise import Ex, columns, expect_integrity_error, expect_ok, first_problem, scalar, tables, try_stmt


def _need(conn, table: str, *cols: str):
    if table not in tables(conn):
        return f"There is no table called `{table}`. Check the spelling and that your CREATE TABLE ran."
    have = columns(conn, table)
    for c in cols:
        if c not in have:
            return f"`{table}` has no column `{c}`. It has: {', '.join(have)}."
    return None


def _v31(conn, sql):
    bad = _need(conn, "warehouses", "id", "name")
    if bad:
        return bad
    if not columns(conn, "warehouses")["id"][5]:
        return "`id` is not a primary key yet."
    conn.execute("INSERT INTO warehouses (id, name) VALUES (1, 'North')")
    return expect_integrity_error(conn, "INSERT INTO warehouses (id, name) VALUES (1, 'South')",
                                  "A second row with the same id")


def _v32(conn, sql):
    bad = _need(conn, "enrollments", "student_id", "course_id")
    if bad:
        return bad
    conn.execute("INSERT INTO enrollments VALUES (1, 10)")
    return first_problem(
        expect_integrity_error(conn, "INSERT INTO enrollments VALUES (1, 10)", "The same student/course pair twice"),
        expect_ok(conn, "INSERT INTO enrollments VALUES (1, 11)", "The same student in another course"),
        expect_ok(conn, "INSERT INTO enrollments VALUES (2, 10)", "Another student in the same course"),
    )


def _v33(conn, sql):
    if scalar(conn, "SELECT COUNT(*) FROM notes") != 3:
        return "`notes` should now hold 3 rows (the two old ones plus yours)."
    if scalar(conn, "SELECT COUNT(*) FROM notes WHERE body = 'hello'") != 1:
        return "There should be exactly one note with the body 'hello'."
    return None


def _v34(conn, sql):
    bad = _need(conn, "members", "id", "name", "nickname")
    if bad:
        return bad
    return first_problem(
        None if columns(conn, "members")["id"][5] else "`id` should be the primary key.",
        expect_integrity_error(conn, "INSERT INTO members (name) VALUES (NULL)", "A member without a name"),
        expect_ok(conn, "INSERT INTO members (name) VALUES ('Ana')", "A member without a nickname"),
    )


def _v35(conn, sql):
    bad = _need(conn, "tasks", "id", "title", "status")
    if bad:
        return bad
    conn.execute("INSERT INTO tasks (title) VALUES ('write')")
    return first_problem(
        None if scalar(conn, "SELECT status FROM tasks") == "open"
        else "A task inserted without a status should get 'open'. Add a DEFAULT.",
        expect_integrity_error(conn, "INSERT INTO tasks (title, status) VALUES ('x', NULL)", "A task with status NULL"),
        expect_integrity_error(conn, "INSERT INTO tasks (title) VALUES (NULL)", "A task without a title"),
    )


def _v36(conn, sql):
    bad = _need(conn, "seats", "id", "row_no")
    if bad:
        return bad
    return first_problem(
        expect_ok(conn, "INSERT INTO seats (row_no) VALUES (1)", "Row 1"),
        expect_ok(conn, "INSERT INTO seats (row_no) VALUES (30)", "Row 30"),
        expect_integrity_error(conn, "INSERT INTO seats (row_no) VALUES (0)", "Row 0"),
        expect_integrity_error(conn, "INSERT INTO seats (row_no) VALUES (31)", "Row 31"),
        expect_integrity_error(conn, "INSERT INTO seats (row_no) VALUES (NULL)", "A seat without a row number"),
    )


def _v37(conn, sql):
    bad = _need(conn, "accounts", "id", "email", "display_name")
    if bad:
        return bad
    conn.execute("INSERT INTO accounts (email, display_name) VALUES ('a@x.com', 'Ann')")
    return first_problem(
        expect_integrity_error(conn, "INSERT INTO accounts (email) VALUES ('a@x.com')", "A repeated email"),
        expect_integrity_error(conn, "INSERT INTO accounts (email) VALUES (NULL)", "An account without an email"),
        expect_ok(conn, "INSERT INTO accounts (email, display_name) VALUES ('b@x.com', 'Ann')",
                  "A different email with the same display name"),
    )


def _v38(conn, sql):
    bad = _need(conn, "timetable", "id", "teacher", "slot", "subject")
    if bad:
        return bad
    conn.execute("INSERT INTO timetable (teacher, slot, subject) VALUES ('Ng', 'Mon 09:00', 'Maths')")
    return first_problem(
        expect_integrity_error(conn, "INSERT INTO timetable (teacher, slot, subject) VALUES ('Ng', 'Mon 09:00', 'Art')",
                               "The same teacher in the same slot twice"),
        expect_ok(conn, "INSERT INTO timetable (teacher, slot, subject) VALUES ('Ng', 'Mon 10:00', 'Art')",
                  "The same teacher in another slot"),
        expect_ok(conn, "INSERT INTO timetable (teacher, slot, subject) VALUES ('Li', 'Mon 09:00', 'Art')",
                  "Another teacher in the same slot"),
        expect_integrity_error(conn, "INSERT INTO timetable (slot) VALUES ('Tue 09:00')", "A row without a teacher"),
    )


def _v39(conn, sql):
    bad = _need(conn, "vouchers", "id", "code")
    if bad:
        return bad
    conn.execute("INSERT INTO vouchers (code) VALUES ('ABC')")
    first = expect_integrity_error(conn, "INSERT INTO vouchers (code) VALUES ('ABC')", "A repeated code")
    if first:
        return first
    conn.execute("INSERT INTO vouchers (code) VALUES (NULL)")
    return expect_ok(conn, "INSERT INTO vouchers (code) VALUES (NULL)",
                     "A second voucher without a code (do not add NOT NULL)")


def _parent_child(conn, parent, child, fk, cascade):
    bad = first_problem(_need(conn, parent, "id", "name"), _need(conn, child, "id", fk))
    if bad:
        return bad
    conn.execute(f"INSERT INTO {parent} (id, name) VALUES (1, 'p')")
    ins = f"INSERT INTO {child} (title, {fk}) VALUES ('c', %d)" if child == "books" else f"INSERT INTO {child} (body, {fk}) VALUES ('c', %d)"
    problem = first_problem(
        expect_ok(conn, ins % 1, f"A row in `{child}` pointing at an existing parent"),
        expect_integrity_error(conn, ins % 99, f"A row in `{child}` pointing at a parent that does not exist"),
    )
    if problem:
        return problem
    conn.execute(ins % 1)
    if cascade:
        err = try_stmt(conn, f"DELETE FROM {parent} WHERE id = 1")
        if err:
            return f"Deleting a {parent} row that still has {child} fails ({err}). Add ON DELETE CASCADE to the foreign key."
        conn.execute(f"DELETE FROM {parent} WHERE id = 1")
        if scalar(conn, f"SELECT COUNT(*) FROM {child}") != 0:
            return f"Deleting the {parent} row should delete its {child} automatically (ON DELETE CASCADE)."
        return None
    return None


def _v310(conn, sql):
    return _parent_child(conn, "authors", "books", "author_id", cascade=False)


def _v311(conn, sql):
    return _parent_child(conn, "forums", "posts", "forum_id", cascade=True)


def _v312(conn, sql):
    if scalar(conn, "SELECT COUNT(*) FROM customers WHERE id = 1"):
        return "Customer 1 still exists."
    left = scalar(conn, "SELECT COUNT(*) FROM orders WHERE customer_id = 1") + \
        scalar(conn, "SELECT COUNT(*) FROM reviews WHERE customer_id = 1")
    if left:
        return "Some orders or reviews of customer 1 are still there."
    from ..exercise import baseline_scalar
    for table, where in (("customers", "id <> 1"), ("orders", "customer_id <> 1"), ("reviews", "customer_id <> 1")):
        if scalar(conn, f"SELECT COUNT(*) FROM {table} WHERE {where}") != baseline_scalar(f"SELECT COUNT(*) FROM {table} WHERE {where}"):
            return f"Rows of other customers in `{table}` were deleted too. Restrict your DELETEs with WHERE."
    if scalar(conn, "SELECT COUNT(*) FROM order_items WHERE order_id NOT IN (SELECT id FROM orders)"):
        return "Some order_items point at orders that no longer exist."
    return None


EXERCISES = [
    Ex("3.1", "CREATE TABLE warehouses (id INTEGER PRIMARY KEY, name TEXT);", kind="state", verify=_v31),
    Ex("3.2", "CREATE TABLE enrollments (student_id INTEGER, course_id INTEGER, PRIMARY KEY (student_id, course_id));",
       kind="state", verify=_v32),
    Ex("3.3", "INSERT INTO notes (body) VALUES ('hello');", kind="state",
       setup="CREATE TABLE notes (id INTEGER PRIMARY KEY, body TEXT);"
             "INSERT INTO notes (body) VALUES ('a'), ('b');", verify=_v33,
       hint="Name only the body column: INSERT INTO notes (body) VALUES (...)."),
    Ex("3.4", "CREATE TABLE members (id INTEGER PRIMARY KEY, name TEXT NOT NULL, nickname TEXT);",
       kind="state", verify=_v34),
    Ex("3.5", "CREATE TABLE tasks (id INTEGER PRIMARY KEY, title TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'open');",
       kind="state", verify=_v35),
    Ex("3.6", "CREATE TABLE seats (id INTEGER PRIMARY KEY, row_no INTEGER NOT NULL CHECK (row_no BETWEEN 1 AND 30));",
       kind="state", verify=_v36),
    Ex("3.7", "CREATE TABLE accounts (id INTEGER PRIMARY KEY, email TEXT NOT NULL UNIQUE, display_name TEXT);",
       kind="state", verify=_v37),
    Ex("3.8", "CREATE TABLE timetable (id INTEGER PRIMARY KEY, teacher TEXT NOT NULL, slot TEXT NOT NULL, subject TEXT,"
              " UNIQUE (teacher, slot));", kind="state", verify=_v38,
       hint="The rule must cover the pair (teacher, slot), not each column alone."),
    Ex("3.9", "CREATE TABLE vouchers (id INTEGER PRIMARY KEY, code TEXT UNIQUE);", kind="state", verify=_v39),
    Ex("3.10", "CREATE TABLE authors (id INTEGER PRIMARY KEY, name TEXT NOT NULL);"
               "CREATE TABLE books (id INTEGER PRIMARY KEY, title TEXT NOT NULL,"
               " author_id INTEGER NOT NULL REFERENCES authors(id));", kind="state", verify=_v310,
       hint="author_id INTEGER NOT NULL REFERENCES authors(id)"),
    Ex("3.11", "CREATE TABLE forums (id INTEGER PRIMARY KEY, name TEXT NOT NULL);"
               "CREATE TABLE posts (id INTEGER PRIMARY KEY, body TEXT NOT NULL,"
               " forum_id INTEGER NOT NULL REFERENCES forums(id) ON DELETE CASCADE);", kind="state", verify=_v311),
    Ex("3.12", "DELETE FROM reviews WHERE customer_id = 1;"
               "DELETE FROM orders WHERE customer_id = 1;"
               "DELETE FROM customers WHERE id = 1;", kind="state", verify=_v312,
       hint="Delete reviews and orders of customer 1 before the customer."),
]
