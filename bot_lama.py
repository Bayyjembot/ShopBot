import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import sqlite3
import json
import config
import product
import os
import order

bot = telebot.TeleBot(config.BOT_TOKEN)

db = sqlite3.connect(config.DB_NAME, check_same_thread=False)
cur = db.cursor()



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

    data = product.semua_produk()

    if not data:
        bot.send_message(
            c.message.chat.id,
            "📦 Belum ada produk."
        )
        return

    for p in data:

        kb = InlineKeyboardMarkup()

    kb.add(
        InlineKeyboardButton(
            "🛒 Beli",
            callback_data=f"buy_{p[0]}"
        )
    )

    bot.send_message(
        c.message.chat.id,
        f"📦 {p[1]}\n\n💰 Harga : Rp{p[2]:,}",
        reply_markup=kb
    )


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

    data = product.semua_produk()

    if not data:
        bot.send_message(
            c.message.chat.id,
            "📦 Database produk masih kosong."
        )
        return

    teks = "📦 Daftar Produk\n\n"

    for p in data:
        teks += (
            f"ID : {p[0]}\n"
            f"Nama : {p[1]}\n"
            f"Harga : Rp{p[2]:,}\n"
            f"File : {p[3]}\n\n"
        )

    bot.send_message(
        c.message.chat.id,
        teks
    )


@bot.callback_query_handler(func=lambda c: c.data == "order")
def total_order(c):

    cur.execute("SELECT COUNT(*) FROM orders")

    jumlah = cur.fetchone()[0]

    bot.send_message(
        c.message.chat.id,
        f"📊 Total Order : {jumlah}"
    )


@bot.message_handler(commands=["addproduct"])
def add_product(message):

    if message.from_user.id != config.ADMIN_ID:
        return

    config.ADMIN_STATE[message.from_user.id] = {
        "step": "nama"
    }

    bot.reply_to(
        message,
        "📦 Masukkan nama produk:"
    )

@bot.message_handler(
    func=lambda m: m.from_user.id in config.ADMIN_STATE,
    content_types=['text', 'document']
)
def admin_state(message):

    state = config.ADMIN_STATE[message.from_user.id]

    # Langkah 1 : Nama Produk
    if state["step"] == "nama":

        state["nama"] = message.text
        state["step"] = "harga"

        bot.reply_to(
            message,
            "💰 Masukkan harga produk:"
        )

        return

    # Langkah 2 : Harga
    if state["step"] == "harga":

        if not message.text.isdigit():
            bot.reply_to(
                message,
                "❌ Harga harus berupa angka!"
            )
            return

        state["harga"] = int(message.text)
        state["step"] = "file"

        bot.reply_to(
            message,
            "📄 Sekarang kirim file TXT sebagai Dokumen."
        )

        return

        # Upload file
    if state["step"] == "file":

        if message.content_type != "document":
            bot.reply_to(
                message,
                "❌ Kirim file sebagai Dokumen Telegram."
            )
            return

        file_info = bot.get_file(message.document.file_id)
        downloaded = bot.download_file(file_info.file_path)

        filename = message.document.file_name

        if not filename.endswith(".txt"):
            bot.reply_to(
                message,
                "❌ File harus berekstensi .txt"
            )
            return

        os.makedirs("files", exist_ok=True)

        path = os.path.join("files", filename)

        with open(path, "wb") as f:
            f.write(downloaded)

        product.tambah_produk(
            state["nama"],
            state["harga"],
            filename
        )

        del config.ADMIN_STATE[message.from_user.id]

        bot.reply_to(
            message,
            "✅ Produk berhasil ditambahkan."
        )

        return

@bot.callback_query_handler(func=lambda c: c.data.startswith("buy_"))
def beli_produk(c):

    produk_id = int(c.data.split("_")[1])

    data = product.produk_id(produk_id)

    if not data:
        bot.answer_callback_query(
            c.id,
            "Produk tidak ditemukan."
        )
        return

    username = c.from_user.username or "-"

    id_order = order.buat_order(
        c.from_user.id,
        username,
        produk_id
    )

    kb = InlineKeyboardMarkup()

    kb.add(
    InlineKeyboardButton(
        "📷 Upload Bukti",
        callback_data=f"upload_{id_order}"
    )
)

bot.send_message(
    c.message.chat.id,
    f"""🛒 ORDER BERHASIL

🆔 Order : #{id_order}

📦 Produk :
{data[1]}

💰 Harga :
Rp{data[2]:,}

━━━━━━━━━━━━━━

Silakan transfer ke:

💳 DANA
{config.DANA_NUMBER}

👤 {config.DANA_NAME}
""",
    reply_markup=kb
)

@bot.callback_query_handler(func=lambda c: c.data.startswith("upload_"))
def upload_bukti(c):

    order_id = int(c.data.split("_")[1])

    config.UPLOAD_STATE[c.from_user.id] = order_id

    bot.send_message(
        c.message.chat.id,
        "📷 Silakan kirim foto bukti pembayaran."
    )

print("Bot berjalan...")

bot.infinity_polling()
