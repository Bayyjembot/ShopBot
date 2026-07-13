import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

import config
import product
import order

def menu_admin(bot, chat_id):

    kb = InlineKeyboardMarkup()

    kb.row(
        InlineKeyboardButton(
            "📊 Dashboard",
            callback_data="dashboard"
        )
    )

    kb.row(
        InlineKeyboardButton(
            "➕ Tambah Produk",
            callback_data="tambahproduk"
        )
    )

    kb.row(
        InlineKeyboardButton(
            "📋 Orders",
            callback_data="orders"
        )
    )

    bot.send_message(
        chat_id,
        "⚙️ PANEL ADMIN",
        reply_markup=kb
    )
