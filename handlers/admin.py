from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import config

def admin_menu(bot, message):
    if message.from_user.id != config.ADMIN_ID:
        bot.reply_to(message, "❌ Kamu bukan admin.")
        return

    kb = InlineKeyboardMarkup()

    kb.add(
        InlineKeyboardButton("➕ Tambah Produk", callback_data="add_product")
    )

    kb.add(
        InlineKeyboardButton("📦 Daftar Produk", callback_data="list_product")
    )

    kb.add(
        InlineKeyboardButton("📊 Total Order", callback_data="total_order")
    )

    bot.send_message(
        message.chat.id,
        "👤 PANEL ADMIN",
        reply_markup=kb
    )
