from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from database.models import Category


def main_menu_inline_kb(
    categories: list[Category],
    is_admin: bool = False,
) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []

    for cat in categories:
        rows.append(
            [
                InlineKeyboardButton(
                    text=cat.name,
                    callback_data=f"cat:{cat.id}",
                )
            ]
        )

    rows.append(
        [
            InlineKeyboardButton(
                text="ℹ️ О компании / Контакты",
                callback_data="about_company",
            )
        ]
    )
    rows.append(
        [
            InlineKeyboardButton(
                text="🤝 Сотрудничество",
                callback_data="cooperation_start",
            )
        ]
    )

    if is_admin:
        rows.append(
            [
                InlineKeyboardButton(
                    text="⚙️ Панель администратора",
                    callback_data="open_admin_panel",
                )
            ]
        )

    return InlineKeyboardMarkup(inline_keyboard=rows)


def country_filter_inline_kb(category_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🇷🇺 Россия",
                    callback_data=f"sub:{category_id}:country:ru",
                )
            ],
            [
                InlineKeyboardButton(
                    text="🇹🇷 Турция",
                    callback_data=f"sub:{category_id}:country:tr",
                )
            ],
            [
                InlineKeyboardButton(
                    text="⬅️ Назад",
                    callback_data="back_to_main",
                )
            ],
        ]
    )


def kitchen_filter_inline_kb(category_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🔪 Прямая",
                    callback_data=f"sub:{category_id}:kitchen:straight",
                )
            ],
            [
                InlineKeyboardButton(
                    text="📐 Угловая",
                    callback_data=f"sub:{category_id}:kitchen:corner",
                )
            ],
            [
                InlineKeyboardButton(
                    text="⬅️ Назад",
                    callback_data="back_to_main",
                )
            ],
        ]
    )


def product_navigation_inline_kb(
    category_id: int,
    filter_type: str,
    filter_val: str,
    current_index: int,
    total_count: int,
    back_callback: str,
) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []

    if total_count > 1:
        nav_buttons: list[InlineKeyboardButton] = []
        if current_index > 0:
            nav_buttons.append(
                InlineKeyboardButton(
                    text="◀️ Предыдущий",
                    callback_data=f"item:{category_id}:{filter_type}:{filter_val}:{current_index - 1}",
                )
            )
        nav_buttons.append(
            InlineKeyboardButton(
                text=f"{current_index + 1} / {total_count}",
                callback_data="noop",
            )
        )
        if current_index < total_count - 1:
            nav_buttons.append(
                InlineKeyboardButton(
                    text="Следующий ▶️",
                    callback_data=f"item:{category_id}:{filter_type}:{filter_val}:{current_index + 1}",
                )
            )
        rows.append(nav_buttons)

    rows.append(
        [
            InlineKeyboardButton(
                text="⬅️ Назад",
                callback_data=back_callback,
            )
        ]
    )
    rows.append(
        [
            InlineKeyboardButton(
                text="🏠 В главное меню",
                callback_data="back_to_main",
            )
        ]
    )

    return InlineKeyboardMarkup(inline_keyboard=rows)


def back_to_main_inline_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="⬅️ Назад в главное меню",
                    callback_data="back_to_main",
                )
            ]
        ]
    )