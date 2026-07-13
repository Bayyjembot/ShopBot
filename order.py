import sqlite3
import config

conn = sqlite3.connect(
    config.DB_NAME,
    check_same_thread=False
)

db = conn.cursor()


def buat_order(user_id, username, produk_id):

    db.execute(
        """
        INSERT INTO orders
        (telegram_id,username,produk_id,status)
        VALUES(?,?,?,?)
        """,
        (
            user_id,
            username,
            produk_id,
            "MENUNGGU PEMBAYARAN"
        )
    )

    conn.commit()

    return db.lastrowid

def semua_order():

    db.execute("""
    SELECT
        orders.id,
        orders.telegram_id,
        orders.username,
        products.nama,
        products.harga,
        orders.status
    FROM orders
    JOIN products
    ON orders.produk_id = products.id
    ORDER BY orders.id DESC
    """)

    return db.fetchall()

def update_status(id_order, status):

    db.execute(
        """
        UPDATE orders
        SET status=?
        WHERE id=?
        """,
        (
            status,
            id_order
        )
    )

    conn.commit()

def detail_order(id_order):

    db.execute("""
    SELECT
        orders.telegram_id,
        orders.produk_id,
        products.file
    FROM orders
    JOIN products
    ON orders.produk_id = products.id
    WHERE orders.id = ?
    """, (id_order,))

    return db.fetchone()
