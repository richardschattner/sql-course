# SQL course companion (SQLite + Jupyter + uv)

Local practice notebooks for the Boot.dev SQL course. One notebook per chapter, one example database,
and automatic checking of your exercise answers. Results will not match Boot.dev's exercises exactly, but every
concept in the syllabus has a worked example and exercises you can run here.

## Setup

```bash
uv sync                  # install dependencies
uv run jupyter lab       # open JupyterLab, then open notebooks/01_introduction.ipynb
```

`playground.db` is created automatically the first time a notebook runs. To rebuild it by hand
(this always gives identical data): `uv run python build_db.py`.

## Chapters

| # | Notebook | Topics |
|---|----------|--------|
| 1 | `01_introduction` | What SQL is, relational databases, exploring a database |
| 2 | `02_tables` | CREATE TABLE, data types, ALTER/DROP, schema design |
| 3 | `03_constraints` | Primary/foreign keys, NOT NULL, UNIQUE, CHECK, DEFAULT |
| 4 | `04_crud` | INSERT, SELECT, UPDATE, DELETE, intro to ORMs |
| 5 | `05_basic_queries` | WHERE, AND/OR/NOT, IN, BETWEEN, LIKE, NULL, DISTINCT |
| 6 | `06_structuring` | ORDER BY, LIMIT, OFFSET |
| 7 | `07_aggregations` | COUNT/SUM/AVG/MIN/MAX, GROUP BY, HAVING |
| 8 | `08_subqueries` | Subqueries, EXISTS, CTEs (WITH) |
| 9 | `09_normalization` | Duplication problems, 1NF/2NF/3NF |
| 10 | `10_joins` | INNER/LEFT joins, many-to-many, self join |
| 11 | `11_performance` | EXPLAIN QUERY PLAN, indexes, N+1 |

## How a notebook works

1. Read the short explanation of a concept.
2. Run the worked example (`q(...)` runs a query against `playground.db` and shows a table).
3. Write your answer in the exercise cell (a string that starts out as `-- your SQL here`).
4. Run the cell below it. You get ✅ (correct), ❌ with a hint, or ⬜ (not attempted yet).

Chapters that change data or structure use `sb = Sandbox()`, an in-memory copy of the database. The real
`playground.db` is never modified, and re-running `Sandbox()` gives you a fresh copy.

## The database

A small online store plus company staff: `customers`, `products`, `categories`, `orders`, `order_items`,
`reviews`, `tags`, `product_tags`, `employees`. Two special tables: `legacy_sales_flat` (deliberately
denormalized, for chapter 9) and `big_events` (200,000 rows, for chapter 11). Customers with no orders, products
never ordered, NULLs and ties are all there on purpose so the concepts have something to show. The schema is in
`schema.sql` and the data generator (seeded, so deterministic) in `seed.py`.

## Project layout

```
schema.sql, seed.py, build_db.py   database definition and generator
course/                            helpers used by notebooks (q, Sandbox, check)
course/solutions/                  reference solutions, kept out of the notebooks
tools/content/                     the notebook text, as Python (md / example / exercise)
tools/make_notebooks.py            regenerates notebooks/*.ipynb from tools/content/
tests/                             pytest: solutions pass, notebooks run unsolved and solved
```

To edit a notebook's text, change the file in `tools/content/` and run `uv run python tools/make_notebooks.py`
(optionally with chapter numbers, e.g. `... 04 05`). Run the tests with `uv run pytest`.
