from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import config

admin_state = {}

def register(bot, product):

    @bot.message_handler(commands=["admin"])
    def admin(message):

        if message.from_user.id != config.ADMIN_ID:
            bot.reply_to(message, "❌ Kamu bukan admin.")
            return

        kb = InlineKeyboardMarkup()
        kb.add(
            InlineKeyboardButton(
                "➕ Tambah Produk",
                callback_data="add_product"
            )
        )
        kb.add(
            InlineKeyboardButton(
                "📦 Daftar Produk",
                callback_data="list_product"
            )
        )

        bot.send_message(
            message.chat.id,
            "👤 PANEL ADMIN",
            reply_markup=kb
        )

    @bot.callback_query_handler(func=lambda c: c.data == "add_product")
    def add_product(call):

        admin_state[call.from_user.id] = {
            "step": "nama"
        }

        bot.send_message(
            call.message.chat.id,
            "📦 Masukkan nama produk:"
        )

    @bot.message_handler(func=lambda m: m.from_user.id in admin_state)
    def proses(message):

        state = admin_state[message.from_user.id]

        if state["step"] == "nama":

            state["nama"] = message.text
            state["step"] = "harga"

            bot.reply_to(
                message,
                "💰 Masukkan harga:"
            )

            return

        if state["step"] == "harga":

            if not message.text.isdigit():
                bot.reply_to(
                    message,
                    "❌ Harga harus angka."
                )
                return

            state["harga"] = int(message.text)
            state["step"] = "file"

            bot.reply_to(
                message,
                "📄 Kirim file TXT sebagai Dokumen."
            )

            return
