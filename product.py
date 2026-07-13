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

def hitung_stok(nama_file):

    import os

    path = os.path.join("files", nama_file)

    if not os.path.exists(path):
        return 0

    if jenis_produk(nama_file) != "txt":
        return 1

    with open(path, "r", encoding="utf-8") as f:
        return len([x for x in f.readlines() if x.strip()])

def ambil_akun(nama_file):

    import os

    path = os.path.join("files", nama_file)

    if not os.path.exists(path):
        return None

    with open(path, "r", encoding="utf-8") as f:
        akun = [x.strip() for x in f.readlines() if x.strip()]

    if not akun:
        return None

    akun_pertama = akun.pop(0)

    with open(path, "w", encoding="utf-8") as f:
        for a in akun:
            f.write(a + "\n")

    return akun_pertama

def jenis_produk(nama_file):

    import os

    ext = os.path.splitext(nama_file)[1].lower()

    if ext == ".txt":
        return "txt"

    return "file"

def update_nama(id_produk, nama):

    db.execute("""
    UPDATE products
    SET nama=?
    WHERE id=?
    """, (nama, id_produk))

    conn.commit()

def update_harga(id_produk, harga):

    db.execute("""
    UPDATE products
    SET harga=?
    WHERE id=?
    """, (harga, id_produk))

    conn.commit()


def update_file(id_produk, file):

    db.execute("""
    UPDATE products
    SET file=?
    WHERE id=?
    """, (file, id_produk))

    conn.commit()
