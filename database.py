import sqlite3

conn = sqlite3.connect(
    "data/shop.db",
    check_same_thread=False
)

db = conn.cursor()

db.execute("""
CREATE TABLE IF NOT EXISTS users(
id INTEGER PRIMARY KEY AUTOINCREMENT,
telegram_id INTEGER,
username TEXT
)
""")

db.execute("""
CREATE TABLE IF NOT EXISTS orders(
id INTEGER PRIMARY KEY AUTOINCREMENT,
telegram_id INTEGER,
produk TEXT,
harga INTEGER,
status TEXT
)
""")

db.execute("""
CREATE TABLE IF NOT EXISTS products(
id INTEGER PRIMARY KEY AUTOINCREMENT,
nama TEXT,
harga INTEGER,
file TEXT
)
""")

db.execute("""
CREATE TABLE IF NOT EXISTS payments(
id INTEGER PRIMARY KEY AUTOINCREMENT,
order_id INTEGER,
user_id INTEGER,
photo TEXT,
status TEXT
)
""")

conn.commit()
