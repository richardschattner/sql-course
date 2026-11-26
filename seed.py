"""Deterministic sample data for the course playground."""

import random
import sqlite3
from datetime import date, timedelta

SEED = 42

FIRST = ["Ava", "Ben", "Chloe", "Dan", "Eva", "Finn", "Grace", "Hugo", "Ivy", "Jack",
         "Kira", "Leo", "Maya", "Noah", "Olive", "Paul", "Quinn", "Rosa", "Sam", "Tara",
         "Uma", "Vic", "Wendy", "Xavier", "Yara", "Zane"]
LAST = ["Smith", "Jones", "Brown", "Taylor", "Wilson", "Davies", "Evans", "Thomas",
        "Roberts", "Walker", "Wright", "Green", "Hall", "Wood", "Clarke", "Hughes"]
CITIES = [("London", "UK"), ("Manchester", "UK"), ("Leeds", "UK"), ("Dublin", "Ireland"),
          ("Berlin", "Germany"), ("Munich", "Germany"), ("Paris", "France"),
          ("Lyon", "France"), ("Madrid", "Spain"), ("Austin", "USA"), ("Denver", "USA"),
          ("Boston", "USA")]

CATEGORIES = ["Electronics", "Books", "Home", "Sports", "Toys", "Clothing"]
PRODUCT_NAMES = {
    "Electronics": ["Headphones", "USB Cable", "Webcam", "Keyboard", "Mouse", "Monitor",
                    "Power Bank", "Speaker", "Router", "Smartwatch"],
    "Books": ["SQL Basics", "Python Handbook", "Data Stories", "Cooking 101", "Space Atlas",
              "Chess Openings", "History of Maps", "Poetry Today", "Gardening Guide",
              "Mystery Novel"],
    "Home": ["Desk Lamp", "Coffee Mug", "Cushion", "Wall Clock", "Plant Pot", "Blanket",
             "Candle Set", "Storage Box", "Doormat", "Photo Frame"],
    "Sports": ["Yoga Mat", "Dumbbells", "Water Bottle", "Football", "Tennis Racket",
               "Running Belt", "Jump Rope", "Cycling Gloves", "Swim Goggles", "Hiking Socks"],
    "Toys": ["Puzzle 500", "Building Blocks", "Board Game", "Toy Robot", "Plush Bear",
             "Card Deck", "Kite", "Play Dough", "Model Train", "Spinning Top"],
    "Clothing": ["T-Shirt", "Hoodie", "Jeans", "Rain Jacket", "Wool Scarf", "Cap", "Socks",
                 "Gloves", "Sneakers", "Belt"],
}
TAGS = ["gift", "bestseller", "eco", "new", "sale", "premium", "kids", "outdoor"]

STATUSES = ["pending", "shipped", "delivered", "cancelled"]
EVENT_TYPES = ["view", "click", "add_to_cart", "purchase", "logout", "login"]

START = date(2024, 1, 1)


def _d(rng, lo=0, hi=700, base=START):
    return (base + timedelta(days=rng.randint(lo, hi))).isoformat()


