
import os
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler,
    MessageHandler, ContextTypes, filters
)

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

keyboard = ReplyKeyboardMarkup(
    [
        ["✉️ Отправить предложение"],
        ["👤 Связаться с администрацией"]
    ],
    resize_keyboard=True
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["mode"] = None
    await update.message.reply_text(
        "Добро пожаловать в предложку vapeshopckik 69!\n\n"
        "Здесь можно оставить предложение или написать администрации.\n\n"
        "Выбери действие:",
        reply_markup=keyboard
    )

async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"Твой ID: {update.effective_user.id}"
    )

async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    user = update.effective_user

    if msg.text == "✉️ Отправить предложение":
        context.user_data["mode"] = "suggestion"
        await msg.reply_text("Напиши своё предложение:")
        return

    if msg.text == "👤 Связаться с администрацией":
        context.user_data["mode"] = "admin"
        await msg.reply_text("Напиши сообщение администрации:")
        return

    if user.id == ADMIN_ID and msg.reply_to_message:
        text = msg.reply_to_message.text or ""
        if text.startswith("USER_ID:"):
            try:
                target_id = int(text.split("\n")[0].split(":")[1])
                await context.bot.send_message(
                    target_id,
                    "Ответ администрации:\n\n" + (msg.text or "")
                )
                await msg.reply_text("Ответ отправлен!")
            except Exception:
                await msg.reply_text("Не удалось отправить ответ.")
        return

    mode = context.user_data.get("mode")

    if mode and ADMIN_ID:
        await context.bot.send_message(
            ADMIN_ID,
            f"USER_ID:{user.id}\n"
            f"Отправитель: {user.first_name}\n"
            f"Тип: {mode}\n\n"
            f"Сообщение:\n{msg.text or '[Не текстовое сообщение]'}"
        )

        context.user_data["mode"] = None
        await msg.reply_text("✅ Сообщение отправлено!")
    else:
        await msg.reply_text("Выбери действие в меню.")

def main():
    if not TOKEN or not ADMIN_ID:
        raise ValueError("Не настроены BOT_TOKEN или ADMIN_ID")

    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("myid", myid))
    app.add_handler(
        MessageHandler(filters.ALL & ~filters.COMMAND, handle)
    )
    app.run_polling()

if __name__ == "__main__":
    main()
