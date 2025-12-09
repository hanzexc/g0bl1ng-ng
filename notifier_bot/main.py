import json
import logging
from check import is_message_important
from telegram import Update
from telegram.ext import (
    ApplicationBuilder, CommandHandler, MessageHandler,
    ContextTypes, filters
)

logging.basicConfig(level=logging.INFO)

TRACK_FILE = "tracked_users.json"

# --- Работа с JSON ---
def load_tracked_users() -> dict:
    try:
        with open(TRACK_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def save_tracked_users(data: dict):
    with open(TRACK_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

TRACKED_USERS = load_tracked_users()


# # --- Проверка важности ---
# def is_message_important(text: str) -> bool:
#     return True   # Пока просто всегда true


# --- /start ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)
    await update.message.reply_text(
        "Привет! Я могу отслеживать сообщения в группах, где мы оба состоим.\n"
        "Используй команду /mychats, чтобы увидеть список доступных чатов и включить отслеживание."
    )


# --- /mychats ---
async def my_chats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Получаем чаты, в которых бот состоит
    chats_info = context.bot_data.get("chats_info", {})
    if not chats_info:
        await update.message.reply_text("Нет данных о чатах. Отправьте сообщение в группу, чтобы бот увидел её.")
        return

    user_id = str(update.effective_user.id)
    TRACKED_USERS.setdefault(user_id, {})

    msg = "Доступные чаты:\n"
    for chat_id, chat_title in chats_info.items():
        status = "✅ отслеживается" if TRACKED_USERS[user_id].get(chat_id) else "❌ не отслеживается"
        msg += f"{chat_title} ({chat_id}): {status}\n"
    msg += "\nИспользуй команду /track <chat_id> чтобы включить отслеживание."
    await update.message.reply_text(msg)


# --- /track <chat_id> ---
async def track_chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)
    if len(context.args) != 1:
        await update.message.reply_text("Используй: /track <chat_id>")
        return

    chat_id = context.args[0]
    TRACKED_USERS.setdefault(user_id, {})
    TRACKED_USERS[user_id][chat_id] = True
    save_tracked_users(TRACKED_USERS)

    await update.message.reply_text(f"Теперь ты отслеживаешь чат {chat_id}")


# --- Обработка сообщений в чатах ---
async def handle_chat_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    if msg is None:
        return

    chat_id = str(msg.chat.id)
    chat_title = msg.chat.title or "(личный чат)"

    # Сохраняем название чата в bot_data для /mychats
    if "chats_info" not in context.bot_data:
        context.bot_data["chats_info"] = {}
    context.bot_data["chats_info"][chat_id] = chat_title

    # Определяем текст сообщения
    if msg.text:
        text = msg.text
    elif msg.caption:
        text = msg.caption
    else:
        if msg.photo:
            text = "[Фото]"
        elif msg.video:
            text = "[Видео]"
        elif msg.voice:
            text = "[Голосовое сообщение]"
        elif msg.document:
            text = f"[Документ: {msg.document.file_name}]"
        elif msg.sticker:
            text = "[Стикер]"
        else:
            text = "[Сообщение]"

    if(is_message_important(text)):
        for user_id, chats in TRACKED_USERS.items():
            if chats.get(chat_id) and is_message_important(text):
                await context.bot.send_message(
                    chat_id=int(user_id),
                    text=f"📌 *Новое сообщение из чата:* _{chat_title}_\n\n{text}",
                    parse_mode="Markdown"
                )
    else:
        print("not important", text)


# --- MAIN ---
def main():
    bot_token = "8015739392:AAEG6mIuNXjwjEArXcBQH2-LQFRzn8nlszU"  # вставь токен

    app = ApplicationBuilder().token(bot_token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("mychats", my_chats))
    app.add_handler(CommandHandler("track", track_chat))
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, handle_chat_message))

    print("Bot started...")
    app.run_polling()


if __name__ == "__main__":
    main()
