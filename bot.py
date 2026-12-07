import os
from telegram import (
    Update, ReplyKeyboardMarkup, KeyboardButton
)
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    ContextTypes, filters
)

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

keyboard = ReplyKeyboardMarkup(
    [
        [KeyboardButton("✉️ Отправить предложение")],
        [KeyboardButton("👤 Связаться с администрацией")]
    ],
    resize_keyboard=True
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["mode"] = None
    await update.message.reply_text(
        "💜 Добро пожаловать в предложку vapeshopckik 69!\n\n"
        "Здесь ты можешь оставить предложение или обратиться "
        "к администрации.\n\nВыбери действие ниже:",
        reply_markup=keyboard
    )

async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"Твой Telegram ID: {update.effective_user.id}"
    )

async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    user = update.effective_user

    if msg.text == "✉️ Отправить предложение":
        context.user_data["mode"] = "suggestion"
        await msg.reply_text("Напиши своё предложение одним сообщением.")
        return

    if msg.text == "👤 Связаться с администрацией":
        context.user_data["mode"] = "admin"
        await msg.reply_text("Напиши сообщение администрации.")
        return

    if user.id == ADMIN_ID and msg.reply_to_message:
        original = msg.reply_to_message.forward_from
        if original:
            await context.bot.send_message(
                original.id,
                "💬 Ответ администрации:\n\n" + (msg.text or "")
            )
            await msg.reply_text("Ответ отправлен.")
        return

    if context.user_data.get("mode") and ADMIN_ID:
        await context.bot.forward_message(
            ADMIN_ID,
            msg.chat_id,
            msg.message_id
        )
        await context.bot.send_message(
            ADMIN_ID,
            f"👤 Отправитель: {user.first_name}\n"
            f"ID: {user.id}\n"
            f"Тип обращения: {context.user_data['mode']}"
        )
        context.user_data["mode"] = None
        await msg.reply_text("✅ Сообщение отправлено администрации!")

async def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("myid", myid))
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, handle))
    await app.initialize()
    await app.start()
    await app.updater.start_polling()
    await app.updater.stop()
    await app.stop()
    await app.shutdown()

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
