from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import config

def start_menu(bot, message):
    kb = InlineKeyboardMarkup()

    kb.add(
        InlineKeyboardButton(
            "🛒 Produk",
            callback_data="produk"
        )
    )

    bot.send_message(
        message.chat.id,
        f"Selamat datang di {config.STORE_NAME}",
        reply_markup=kb
    )
