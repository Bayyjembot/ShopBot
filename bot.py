import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import sqlite3
import config
import product
import order
import os
import admin

bot = telebot.TeleBot(config.BOT_TOKEN)

db = sqlite3.connect(
    config.DB_NAME,
    check_same_thread=False
)
cur = db.cursor()


@bot.message_handler(commands=["start"])
def start(message):

    kb = InlineKeyboardMarkup()

    kb.add(
        InlineKeyboardButton(
            "🛒 Produk",
            callback_data="produk"
        )
    )

    if message.from_user.id == config.ADMIN_ID:

        kb.add(
            InlineKeyboardButton(
                "📊 Dashboard",
                callback_data="dashboard"
            )
        )

        kb.add(
            InlineKeyboardButton(
                "📋 Orders",
                callback_data="orders"
            )
        )

    bot.send_message(
        message.chat.id,
        f"Selamat datang di {config.STORE_NAME}",
        reply_markup=kb
    )

    if message.from_user.id == config.ADMIN_ID:
        admin.menu_admin(bot, message.chat.id)

@bot.callback_query_handler(func=lambda c: c.data == "produk")
def daftar_produk(c):

    data = product.semua_produk()

    if not data:
        bot.send_message(
            c.message.chat.id,
            "📦 Belum ada produk."
        )
        return

    for p in data:

        kb = InlineKeyboardMarkup()
        stok = product.hitung_stok(p[3])

        kb.row(
            InlineKeyboardButton(
            "🛒 Beli",
            callback_data=f"buy_{p[0]}"
        )
    )

    if c.from_user.id == config.ADMIN_ID:

        kb.row(
            InlineKeyboardButton(
                "✏️ Edit",
                callback_data=f"edit_{p[0]}"
            ),
            InlineKeyboardButton(
                "🗑 Hapus",
                callback_data=f"hapus_{p[0]}"
            )
        )

    bot.send_message(
        c.message.chat.id,
        f"""📦 {p[1]}

💰 Harga : Rp{p[2]:,}

📦 Stok : {stok} akun""",
        reply_markup=kb
    )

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

    username = (
        "@" + c.from_user.username
        if c.from_user.username
        else c.from_user.first_name
    )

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

📦 Produk : {data[1]}

💰 Harga : Rp{data[2]:,}

━━━━━━━━━━━━━━

Silakan transfer ke:

💳 {config.PAYMENT}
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

@bot.message_handler(content_types=['photo'])
def terima_bukti(message):

    if message.from_user.id not in config.UPLOAD_STATE:
        return

    order_id = config.UPLOAD_STATE[message.from_user.id]

    del config.UPLOAD_STATE[message.from_user.id]

    username = message.from_user.username or "-"

    kb = InlineKeyboardMarkup()

    kb.row(
        InlineKeyboardButton(
            "✅ Approve",
            callback_data=f"approve_{order_id}"
        ),
        InlineKeyboardButton(
            "❌ Tolak",
            callback_data=f"reject_{order_id}"
        )
    )

    bot.send_photo(
        config.ADMIN_ID,
        message.photo[-1].file_id,
        caption=f"""🧾 BUKTI PEMBAYARAN

Order : #{order_id}

User : @{username}
ID : {message.from_user.id}
""",
        reply_markup=kb
    )

    bot.reply_to(
        message,
        "✅ Bukti pembayaran berhasil dikirim ke admin."
    )

@bot.callback_query_handler(func=lambda c: c.data.startswith("approve_"))
def approve(c):

    order_id = int(c.data.split("_")[1])

    data = order.detail_order(order_id)

    if not data:
        bot.answer_callback_query(
            c.id,
            "Order tidak ditemukan."
        )
        return

    user_id = data[0]
    nama_file = data[2]

    path = os.path.join("files", nama_file)

    if not os.path.exists(path):

        bot.send_message(
            c.message.chat.id,
            "❌ File tidak ditemukan."
        )
        return

    if product.jenis_produk(nama_file) == "txt":

        akun = product.ambil_akun(nama_file)

        if akun is None:

            bot.send_message(
                c.message.chat.id,
                "❌ Stok produk habis."
            )
            return

        bot.send_message(
            user_id,
            f"""✅ Pembayaran diterima.

Berikut akun Anda:

{akun}

Terima kasih telah berbelanja."""
        )

    else:

        with open(path, "rb") as f:

            bot.send_document(
                user_id,
                f,
                caption="✅ Pembayaran diterima.\n\nTerima kasih telah berbelanja."
            )

    order.update_status(
        order_id,
        "SELESAI"
    )

    bot.edit_message_caption(
        chat_id=c.message.chat.id,
        message_id=c.message.message_id,
        caption=c.message.caption + "\n\n✅ PEMBAYARAN DISETUJUI"
    )

    bot.answer_callback_query(
        c.id,
        "Berhasil."
    )

@bot.callback_query_handler(func=lambda c: c.data.startswith("hapus_"))
def hapus_produk(c):

    if c.from_user.id != config.ADMIN_ID:
        bot.answer_callback_query(
            c.id,
            "❌ Kamu bukan admin."
        )
        return

    produk_id = int(c.data.split("_")[1])

    data = product.produk_id(produk_id)

    if not data:
        bot.answer_callback_query(
            c.id,
            "Produk tidak ditemukan."
        )
        return

    product.hapus_produk(produk_id)

    bot.edit_message_text(
        f"""🗑 Produk berhasil dihapus.

📦 {data[1]}""",
        c.message.chat.id,
        c.message.message_id
    )

    bot.answer_callback_query(
        c.id,
        "Berhasil dihapus."
    )

