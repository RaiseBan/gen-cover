import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, ConversationHandler
from bot.config import TELEGRAM_BOT_TOKEN
from bot.database.mongodb import MongoDB
from bot.handlers.auth import check_access
from bot.handlers.resume import (
    list_resumes, add_resume_start, add_resume_title, add_resume_text,
    cancel, set_active_resume, delete_resume,
    WAITING_RESUME_TITLE, WAITING_RESUME_TEXT
)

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
        f"/help - Помощь\n"
        f"/add_resume - Добавить резюме\n"
        f"/list_resumes - Список резюме\n"
        f"/set_active <id> - Установить активное резюме\n"
        f"/delete_resume <id> - Удалить резюме"
    )


@check_access
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📚 Справка:\n\n"
        "Этот бот помогает генерировать сопроводительные письма для вакансий с HH.ru\n\n"
        "Команды:\n"
        "/add_resume - Добавить новое резюме\n"
        "/list_resumes - Посмотреть все резюме\n"
        "/set_active <id> - Выбрать активное резюме\n"
        "/delete_resume <id> - Удалить резюме"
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

    resume_conv_handler = ConversationHandler(
        entry_points=[CommandHandler('add_resume', add_resume_start)],
        states={
            WAITING_RESUME_TITLE: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_resume_title)],
            WAITING_RESUME_TEXT: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_resume_text)],
        },
        fallbacks=[CommandHandler('cancel', cancel)]
    )

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(resume_conv_handler)
    application.add_handler(CommandHandler("list_resumes", list_resumes))
    application.add_handler(CommandHandler("set_active", set_active_resume))
    application.add_handler(CommandHandler("delete_resume", delete_resume))

    logging.info("Bot started")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()