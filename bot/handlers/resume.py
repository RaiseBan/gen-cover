from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler
from bot.handlers.auth import check_access
from bot.database.models import ResumeModel

WAITING_RESUME_TITLE, WAITING_RESUME_TEXT = range(2)


@check_access
async def list_resumes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    resumes = await ResumeModel.get_user_resumes(user_id)

    if not resumes:
        await update.message.reply_text(
            "📝 У вас пока нет сохраненных резюме.\n\n"
            "Используйте /add_resume для добавления."
        )
        return

    text = "📋 Ваши резюме:\n\n"
    for idx, resume in enumerate(resumes, 1):
        active_mark = "✅ " if resume.get('is_active') else ""
        text += f"{active_mark}{idx}. {resume['title']} ({resume['type']})\n"
        text += f"   ID: {resume['_id']}\n"
        text += f"   Создано: {resume['created_at'].strftime('%d.%m.%Y %H:%M')}\n\n"

    await update.message.reply_text(text)


@check_access
async def add_resume_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📝 Добавление резюме\n\n"
        "Введите название для резюме (например: 'Python Developer', 'Senior QA'):"
    )
    return WAITING_RESUME_TITLE


async def add_resume_title(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['resume_title'] = update.message.text
    await update.message.reply_text(
        f"Отлично! Название: {update.message.text}\n\n"
        "Теперь отправьте текст резюме:"
    )
    return WAITING_RESUME_TEXT


async def add_resume_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    title = context.user_data.get('resume_title')
    content = update.message.text

    resume_id = await ResumeModel.create(user_id, title, content, 'text')

    resumes = await ResumeModel.get_user_resumes(user_id)
    if len(resumes) == 1:
        await ResumeModel.set_active(user_id, resume_id)
        await update.message.reply_text(
            f"✅ Резюме '{title}' добавлено и установлено как активное!\n\n"
            f"ID: {resume_id}"
        )
    else:
        await update.message.reply_text(
            f"✅ Резюме '{title}' добавлено!\n\n"
            f"ID: {resume_id}\n\n"
            f"Используйте /set_active {resume_id} для активации."
        )

    context.user_data.clear()
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("❌ Добавление резюме отменено.")
    context.user_data.clear()
    return ConversationHandler.END


@check_access
async def set_active_resume(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(
            "❌ Укажите ID резюме\n\n"
            "Использование: /set_active <resume_id>\n"
            "Посмотреть ID можно через /list_resumes"
        )
        return

    resume_id = context.args[0]
    user_id = update.effective_user.id

    success = await ResumeModel.set_active(user_id, resume_id)

    if success:
        await update.message.reply_text(f"✅ Резюме {resume_id} установлено как активное!")
    else:
        await update.message.reply_text("❌ Резюме не найдено или не принадлежит вам.")


@check_access
async def delete_resume(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(
            "❌ Укажите ID резюме\n\n"
            "Использование: /delete_resume <resume_id>"
        )
        return

    resume_id = context.args[0]
    user_id = update.effective_user.id

    success = await ResumeModel.delete(user_id, resume_id)

    if success:
        await update.message.reply_text(f"✅ Резюме {resume_id} удалено!")
    else:
        await update.message.reply_text("❌ Резюме не найдено или не принадлежит вам.")