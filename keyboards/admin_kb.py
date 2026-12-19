from aiogram.types import (
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    ReplyKeyboardMarkup,
    KeyboardButton,
)

kitchen_subcategory_kb = ["🔪 Прямая", "📐 Угловая"]
country_subcategory_kb = ["🇷🇺 Россия", "🇹🇷 Турция"]


def admin_main_inline_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="➕ Добавить категорию",
                    callback_data="admin_add_category",
                ),
                InlineKeyboardButton(
                    text="📋 Список категорий",
                    callback_data="list_categories_furniture",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="🪑 Добавить мебель",
                    callback_data="admin_add_furniture",
                ),
                InlineKeyboardButton(
                    text="🗑 Удалить мебель",
                    callback_data="admin_delete_furniture_menu",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="❌ Удалить категорию",
                    callback_data="admin_delete_category_menu",
                ),
                InlineKeyboardButton(
                    text="🤝 Заявки на сотрудничество",
                    callback_data="admin_cooperation_list",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="🏠 В пользовательское меню",
                    callback_data="back_to_main",
                ),
            ],
        ]
    )


def category_type_reply_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🌍 Страны (Россия / Турция)")],
            [KeyboardButton(text="🍳 Тип кухни (Прямая / Угловая)")],
            [KeyboardButton(text="📦 Без подкатегории")],
            [KeyboardButton(text="❌ Отмена")],
        ],
        resize_keyboard=True,
    )


def cancel_reply_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="❌ Отмена")]],
        resize_keyboard=True,
    )


def skip_or_cancel_reply_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="⏭ Пропустить")],
            [KeyboardButton(text="❌ Отмена")],
        ],
        resize_keyboard=True,
    )


def photos_upload_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="✅ Готово (Сохранить товар)")],
            [KeyboardButton(text="❌ Отмена")],
        ],
        resize_keyboard=True,
    )