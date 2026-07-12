import sqlite3
import config

class ProductDB:
    def __init__(self):
        self.conn = sqlite3.connect(
            config.DB_NAME,
            check_same_thread=False
        )
        self.cur = self.conn.cursor()

    def tambah(self, nama, harga, file):
        self.cur.execute(
            """
            INSERT INTO products
            (nama,harga,file)
            VALUES(?,?,?)
            """,
            (nama, harga, file)
        )
        self.conn.commit()

    def semua(self):
        self.cur.execute("""
        SELECT id,nama,harga,file
        FROM products
        ORDER BY id DESC
        """)
        return self.cur.fetchall()

    def satu(self, id_produk):
        self.cur.execute("""
        SELECT id,nama,harga,file
        FROM products
        WHERE id=?
        """, (id_produk,))
        return self.cur.fetchone()

    def hapus(self, id_produk):
        self.cur.execute("""
        DELETE FROM products
        WHERE id=?
        """, (id_produk,))
        self.conn.commit()

db_produk = ProductDB()
