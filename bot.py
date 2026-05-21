import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

TOKEN = "8974607055:AAHa0---aP8oItcxTa9h9uJZ6R8ARljxURA"

logging.basicConfig(level=logging.INFO)

FAQ = {
    "windows": {
        "title": "🪟 Окна",
        "text": "Мы изготавливаем окна из:\n\n• ПВХ профиля\n• Алюминиевого профиля\n• Деревянного профиля\n\nЛюбые размеры и нестандартные формы — под заказ."
    },
    "doors": {
        "title": "🚪 Двери",
        "text": "Виды дверей:\n\n• Входные алюминиевые\n• Раздвижные\n• Маятниковые\n• Противопожарные EI30/EI60"
    },
    "glazing": {
        "title": "🏢 Витражи и фасады",
        "text": "Витражное остекление:\n\n• Структурное\n• Полуструктурное\n• Навесные фасады\n• Зимние сады и атриумы"
    },
    "timing_windows": {
        "title": "⏱ Сроки: Окна и двери",
        "text": "• Замер — 1 день\n• Изготовление — 7–14 рабочих дней\n• Монтаж 1 окна — 1–3 часа\n• Квартира (5–8 окон) — 1 день"
    },
    "timing_glazing": {
        "title": "⏱ Сроки: Витражи и фасады",
        "text": "• Проектирование — 5–14 дней\n• Изготовление — 20–45 дней\n• Монтаж — от 3 дней до нескольких месяцев"
    },
}

def main_menu_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🪟 Виды конструкций", callback_data="menu_types")],
        [InlineKeyboardButton("⏱ Сроки монтажа", callback_data="menu_timing")],
        [InlineKeyboardButton("📞 Связаться с нами", callback_data="contact")],
    ])

def types_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🪟 Окна", callback_data="windows")],
        [InlineKeyboardButton("🚪 Двери", callback_data="doors")],
        [InlineKeyboardButton("🏢 Витражи и фасады", callback_data="glazing")],
        [InlineKeyboardButton("⬅️ Назад", callback_data="back_main")],
    ])

def timing_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("⏱ Окна и двери", callback_data="timing_windows")],
        [InlineKeyboardButton("⏱ Витражи и фасады", callback_data="timing_glazing")],
        [InlineKeyboardButton("⬅️ Назад", callback_data="back_main")],
    ])

def back_keyboard(back_to):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("⬅️ Назад", callback_data=back_to)],
        [InlineKeyboardButton("🏠 Главное меню", callback_data="back_main")],
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Добро пожаловать!\n\nЯ бот-помощник по светопрозрачным конструкциям.\nВыберите раздел:",
        reply_markup=main_menu_keyboard()
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "back_main":
        await query.edit_message_text("Выберите раздел:", reply_markup=main_menu_keyboard())
    elif data == "menu_types":
        await query.edit_message_text("🏗 Виды конструкций:", reply_markup=types_keyboard())
    elif data == "menu_timing":
        await query.edit_message_text("⏱ Сроки монтажа:", reply_markup=timing_keyboard())
    elif data in FAQ:
        item = FAQ[data]
        back_to = "menu_types" if data in ("windows", "doors", "glazing") else "menu_timing"
        await query.edit_message_text(f"{item['title']}\n\n{item['text']}", reply_markup=back_keyboard(back_to))
    elif data == "contact":
        await query.edit_message_text(
            "📞 Контакты:\n\n📱 Телефон: +7 (XXX) XXX-XX-XX\n✉️ Email: info@example.com\n🕐 Пн–Пт 9:00–18:00",
            reply_markup=back_keyboard("back_main")
        )

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    print("✅ Бот запущен!")
    app.run_polling()

if __name__ == "__main__":
    main()