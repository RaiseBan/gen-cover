import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from bot.config import TELEGRAM_BOT_TOKEN
from bot.database.mongodb import MongoDB
from bot.handlers.auth import check_access

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)


@check_access
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"👋 Привет, {update.effective_user.first_name}!\n\n"
        f"Ваш ID: {update.effective_user.id}\n\n"
        f"Доступные команды:\n"
        f"/start - Начать работу\n"
        f"/help - Помощь"
    )


@check_access
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📚 Справка:\n\n"
        "Этот бот помогает генерировать сопроводительные письма для вакансий с HH.ru\n\n"
        "Команды будут добавлены в следующих версиях."
    )


async def post_init(application: Application):
    await MongoDB.connect()
    logging.info("MongoDB connected")


async def post_shutdown(application: Application):
    await MongoDB.close()
    logging.info("MongoDB disconnected")


def main():
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).post_init(post_init).post_shutdown(
        post_shutdown).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))

    logging.info("Bot started")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()