-- Schema for the course playground: a small online store plus company staff.
-- Rebuilt from scratch by build_db.py

PRAGMA foreign_keys = ON;

CREATE TABLE categories (
    id    INTEGER PRIMARY KEY,
    name  TEXT NOT NULL UNIQUE
);

CREATE TABLE products (
    id            INTEGER PRIMARY KEY,
    name          TEXT NOT NULL,
    category_id   INTEGER NOT NULL REFERENCES categories(id),
    price         REAL NOT NULL CHECK (price >= 0),
    stock         INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0),
    discontinued  INTEGER NOT NULL DEFAULT 0 CHECK (discontinued IN (0, 1)),
    description   TEXT                       -- NULL for some products
);

CREATE TABLE customers (
    id           INTEGER PRIMARY KEY,
    name         TEXT NOT NULL,
    email        TEXT NOT NULL UNIQUE,
    city         TEXT NOT NULL,
    country      TEXT NOT NULL,
    signup_date  TEXT NOT NULL,              -- ISO date 'YYYY-MM-DD'
    phone        TEXT                        -- NULL for some customers
);

CREATE TABLE orders (
    id           INTEGER PRIMARY KEY,
    customer_id  INTEGER NOT NULL REFERENCES customers(id),
    order_date   TEXT NOT NULL,              -- ISO date 'YYYY-MM-DD'
    status       TEXT NOT NULL CHECK (status IN ('pending', 'shipped', 'delivered', 'cancelled'))
);

-- Junction table: many-to-many between orders and products
CREATE TABLE order_items (
    order_id    INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    product_id  INTEGER NOT NULL REFERENCES products(id),
    quantity    INTEGER NOT NULL CHECK (quantity > 0),
    unit_price  REAL NOT NULL,               -- price at time of purchase
    PRIMARY KEY (order_id, product_id)
);

CREATE TABLE reviews (
    id           INTEGER PRIMARY KEY,
    product_id   INTEGER NOT NULL REFERENCES products(id),
    customer_id  INTEGER NOT NULL REFERENCES customers(id),
    rating       INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment      TEXT,                       -- NULL when no comment was written
    created_at   TEXT NOT NULL
);

CREATE TABLE tags (
    id    INTEGER PRIMARY KEY,
    name  TEXT NOT NULL UNIQUE
);

-- Second many-to-many: products <-> tags
CREATE TABLE product_tags (
    product_id  INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    tag_id      INTEGER NOT NULL REFERENCES tags(id) ON DELETE CASCADE,
    PRIMARY KEY (product_id, tag_id)
);

CREATE TABLE employees (
    id          INTEGER PRIMARY KEY,
    name        TEXT NOT NULL,
    title       TEXT NOT NULL,
    department  TEXT NOT NULL,
    salary      INTEGER,                     -- NULL for a few (e.g. interns)
    manager_id  INTEGER REFERENCES employees(id),  -- NULL for the CEO (self join)
    hire_date   TEXT NOT NULL
);

-- Deliberately denormalized: used in the normalization chapter.
CREATE TABLE legacy_sales_flat (
    sale_id           INTEGER PRIMARY KEY,
    customer_name     TEXT,
    customer_email    TEXT,
    customer_city     TEXT,
    product_name      TEXT,
    product_category  TEXT,
    product_price     REAL,
    quantity          INTEGER,
    sale_date         TEXT
);

-- Large table (generated) so index effects are measurable in the performance chapter.
CREATE TABLE big_events (
    id          INTEGER PRIMARY KEY,
    user_id     INTEGER NOT NULL,
    event_type  TEXT NOT NULL,
    created_at  TEXT NOT NULL,
    value       REAL NOT NULL
);
