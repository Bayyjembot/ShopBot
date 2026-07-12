from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from database_produk import db_produk

def start(bot):

    @bot.message_handler(commands=["start"])
    def menu(message):

        kb = InlineKeyboardMarkup()

        kb.add(
            InlineKeyboardButton(
                "🛒 Lihat Produk",
                callback_data="produk"
            )
        )

        bot.send_message(
            message.chat.id,
            "🛍️ Selamat datang di ShopBot",
            reply_markup=kb
        )

    @bot.callback_query_handler(func=lambda c: c.data == "produk")
    def produk(call):

        data = db_produk.semua()

        if not data:
            bot.answer_callback_query(
                call.id,
                "Belum ada produk."
            )
            return

        text = "📦 Daftar Produk\n\n"

        for p in data:
            text += (
                f"ID : {p[0]}\n"
                f"Nama : {p[1]}\n"
                f"Harga : Rp{p[2]:,}\n\n"
            )

        bot.send_message(
            call.message.chat.id,
            text
        )
