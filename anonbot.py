import telebot
from telebot import types

BOT_TOKEN = "8383367231:AAGWGL6zUeYaIXGblrmZJ72bYYQdZJjX618"
OWNER_CHAT_ID = 8059048726

bot = telebot.TeleBot(BOT_TOKEN)
awaiting_message = {}

def cancel_keyboard():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row(types.KeyboardButton("/cancel"))
    return kb

def send_another_keyboard():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row(types.KeyboardButton("Send another one"))
    kb.row(types.KeyboardButton("/cancel"))
    return kb

@bot.callback_query_handler(func=lambda call: call.data == "send_another")
def callback_send_another(call):
    uid = call.from_user.id
    awaiting_message[uid] = True
    bot.send_message(
        call.message.chat.id,
        "Напиши наступне повідомлення:",
        reply_markup=cancel_keyboard()
    )
    bot.answer_callback_query(call.id)

@bot.message_handler(commands=["start"])
def cmd_start(message):
    if message.chat.type != "private":
        bot.send_message(message.chat.id, "Будь ласка, напиши боту в особисті повідомлення.")
        return
    awaiting_message[message.from_user.id] = True
    bot.send_message(
        message.chat.id,
        "🌟 Ми готові анонімно передати твоє повідомлення, \nзалишилось лише надіслати його сюди! \n\nОдержувач дозволяє надсилати: \n☑️ Текст, світлини, відео, голосові, гіф, наліпки, кружечки\n\nЩоб скасувати: /cancel\n"
,
        reply_markup=cancel_keyboard()
    )

@bot.message_handler(commands=["cancel"])
def cmd_cancel(message):
    uid = message.from_user.id
    if awaiting_message.get(uid):
        awaiting_message.pop(uid, None)
        bot.send_message(message.chat.id, "Надсилання скасовано.", reply_markup=None)
    else:
        bot.send_message(message.chat.id, "Немає активного повідомлення для відправки.")

def send_info_to_owner(msg_from_user, original_message):
    user = msg_from_user.from_user
    first = user.first_name or ""
    last = user.last_name or ""
    username = f"@{user.username}" if user.username else "нема"
    uid = user.id

    header = (
        f"📨 НОВЕ ПОВІДОМЛЕННЯ (не анонімне для власника)\n\n"
        f"Ім'я: {first} {last}\n"
        f"Username: {username}\n"
        f"ID: {uid}"
    )

    # Відправляємо окремо інформацію про користувача
    bot.send_message(OWNER_CHAT_ID, header)

    # Відправляємо окремо повідомлення
    if original_message.content_type == "text":
        text = original_message.text or ""
        bot.send_message(OWNER_CHAT_ID, f"\n{text}")
    else:
        try:
            bot.forward_message(OWNER_CHAT_ID, original_message.chat.id, original_message.message_id)
        except Exception:
            bot.send_message(OWNER_CHAT_ID, "Повідомлення з медіа. (Forward не вдалось)")

    if original_message.content_type == "text":
        text = original_message.text or ""
        bot.send_message(OWNER_CHAT_ID, header + "Повідомлення:\n" + text)
    else:
        try:
            bot.forward_message(OWNER_CHAT_ID, original_message.chat.id, original_message.message_id)
        except Exception:
            bot.send_message(OWNER_CHAT_ID, header + "Повідомлення з медіа. (Forward не вдалось)")
        bot.send_message(OWNER_CHAT_ID, header)

@bot.message_handler(func=lambda m: True, content_types=['text', 'photo', 'audio', 'document', 'voice', 'video', 'video_note', 'sticker'])
def handle_all(message):
    uid = message.from_user.id
    if awaiting_message.get(uid):
        send_info_to_owner(message, message)
        # Відповідь користувачу із кнопкою «Send another one»
        from telebot import types

        def send_another_inline_keyboard():
            kb = types.InlineKeyboardMarkup()
            kb.add(types.InlineKeyboardButton("Send another one", callback_data="send_another"))
            return kb

        # Заміна у handle_all
        bot.send_message(
            message.chat.id,
            "✅ Delivered!\nТи можеш надіслати ще одне повідомлення.",
            reply_to_message_id=message.message_id,
            reply_markup=send_another_inline_keyboard()
        )
        awaiting_message.pop(uid, None)
    elif message.text == "Send another one":
        awaiting_message[uid] = True
        bot.send_message(message.chat.id, "Напиши наступне повідомлення:", reply_markup=cancel_keyboard())
    else:
        bot.send_message(message.chat.id, "Щоб надіслати повідомлення власнику, натисни /start")



if __name__ == "__main__":
    print("Bot started...")
    bot.infinity_polling()