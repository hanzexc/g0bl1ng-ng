import json
import logging
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
import os
from check import is_message_important
 

BOT_TOKEN = "8367703127:AAGwMvCSNiPpX2gPr-mmTvF3V2xGQmk2bc8"

USERS_FILE = "tracked_users.json"
CHATS_FILE = "chats.json"

logging.basicConfig(level=logging.INFO)



def load_json(path: str) -> dict:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def save_json(path: str, data: dict):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


TRACKED_USERS = load_json(USERS_FILE)
CHATS = load_json(CHATS_FILE)


# ---------- commands ----------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Я могу отслеживать важные сообщения в общих чатах.\n\n"
        "Команды:\n"
        "/mychats — список чатов\n"
        "/track <chat_id> — начать отслеживание\n"
        "/untrack <chat_id> — перестать отслеживать"
    )


async def my_chats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)
    TRACKED_USERS.setdefault(user_id, {})

    if not CHATS:
        await update.message.reply_text("Бот пока не состоит ни в одном чате.")
        return

    msg = "Доступные чаты:\n\n"
    for chat_id, chat_title in CHATS.items():
        status = "✅" if TRACKED_USERS[user_id].get(chat_id) else "❌"
        msg += f"{status} {chat_title}\nID: `{chat_id}`\n\n"

    msg += "Используй /track <chat_id> или /untrack <chat_id>"
    await update.message.reply_text(msg, parse_mode="Markdown")


async def track(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)
    TRACKED_USERS.setdefault(user_id, {})

    if not context.args:
        await update.message.reply_text("Использование: /track <chat_id>")
        return

    chat_id = context.args[0]

    if chat_id not in CHATS:
        await update.message.reply_text("Неизвестный чат.")
        return

    TRACKED_USERS[user_id][chat_id] = True
    save_json(USERS_FILE, TRACKED_USERS)

    await update.message.reply_text(
        f"Теперь ты отслеживаешь чат: {CHATS[chat_id]}"
    )


async def untrack(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)
    TRACKED_USERS.setdefault(user_id, {})

    if not context.args:
        await update.message.reply_text("Использование: /untrack <chat_id>")
        return

    chat_id = context.args[0]

    if not TRACKED_USERS[user_id].get(chat_id):
        await update.message.reply_text("Этот чат и так не отслеживается.")
        return

    TRACKED_USERS[user_id][chat_id] = False
    save_json(USERS_FILE, TRACKED_USERS)

    await update.message.reply_text(
        f"Ты больше не отслеживаешь чат: {CHATS.get(chat_id, chat_id)}"
    )


# ---------- message handler ----------

async def handle_chat_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    if not msg or not msg.text or not msg.chat:
        return

    # интересуют только группы
    if msg.chat.type not in ("group", "supergroup"):
        return

    chat_id = str(msg.chat.id)
    chat_title = msg.chat.title or "Без названия"

    # сохраняем чат навсегда
    if chat_id not in CHATS:
        CHATS[chat_id] = chat_title
        save_json(CHATS_FILE, CHATS)

    if not is_message_important(msg.text):
        print("not important ", msg.text)
        return


    for user_id, chats in TRACKED_USERS.items():
        if chats.get(chat_id):
            await context.bot.send_message(
                chat_id=int(user_id),
                text=(
                    f"📢 Важное сообщение\n\n"
                    f"Чат: {chat_title}\n"
                    f"Автор: {msg.from_user.full_name}\n\n"
                    f"{msg.text}"
                ),
            )


# ---------- main ----------

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("mychats", my_chats))
    app.add_handler(CommandHandler("track", track))
    app.add_handler(CommandHandler("untrack", untrack))

    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_chat_message)
    )

    if os.getenv('RENDER'):
        PORT = int(os.getenv('PORT', 10000))
        WEBHOOK_URL = os.getenv('WEBHOOK_URL', '') + '/' + BOT_TOKEN
        
        app.run_webhook(
            listen="0.0.0.0",
            port=PORT,
            url_path=BOT_TOKEN,
            webhook_url=WEBHOOK_URL
        )
    else:
        print("Bot started (polling)...")
        app.run_polling()


if __name__ == "__main__":
    main()
