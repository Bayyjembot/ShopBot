import sqlite3
import config

conn = sqlite3.connect(
    config.DB_NAME,
    check_same_thread=False
)

db = conn.cursor()


def tambah_produk(nama, harga, file):
    db.execute(
        """
        INSERT INTO products
        (nama,harga,file)
        VALUES(?,?,?)
        """,
        (nama, harga, file)
    )
    conn.commit()


def semua_produk():
    db.execute("""
    SELECT id,nama,harga,file
    FROM products
    ORDER BY id DESC
    """)
    return db.fetchall()


def produk_id(id_produk):
    db.execute("""
    SELECT id,nama,harga,file
    FROM products
    WHERE id=?
    """, (id_produk,))
    return db.fetchone()


def hapus_produk(id_produk):
    db.execute("""
    DELETE FROM products
    WHERE id=?
    """, (id_produk,))
    conn.commit()
