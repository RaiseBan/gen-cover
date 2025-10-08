from functools import wraps
from telegram import Update
from telegram.ext import ContextTypes
from bot.config import ALLOWED_USER_IDS
from bot.database.models import UserModel


def check_access(func):
    @wraps(func)
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user

        if user.id not in ALLOWED_USER_IDS:
            await update.message.reply_text(
                f"⛔ Доступ запрещен\n\n"
                f"Ваш ID: {user.id}\n"
                f"Обратитесь к администратору для получения доступа."
            )
            return

        await UserModel.create_or_update(
            user_id=user.id,
            username=user.username,
            first_name=user.first_name
        )

        return await func(update, context)

    return wrapper