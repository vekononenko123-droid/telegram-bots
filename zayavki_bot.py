import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters, ConversationHandler

# ─── Настройки ────────────────────────────────────────────────────────────────
TOKEN = "8816138502:AAFABf9TY1krTkdJVp4U5RbLTlWd-s-rkqs"
ADMIN_ID = 614193389  # Сюда приходят заявки

# Шаги диалога
NAME, PHONE, ADDRESS = range(3)

logging.basicConfig(level=logging.INFO)

# ─── Старт ────────────────────────────────────────────────────────────────────

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Добро пожаловать!\n\n"
        "Я помогу оставить заявку на замер окон.\n"
        "Наш специалист перезвонит вам в течение 30 минут.\n\n"
        "Для начала скажите — как вас зовут? 👇"
    )
    return NAME

# ─── Шаг 1: Имя ───────────────────────────────────────────────────────────────

async def get_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["name"] = update.message.text
    await update.message.reply_text(
        f"Приятно познакомиться, {update.message.text}! 😊\n\n"
        "Укажите ваш номер телефона для связи 📱"
    )
    return PHONE

# ─── Шаг 2: Телефон ───────────────────────────────────────────────────────────

async def get_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["phone"] = update.message.text
    await update.message.reply_text(
        "Отлично! Теперь укажите адрес где нужен замер 📍\n"
        "(Город, улица, дом, квартира)"
    )
    return ADDRESS

# ─── Шаг 3: Адрес + отправка заявки ──────────────────────────────────────────

async def get_address(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["address"] = update.message.text

    name = context.user_data["name"]
    phone = context.user_data["phone"]
    address = context.user_data["address"]
    user = update.message.from_user

    # Сообщение клиенту
    await update.message.reply_text(
        "✅ Заявка принята!\n\n"
        f"📋 Ваши данные:\n"
        f"👤 Имя: {name}\n"
        f"📱 Телефон: {phone}\n"
        f"📍 Адрес: {address}\n\n"
        "Наш специалист свяжется с вами в течение 30 минут!"
    )

    # Кнопка для администратора
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("✅ Перезвонил", callback_data=f"called_{user.id}")]
    ])

    # Заявка администратору
    await context.bot.send_message(
        chat_id=ADMIN_ID,
        text=(
            "🔔 НОВАЯ ЗАЯВКА НА ЗАМЕР!\n\n"
            f"👤 Имя: {name}\n"
            f"📱 Телефон: {phone}\n"
            f"📍 Адрес: {address}\n"
            f"💬 Telegram: @{user.username if user.username else 'нет'}\n"
            f"🆔 ID: {user.id}"
        ),
        reply_markup=keyboard
    )

    return ConversationHandler.END

# ─── Кнопка "Перезвонил" ──────────────────────────────────────────────────────

async def called_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer("Отмечено!")

    # Обновляем сообщение — убираем кнопку, добавляем отметку
    original_text = query.message.text
    await query.edit_message_text(
        text=original_text + "\n\n☑️ Перезвонили клиенту",
        reply_markup=None
    )

# ─── Отмена ───────────────────────────────────────────────────────────────────

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Заявка отменена. Если захотите оставить заявку — напишите /start"
    )
    return ConversationHandler.END

# ─── Запуск ───────────────────────────────────────────────────────────────────

def main():
    app = Application.builder().token(TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_name)],
            PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_phone)],
            ADDRESS: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_address)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(conv_handler)
    app.add_handler(CallbackQueryHandler(called_handler, pattern="^called_"))

    print("✅ Бот для заявок запущен!")
    app.run_polling()

if __name__ == "__main__":
    main()