def seed(conn: sqlite3.Connection) -> None:
    rng = random.Random(SEED)
    cur = conn.cursor()

    # categories
    cur.executemany("INSERT INTO categories(id, name) VALUES (?, ?)",
                    list(enumerate(CATEGORIES, start=1)))

    # products (60): ~10 per category, some without description, a few discontinued
    products = []
    pid = 1
    for cid, cat in enumerate(CATEGORIES, start=1):
        for name in PRODUCT_NAMES[cat]:
            price = round(rng.choice([4.99, 7.5, 9.99, 14.0, 19.99, 24.5, 29.99, 49.0, 79.99, 129.0]), 2)
            stock = rng.randint(0, 200)
            discontinued = 1 if rng.random() < 0.08 else 0
            desc = None if rng.random() < 0.25 else f"{name} - great quality {cat.lower()} item."
            products.append((pid, name, cid, price, stock, discontinued, desc))
            pid += 1
    cur.executemany("INSERT INTO products VALUES (?,?,?,?,?,?,?)", products)

    # customers (100): repeated cities, some without phone
    customers = []
    used = set()
    for cid in range(1, 101):
        while True:
            fn, ln = rng.choice(FIRST), rng.choice(LAST)
            if (fn, ln) not in used:
                used.add((fn, ln))
                break
        city, country = rng.choice(CITIES)
        email = f"{fn.lower()}.{ln.lower()}@example.com"
        phone = None if rng.random() < 0.3 else f"+44 7{rng.randint(100, 999)} {rng.randint(100000, 999999)}"
        customers.append((cid, f"{fn} {ln}", email, city, country, _d(rng, 0, 400), phone))
    cur.executemany("INSERT INTO customers VALUES (?,?,?,?,?,?,?)", customers)

    # orders (500): customers 86-100 never order; products 53-60 never ordered
    orderers = list(range(1, 86))
    orderable = list(range(1, 53))
    orders, items = [], []
    for oid in range(1, 501):
        cust = rng.choice(orderers)
        status = rng.choices(STATUSES, weights=[10, 20, 60, 10])[0]
        orders.append((oid, cust, _d(rng, 30, 700), status))
        for p in rng.sample(orderable, rng.randint(1, 5)):
            price = next(x[3] for x in products if x[0] == p)
            items.append((oid, p, rng.randint(1, 4), price))
    cur.executemany("INSERT INTO orders VALUES (?,?,?,?)", orders)
    cur.executemany("INSERT INTO order_items VALUES (?,?,?,?)", items)

    # reviews (~300): only for products 1-45, so some products have no reviews
    reviews, seen = [], set()
    rid = 1
    comments = ["Loved it", "Okay for the price", "Not what I expected", "Would buy again",
                "Arrived late", None, None]
    while len(reviews) < 300:
        p, c = rng.randint(1, 45), rng.choice(orderers)
        if (p, c) in seen:
            continue
        seen.add((p, c))
        reviews.append((rid, p, c, rng.choices([1, 2, 3, 4, 5], weights=[5, 8, 17, 35, 35])[0],
                        rng.choice(comments), _d(rng, 60, 700)))
        rid += 1
    cur.executemany("INSERT INTO reviews VALUES (?,?,?,?,?,?)", reviews)

    # tags
    cur.executemany("INSERT INTO tags(id, name) VALUES (?, ?)", list(enumerate(TAGS, start=1)))
    pt = set()
    for p in range(1, 61):
        for t in rng.sample(range(1, len(TAGS) + 1), rng.randint(0, 3)):
            pt.add((p, t))
    cur.executemany("INSERT INTO product_tags VALUES (?,?)", sorted(pt))

    # employees (30): 4 levels. Some NULL salaries (interns). Salary ties on purpose.
    emp = [(1, "Margaret Hale", "CEO", "Executive", 250000, None, "2015-01-05")]
    depts = ["Engineering", "Sales", "Support", "Finance"]
    nid = 2
    heads = {}
    for d in depts:                                    # level 2: directors
        emp.append((nid, f"{rng.choice(FIRST)} {rng.choice(LAST)}", f"Director of {d}", d,
                    150000, 1, _d(rng, 0, 400, date(2016, 1, 1))))
        heads[d] = nid
        nid += 1
    managers = []
    for d in depts:                                    # level 3: two managers per dept
        for _ in range(2):
            emp.append((nid, f"{rng.choice(FIRST)} {rng.choice(LAST)}", f"{d} Manager", d,
                        rng.choice([95000, 95000, 100000, 105000]), heads[d],
                        _d(rng, 0, 800, date(2018, 1, 1))))
            managers.append((nid, d))
            nid += 1
    while nid <= 30:                                   # level 4: staff
        m, d = rng.choice(managers)
        intern = rng.random() < 0.15
        emp.append((nid, f"{rng.choice(FIRST)} {rng.choice(LAST)}",
                    "Intern" if intern else f"{d} Specialist", d,
                    None if intern else rng.choice([48000, 52000, 52000, 56000, 60000, 64000, 70000]),
                    m, _d(rng, 0, 1500, date(2020, 1, 1))))
        nid += 1
    cur.executemany("INSERT INTO employees VALUES (?,?,?,?,?,?,?)", emp)

    # legacy_sales_flat: same customers/products repeated, with a few inconsistencies
    flat_c = [("Alice Ray", "alice@example.com", "London"), ("Bob Stone", "bob@example.com", "Leeds"),
              ("Cara Lund", "cara@example.com", "Berlin"), ("Dev Patel", "dev@example.com", "Austin"),
              ("Elena Cruz", "elena@example.com", "Madrid")]
    flat_p = [("Desk Lamp", "Home", 24.5), ("SQL Basics", "Books", 29.99),
              ("Yoga Mat", "Sports", 19.99), ("Headphones", "Electronics", 79.99),
              ("Board Game", "Toys", 29.99)]
    flat = []
    for sid in range(1, 41):
        c, p = rng.choice(flat_c), rng.choice(flat_p)
        flat.append([sid, c[0], c[1], c[2], p[0], p[1], p[2], rng.randint(1, 3), _d(rng, 0, 400)])
    # Deliberate inconsistencies (always differ from the original value, whichever row was drawn)
    flat[6][2] = flat[6][2].replace("@example.com", "@work.example.com")  # same customer, different email
    flat[11][6] = round(flat[11][6] + 2, 2)      # same product, different price
    flat[19][3] = flat[19][3][:-1]               # typo in a city name
    flat[27][5] = flat[27][5].lower()            # inconsistent category capitalisation
    cur.executemany("INSERT INTO legacy_sales_flat VALUES (?,?,?,?,?,?,?,?,?)", flat)

    # big_events: 200k rows
    rows = []
    for i in range(1, 200_001):
        rows.append((i, rng.randint(1, 5000), rng.choice(EVENT_TYPES),
                     _d(rng, 0, 700), round(rng.random() * 100, 2)))
    cur.executemany("INSERT INTO big_events VALUES (?,?,?,?,?)", rows)

    conn.commit()
