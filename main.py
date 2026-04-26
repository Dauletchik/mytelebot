Enterimport telebot
from telebot import types
import sqlite3
import os

# Твой токен
token = '8544479106:AAE6GKaAg4iy3K6xkssm2NKLcYPui7nhIJI'
bot = telebot.TeleBot(token)

ADMIN_ID = 8771009385
KASPI_NUMBER = "+7 777 422 8060"
KASPI_NAME = "Берік К."
PRODUCT_IMAGE = "https://deposit.pictures/p/698cae4d45554b0ebb6e86cd8cf01f2f"
BETA_INFO_LINK = "https://t.me/+hX52o0AUzf80ODMy"

# Путь к базе
HOME_DIR = os.path.expanduser("~")
DB_PATH = os.path.join(HOME_DIR, 'bot_data.db')

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS users 
                      (id INTEGER PRIMARY KEY, balance INTEGER DEFAULT 0, referrals INTEGER DEFAULT 0, history TEXT DEFAULT '')''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS keys (key_val TEXT PRIMARY KEY)''')
    conn.commit()
    conn.close()

def get_user(user_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT balance, referrals, history FROM users WHERE id = ?", (user_id,))
    data = cursor.fetchone()
    conn.close()
    return data

def main_menu(user_id):
    data = get_user(user_id)
    balance = data[0] if data else 0
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("🛒 Магазин", callback_data="open_shop"),
        types.InlineKeyboardButton("👤 Профиль", callback_data="open_profile"),
        types.InlineKeyboardButton("👥 Рефералы", callback_data="open_ref"),
        types.InlineKeyboardButton("💳 Пополнить", callback_data="recharge"),
        types.InlineKeyboardButton("🆘 Поддержка", callback_data="support")
    )
    return f"<b>✨ DRIP FF - Магазин</b>\n\n💰 Баланс: <b>{balance} ₸</b>", markup

@bot.message_handler(commands=['start'])
def start_cmd(message):
    user_id = message.from_user.id
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("INSERT OR IGNORE INTO users (id) VALUES (?)", (user_id,))
    
    start_parts = message.text.split()
    if len(start_parts) > 1:
        inviter_id = start_parts[1]
        try:
            inviter_id = int(inviter_id)
            if inviter_id != user_id:
                cursor.execute("UPDATE users SET balance = balance + 10, referrals = referrals + 1 WHERE id = ?", (inviter_id,))
                bot.send_message(inviter_id, "🎉 +10 ₸ за реферала!")
        except: pass
    conn.commit()
    conn.close()
    
    text, markup = main_menu(user_id)
    bot.send_message(message.chat.id, text, parse_mode="HTML", reply_markup=markup)

# --- ПОДДЕРЖКА ---
@bot.callback_query_handler(func=lambda call: call.data == "support")
def support_handler(call):
    msg = bot.send_message(call.message.chat.id, "📝 Напишите ваш вопрос или проблему одним сообщением:")
    bot.register_next_step_handler(msg, forward_to_admin)

def forward_to_admin(message):
    if message.text:
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("✉️ Ответить", callback_data=f"ans_{message.from_user.id}"))
        bot.send_message(ADMIN_ID, f"🆘 <b>Вопрос от</b> @{message.from_user.username} (<code>{message.from_user.id}</code>):\n\n{message.text}", parse_mode="HTML", reply_markup=markup)
        bot.send_message(message.chat.id, "✅ Ваше сообщение отправлено поддержке. Ожидайте ответа.")
    else:
        bot.send_message(message.chat.id, "❌ Ошибка: Поддерживается только текстовое сообщение.")

@bot.callback_query_handler(func=lambda call: call.data.startswith('ans_'))
def answer_support(call):
    user_id = call.data.split('_')[1]
    msg = bot.send_message(ADMIN_ID, f"Введите ответ для пользователя {user_id}:")
    bot.register_next_step_handler(msg, send_answer_to_user, user_id)

def send_answer_to_user(message, user_id):
    try:
        bot.send_message(user_id, f"<b>📨 Ответ от поддержки:</b>\n\n{message.text}", parse_mode="HTML")
        bot.send_message(ADMIN_ID, "✅ Ответ отправлен.")
    except:
        bot.send_message(ADMIN_ID, "❌ Не удалось отправить ответ (возможно, бот заблокирован).")

# --- ПОПОЛНЕНИЕ ---
@bot.callback_query_handler(func=lambda call: call.data == "recharge")
def recharge(call):
    text = (f"<b>💳 Каспи:</b> <code>{KASPI_NUMBER}</code>\n"
            f"<b>Получатель:</b> {KASPI_NAME}\n\n"
            f"Отправьте чек!")
    bot.send_message(call.message.chat.id, text, parse_mode="HTML")

# --- МАГАЗИН И ТОВАРЫ ---
@bot.callback_query_handler(func=lambda call: call.data == "open_shop")
def shop_list(call):
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(
        types.InlineKeyboardButton("DRIP FF ключ (1 день) - 240 ₸", callback_data="buy_1d"),
        types.InlineKeyboardButton("FF BETA (APK + Инструкция) - 150 ₸", callback_data="buy_beta"),
        types.InlineKeyboardButton("⬅️ Назад", callback_data="to_main")
    )
    bot.edit_message_text("⬇️ Выберите товар:", call.message.chat.id, call.message.message_id, reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == "buy_beta")
def info_beta(call):
    bot.delete_message(call.message.chat.id, call.message.message_id)
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("💳 Оплатить 150 ₸", callback_data="confirm_beta"))
    markup.add(types.InlineKeyboardButton("⬅️ Назад", callback_data="open_shop"))
    bot.send_message(call.message.chat.id, "<b>Товар:</b> FF BETA\n<b>Описание:</b> APK файл + полная инструкция.\n<b>Цена:</b> 150 KZT", parse_mode="HTML", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == "confirm_beta")
def pay_beta(call):
    user_id = call.from_user.id
    conn = sqlite3.connect(DB_PATH); cursor = conn.cursor()
    cursor.execute("SELECT balance FROM users WHERE id = ?", (user_id,))
    bal = cursor.fetchone()[0]
    if bal < 150:
        bot.answer_callback_query(call.id, "❌ Недостаточно средств!", show_alert=True)
    else:
        cursor.execute("UPDATE users SET balance = balance - 150, history = history || ? WHERE id = ?", ("FF BETA,", user_id))
        bot.delete_message(call.message.chat.id, call.message.message_id)
        bot.send_message(call.message.chat.id, f"✅ <b>Успешно приобретено!</b>\n\nВы успешно приобрели Фри Фаер Бету. APK файл и инструкция будут в этом канале:\n{BETA_INFO_LINK}", parse_mode="HTML")
    conn.commit(); conn.close()

# --- АДМИН ПАНЕЛЬ (ЧЕКИ) ---
@bot.message_handler(content_types=['photo'])
def handle_check(message):
    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton("✅ Принять", callback_data=f"adm_yes_{message.from_user.id}"),
        types.InlineKeyboardButton("❌ Отказ", callback_data=f"adm_no_{message.from_user.id}")
    )
    bot.send_photo(ADMIN_ID, message.photo[-1].file_id, caption=f"📩 Чек от {message.from_user.id}", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith('adm_no_'))
def adm_reject(call):
    target_id = call.data.split('_')[2]
    bot.send_message(target_id, "⚠️ <b>Вы отправили неверный чек!</b>\nПожалуйста, не повторите это действие, иначе вы можете быть заблокированы.", parse_mode="HTML")
    bot.edit_message_caption("❌ Отказано (сообщение отправлено)", ADMIN_ID, call.message.message_id)

@bot.callback_query_handler(func=lambda call: call.data.startswith('adm_yes_'))
def adm_accept(call):
    target_id = call.data.split('_')[2]
    msg = bot.send_message(ADMIN_ID, f"Сумма для {target_id}:")
    bot.register_next_step_handler(msg, final_pay, target_id)

def final_pay(message, target_id):
    try:
        amount = int(message.text)
        conn = sqlite3.connect(DB_PATH); cursor = conn.cursor()
        cursor.execute("UPDATE users SET balance = balance + ? WHERE id = ?", (amount, int(target_id)))
        conn.commit(); conn.close()
        bot.send_message(int(target_id), f"✅ Ваш баланс пополнен на <b>{amount} ₸</b>!", parse_mode="HTML")
        bot.send_message(ADMIN_ID, "✅ Зачислено.")
    except: pass

# --- ВСПОМОГАТЕЛЬНЫЕ ---
@bot.callback_query_handler(func=lambda call: call.data == "to_main")
def back_to_main(call):
    try: bot.delete_message(call.message.chat.id, call.message.message_id)
    except: pass
    text, markup = main_menu(call.from_user.id)
    bot.send_message(call.message.chat.id, text, parse_mode="HTML", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == "open_profile")
def open_profile(call):
    data = get_user(call.from_user.id)
    balance, refs, history = data if data else (0, 0, "")
    hist_text = "\n".join(history.split(',')[-6:-1]) if history else "Нет покупок"
    bot.edit_message_text(f"<b>👤 Профиль</b>\n\n🆔 ID: <code>{call.from_user.id}</code>\n💰 Баланс: <b>{balance} ₸</b>\n\n📦 <b>История:</b>\n{hist_text}", call.message.chat.id, call.message.message_id, parse_mode="HTML", reply_markup=types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("⬅️ Назад", callback_data="to_main")))

@bot.callback_query_handler(func=lambda call: call.data == "open_ref")
def open_ref(call):
    data = get_user(call.from_user.id)
    refs = data[1] if data else 0
    ref_link = f"https://t.me/{bot.get_me().username}?start={call.from_user.id}"
    bot.edit_message_text(f"<b>👥 Рефералы</b>\n\nПриглашено: <b>{refs} чел.</b>\nБонус: 10 ₸\n\n🔗 Ссылка:\n<code>{ref_link}</code>", call.message.chat.id, call.message.message_id, parse_mode="HTML", reply_markup=types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("⬅️ Назад", callback_data="to_main")))

init_db()
bot.remove_webhook()
bot.infinity_polling()
