import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import sqlite3
import json
import config

bot = telebot.TeleBot(config.BOT_TOKEN)

db = sqlite3.connect(config.DB_NAME, check_same_thread=False)
cur = db.cursor()


def load_products():
    with open("data/products.json", "r", encoding="utf-8") as f:
        return json.load(f)


@bot.message_handler(commands=["start"])
def start(message):
    kb = InlineKeyboardMarkup()
    kb.add(
        InlineKeyboardButton("🛒 Produk", callback_data="produk")
    )

    bot.send_message(
        message.chat.id,
        f"Selamat datang di {config.STORE_NAME}",
        reply_markup=kb
    )


@bot.callback_query_handler(func=lambda c: c.data == "produk")
def produk(c):

    produk = load_products()

    teks = "📦 Daftar Produk\n\n"

    for p in produk:
        teks += f"{p['id']}. {p['nama']}\n"
        teks += f"Harga : Rp{p['harga']:,}\n\n"

    bot.send_message(c.message.chat.id, teks)


# ===========================
# PANEL ADMIN
# ===========================

@bot.message_handler(commands=["admin"])
def admin(message):

    if message.from_user.id != config.ADMIN_ID:
        bot.reply_to(message, "❌ Kamu bukan admin.")
        return

    kb = InlineKeyboardMarkup()

    kb.add(
        InlineKeyboardButton("➕ Tambah Produk", callback_data="tambah")
    )

    kb.add(
        InlineKeyboardButton("📦 Daftar Produk", callback_data="list")
    )

    kb.add(
        InlineKeyboardButton("📊 Total Order", callback_data="order")
    )

    bot.send_message(
        message.chat.id,
        "👤 PANEL ADMIN",
        reply_markup=kb
    )


@bot.callback_query_handler(func=lambda c: c.data == "list")
def list_produk(c):

    produk = load_products()

    teks = "📦 Produk\n\n"

    for p in produk:
        teks += f"ID : {p['id']}\n"
        teks += f"Nama : {p['nama']}\n"
        teks += f"Harga : Rp{p['harga']:,}\n\n"

    bot.send_message(c.message.chat.id, teks)


@bot.callback_query_handler(func=lambda c: c.data == "order")
def total_order(c):

    cur.execute("SELECT COUNT(*) FROM orders")

    jumlah = cur.fetchone()[0]

    bot.send_message(
        c.message.chat.id,
        f"📊 Total Order : {jumlah}"
    )


print("Bot berjalan...")

bot.infinity_polling()