@bot.callback_query_handler(func=lambda c: c.data == "dashboard")
def dashboard(c):

    if c.from_user.id != config.ADMIN_ID:
        return

    total_produk = len(product.semua_produk())
    total_order = len(order.semua_order())

    kb = InlineKeyboardMarkup()

    kb.row(
        InlineKeyboardButton(
            "➕ Tambah Produk",
            callback_data="add_product"
        )
    )

    kb.row(
        InlineKeyboardButton(
            "📋 Orders",
            callback_data="orders"
        )
    )

    bot.send_message(
        c.message.chat.id,
        f"""📊 DASHBOARD ADMIN

📦 Total Produk : {total_produk}

🛒 Total Order : {total_order}
""",
        reply_markup=kb
    )

@bot.callback_query_handler(func=lambda c: c.data == "add_product")
def add_product(c):

    if c.from_user.id != config.ADMIN_ID:
        return

    config.ADMIN_STATE[c.from_user.id] = {
        "step": "nama"
    }

    bot.send_message(
        c.message.chat.id,
        "📦 Masukkan nama produk:"
    )

@bot.message_handler(func=lambda m: m.from_user.id in config.ADMIN_STATE or m.from_user.id in config.EDIT_STATE)
def admin_input(message):

    # ===== EDIT PRODUK =====
    if message.from_user.id in config.EDIT_STATE:

        state = config.EDIT_STATE[message.from_user.id]

        if state["mode"] == "nama":

            product.update_nama(
                state["id"],
                message.text
            )

            del config.EDIT_STATE[message.from_user.id]

            bot.reply_to(
                message,
                "✅ Nama produk berhasil diubah."
            )

            return

        # ===== TAMBAH PRODUK =====
    if message.from_user.id not in config.ADMIN_STATE:
        return

    state = config.ADMIN_STATE[message.from_user.id]

    if state["step"] == "nama":

        state["nama"] = message.text
        state["step"] = "harga"

        bot.reply_to(
            message,
            "💰 Masukkan harga produk:"
        )

    elif state["step"] == "harga":

        if not message.text.isdigit():

            bot.reply_to(
                message,
                "❌ Harga harus berupa angka."
            )
            return

        state["harga"] = int(message.text)
        state["step"] = "file"

        bot.reply_to(
            message,
            "📄 Sekarang kirim file TXT/CONF sebagai Dokumen."
        )

@bot.message_handler(content_types=["document"])
def admin_file(message):

    if message.from_user.id not in config.ADMIN_STATE:
        return

    state = config.ADMIN_STATE[message.from_user.id]

    if state["step"] != "file":
        return

    file_info = bot.get_file(message.document.file_id)

    data = bot.download_file(file_info.file_path)

    os.makedirs("files", exist_ok=True)

    nama_file = message.document.file_name

    path = os.path.join("files", nama_file)

    with open(path, "wb") as f:
        f.write(data)

    cur.execute(
        """
        INSERT INTO products
        (nama,harga,file)
        VALUES(?,?,?)
        """,
        (
            state["nama"],
            state["harga"],
            nama_file
        )
    )

    db.commit()

    del config.ADMIN_STATE[message.from_user.id]

    bot.reply_to(
        message,
        "✅ Produk berhasil ditambahkan."
    )

@bot.callback_query_handler(func=lambda c: c.data.startswith("edit_"))
def edit_produk(c):

    if c.from_user.id != config.ADMIN_ID:
        return

    produk_id = int(c.data.split("_")[1])

    data = product.produk_id(produk_id)

    if not data:

        bot.answer_callback_query(
            c.id,
            "Produk tidak ditemukan."
        )
        return

    kb = InlineKeyboardMarkup()

    kb.row(
        InlineKeyboardButton(
            "✏️ Ubah Nama",
            callback_data=f"editnama_{produk_id}"
        )
    )

    kb.row(
        InlineKeyboardButton(
            "💰 Ubah Harga",
            callback_data=f"editharga_{produk_id}"
        )
    )

    kb.row(
        InlineKeyboardButton(
            "📄 Ganti File",
            callback_data=f"editfile_{produk_id}"
        )
    )

    bot.send_message(
        c.message.chat.id,
        f"""✏️ EDIT PRODUK

📦 {data[1]}

💰 Rp{data[2]:,}
""",
        reply_markup=kb
    )

@bot.callback_query_handler(func=lambda c: c.data.startswith("editnama_"))
def edit_nama(c):

    if c.from_user.id != config.ADMIN_ID:
        return

    produk_id = int(c.data.split("_")[1])

    config.EDIT_STATE[c.from_user.id] = {
        "id": produk_id,
        "mode": "nama"
    }

    bot.send_message(
        c.message.chat.id,
        "✏️ Kirim nama produk yang baru:"
    )

@bot.callback_query_handler(func=lambda c: c.data == "orders")
def daftar_orders(c):

    if c.from_user.id != config.ADMIN_ID:
        return

    data = order.semua_order()

    if not data:
        bot.send_message(
            c.message.chat.id,
            "📭 Belum ada order."
        )
        return

    teks = "📋 DAFTAR ORDER\n\n"

    for o in data:

        teks += f"""🆔 #{o[0]}
👤 {o[2]}
📦 Produk : {o[3]}
💰 Harga : Rp{o[4]:,}
📌 Status : {o[5]}
"""

    bot.send_message(
        c.message.chat.id,
        teks
    )

print("Bot berjalan...")

bot.infinity_polling()
