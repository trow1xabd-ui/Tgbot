import os
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

# Переменные окружения для Fly.io
TOKEN = os.environ.get("BOT_TOKEN")
ADMIN_ID = int(os.environ.get("ADMIN_ID"))
SUPPORT_USERNAME = os.environ.get("SUPPORT_USERNAME")

bot = telebot.TeleBot(TOKEN)

# Список товаров UC и цены
uc_items = [
    (60, 76), (120, 151), (300, 379), (500, 629),
    (1000, 1259), (2000, 2518), (4000, 5036), (10000, 12590),
    (24300, 21378)
]

# Словарь для хранения выбора пользователя
user_cart = {}

# Главное меню
def main_menu(user_id):
    kb = InlineKeyboardMarkup(row_width=2)
    # Кнопка UC
    for i in range(0, len(uc_items), 2):
        row = []
        for j in range(i, min(i+2, len(uc_items))):
            uc, price = uc_items[j]
            row.append(InlineKeyboardButton(f"{uc} UC | {price} руб", callback_data=f"uc_{uc}"))
        kb.add(*row)
    # Кнопки оплаты и сброса
    kb.add(
        InlineKeyboardButton("Оплатить", callback_data="pay"),
        InlineKeyboardButton("Сбросить выбор", callback_data="reset")
    )
    # Поддержка
    kb.add(InlineKeyboardButton(f"Поддержка", url=f"t.me/{SUPPORT_USERNAME[1:]}"))
    return kb

# /start
@bot.message_handler(commands=['start'])
def start(message):
    user_cart[message.from_user.id] = []
    bot.send_message(message.chat.id, "Добро пожаловать в Metro Shop Trow1x!\nВыберите UC:", reply_markup=main_menu(message.from_user.id))

# Выбор UC
@bot.callback_query_handler(func=lambda c: c.data.startswith("uc_"))
def select_uc(call):
    uc = int(call.data.split("_")[1])
    user_cart.setdefault(call.from_user.id, []).append(uc)
    total_uc = sum(user_cart[call.from_user.id])
    total_price = sum(next(p for u, p in uc_items if u==x) for x in user_cart[call.from_user.id])
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=f"Выбрано UC: {total_uc} | Цена: {total_price} руб\nВыберите ещё или оплатите:",
        reply_markup=main_menu(call.from_user.id)
    )

# Оплата
@bot.callback_query_handler(func=lambda c: c.data=="pay")
def pay(call):
    if not user_cart.get(call.from_user.id):
        bot.answer_callback_query(call.id, "Вы не выбрали UC")
        return
    total_uc = sum(user_cart[call.from_user.id])
    total_price = sum(next(p for u, p in uc_items if u==x) for x in user_cart[call.from_user.id])
    bot.send_message(call.message.chat.id, f"Ваш заказ принят: {total_uc} UC | {total_price} руб\nЖдите ответа от администратора")
    bot.send_message(ADMIN_ID, f"Новый заказ от @{call.from_user.username}:\n{total_uc} UC | {total_price} руб")
    # Сброс выбора и возврат в главное меню
    user_cart[call.from_user.id] = []
    bot.send_message(call.message.chat.id, "Возврат в главное меню:", reply_markup=main_menu(call.from_user.id))

# Сброс выбора
@bot.callback_query_handler(func=lambda c: c.data=="reset")
def reset(call):
    user_cart[call.from_user.id] = []
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text="Выбор сброшен. Выберите UC:",
        reply_markup=main_menu(call.from_user.id)
    )

bot.infinity_polling()